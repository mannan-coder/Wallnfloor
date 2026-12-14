"""Repeatable cold-cache Chromium lab measurement. External requests blocked in both runs.
No Lighthouse/field INP claims: LCP, CLS, requests and encoded local bytes are lab samples.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.request import urlopen
import argparse,json,time,statistics
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8765/'
PAGES=['index.html','blog.html','blog-kids-suede-vinyl.html','wallpapers.html','spc-flooring.html','flooring-calculator.html']
def wait():
    for _ in range(30):
        try:
            with urlopen(BASE,timeout=1):return
        except OSError:time.sleep(1)
    raise RuntimeError('HTTP server unavailable')
def measure(browser,name,w,h):
    ctx=browser.new_context(viewport={'width':w,'height':h},reduced_motion='no-preference',is_mobile=w<768,has_touch=w<768,device_scale_factor=1)
    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(BASE) else route.abort())
    page=ctx.new_page()
    page.add_init_script("""(() => {
      window.wfLab={lcp:0,cls:0,longTasks:0};
      try{new PerformanceObserver(list=>{for(const e of list.getEntries())window.wfLab.lcp=e.startTime;}).observe({type:'largest-contentful-paint',buffered:true});}catch(e){}
      try{new PerformanceObserver(list=>{for(const e of list.getEntries())if(!e.hadRecentInput)window.wfLab.cls+=e.value;}).observe({type:'layout-shift',buffered:true});}catch(e){}
      try{new PerformanceObserver(list=>{for(const e of list.getEntries())window.wfLab.longTasks+=Math.max(0,e.duration-50);}).observe({type:'longtask',buffered:true});}catch(e){}
    })()""")
    cdp=ctx.new_cdp_session(page);cdp.send('Network.enable');cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
    cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':100,'downloadThroughput':500000,'uploadThroughput':125000})
    cdp.send('Emulation.setCPUThrottlingRate',{'rate':2})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+('' if name=='index.html' else name),wait_until='domcontentloaded',timeout=45000)
    page.locator('h1:visible').first.wait_for(timeout=20000)
    page.wait_for_timeout(5500)
    data=page.evaluate("""() => {
      const r=performance.getEntriesByType('resource').filter(e=>e.name.startsWith(location.origin+'/'));
      const nav=performance.getEntriesByType('navigation')[0];
      return {...window.wfLab,domContentLoaded:nav.domContentLoadedEventEnd,encodedBytes:(nav.encodedBodySize||0)+r.reduce((a,e)=>a+e.encodedBodySize,0),requests:r.length+1,mediaRequests:r.filter(e=>/\\.mp4(?:\\?|$)/i.test(e.name)).length,mediaBytes:r.filter(e=>/\\.mp4(?:\\?|$)/i.test(e.name)).reduce((a,e)=>a+e.encodedBodySize,0),visibleH1:[...document.querySelectorAll('h1')].filter(e=>e.getClientRects().length).length,overflow:document.documentElement.scrollWidth>innerWidth+2};
    }""")
    data.update(page=name,width=w,jsErrors=errors)
    ctx.close();return data
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['before','after','integrated']);args=ap.parse_args();wait()
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w,h in [(375,812),(1440,900)]:
            for name in PAGES:
                results.append(measure(browser,name,w,h))
        browser.close()
    if any('lcp' not in r or 'cls' not in r for r in results):raise RuntimeError('Performance observer did not initialize')
    report={'phase':args.phase,'conditions':'Chromium cold-cache; external blocked; 4 Mbps download, 1 Mbps upload, 100 ms latency, 2x CPU slowdown; 5.5s after H1 ready; lab only','checks':results}
    (ROOT/f'batch04-{args.phase}-report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
