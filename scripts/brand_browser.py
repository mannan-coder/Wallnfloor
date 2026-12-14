"""Actual brand page browser/layout and functional QA. No real messages sent."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.request import urlopen
import json,time
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8765/'
for i in range(30):
    try:
        with urlopen(BASE,timeout=1):break
    except OSError:time.sleep(1)
issues=[];results=[]
screens=ROOT/'brand-page-screenshots';screens.mkdir(exist_ok=True)
def check(condition,msg):
    if not condition:issues.append(msg)
with sync_playwright() as pw:
    for engine_name,engine,widths in [('chromium',pw.chromium,[375,768,1440]),('firefox',pw.firefox,[375,1440]),('webkit',pw.webkit,[375,1440])]:
        b=engine.launch()
        for w in widths:
            ctx=b.new_context(viewport={'width':w,'height':900},device_scale_factor=1,reduced_motion='reduce')
            ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(BASE) else route.fulfill(status=200,content_type='text/html',body='<title>Map preview</title>') if route.request.url.startswith('https://maps.google.com/') else route.abort())
            ctx.add_init_script("localStorage.setItem('wf_consent_v3',JSON.stringify({choice:'essential',at:Date.now()}));window.open=(url)=>{window.wfTestOpened=String(url);return null;};")
            for f in ['about-us.html','contact-us.html']:
                page=ctx.new_page();errors=[];missing=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('response',lambda r:missing.append(r.url) if r.url.startswith(BASE) and r.status>=400 else None)
                page.goto(BASE+f,wait_until='domcontentloaded')
                page.locator('.wf-brand-page:visible').wait_for(timeout=15000)
                page.locator('.wf-brand-hero-image img').evaluate("i=>i.decode()")
                page.wait_for_function("typeof window.WFTrack==='function'")
                d=page.evaluate("""()=>{const main=document.querySelector('.wf-brand-page'),hero=main.querySelector('.wf-brand-hero'),img=hero.querySelector('img'),h=hero.querySelector('h1'),r=h.getBoundingClientRect();return {title:document.title,headings:main.querySelectorAll('h1').length,overflow:document.documentElement.scrollWidth>innerWidth+2,heroImage:img.currentSrc,heroImageWidth:img.naturalWidth,heroHeadingTop:r.top,heroHeadingBottom:r.bottom,materialCards:main.querySelectorAll('.wf-brand-material').length,forms:main.querySelectorAll('form').length,description:document.querySelector('meta[name=description]')?.content,canonical:document.querySelector('link[rel=canonical]')?.href}}""")
                tag=f'{engine_name} {w} {f}'
                check(d['headings']==1 and not d['overflow'] and d['heroImageWidth']>0 and d['heroHeadingTop']>=0 and d['heroHeadingBottom']<900,tag+' hero/layout '+str(d))
                check(d['canonical']=='https://www.wallnfloor.com/'+f and bool(d['description']),tag+' SEO')
                if w==375:check('/responsive/' in d['heroImage'],tag+' mobile image not responsive')
                if f.startswith('about'):
                    check(d['materialCards']==8,tag+' material cards')
                    faq=page.locator('.wf-brand-faq summary').first;faq.click()
                    check(faq.locator('..').get_attribute('open') is not None,tag+' FAQ')
                else:
                    check(d['forms']==1,tag+' enquiry form')
                    page.locator('#wf-enquiry-name').fill('Test User')
                    page.locator('#wf-enquiry-phone').fill('abc123')
                    page.get_by_role('button',name='Send via WhatsApp').click()
                    check(not page.evaluate('!!window.wfTestOpened'),tag+' invalid phone accepted')
                    check(page.locator('#wf-enquiry-error').inner_text().startswith('Enter a valid'),tag+' error message')
                    page.locator('#wf-enquiry-phone').fill('03001234567')
                    page.locator('#wf-enquiry-message').fill('Test reference only')
                    page.get_by_role('button',name='Send via WhatsApp').click()
                    check(page.evaluate("window.wfTestOpened?.startsWith('https://wa.me/923002444460?text=')"),tag+' WhatsApp URL')
                    check(page.locator('iframe.wf-map-frame').count()==0,tag+' premature map')
                    page.get_by_role('button',name='Load showroom map').click()
                    page.locator('iframe.wf-map-frame').wait_for()
                check(not errors,tag+' JS errors '+str(errors));check(not missing,tag+' missing '+str(missing))
                results.append({'browser':engine_name,'viewport':w,'page':f,'layout':d})
                if engine_name=='chromium':
                    # Capture clean default state, not test data or loaded map.
                    page.reload();page.locator('.wf-brand-page:visible').wait_for()
                    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                    page.screenshot(path=str(screens/f'{f[:-5]}-{w}-hero.jpg'),type='jpeg',quality=85,animations='disabled')
                    page.screenshot(path=str(screens/f'{f[:-5]}-{w}-full.jpg'),type='jpeg',quality=80,full_page=True,animations='disabled')
                page.close()
            ctx.close()
        b.close()
report={'checks':len(results),'issues':issues,'results':results}
(ROOT/'brand-page-qa-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if issues:raise SystemExit(1)
