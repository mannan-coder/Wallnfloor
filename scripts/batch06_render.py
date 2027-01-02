"""Full-site source/render smoke test in Chromium and a sample across Firefox/WebKit.
This checks rendering/navigation and resource availability; not exhaustive visual or functional certification."""
from pathlib import Path
from playwright.async_api import async_playwright
from urllib.parse import urlsplit
from wf_canonical_audit import navigation_issue
import asyncio,json,re,sys
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8765/'
PAGES=sorted(urlsplit(e.text).path.lstrip('/') or 'index.html' for e in ET.parse(ROOT/'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc'))
SAMPLE=['index.html','blog.html','blog-kids-suede-vinyl.html','spc-flooring.html','flooring-calculator.html','interior-cost-calculator.html','contact-us.html','privacy-policy.html']
async def run():
    issues=[];results=[]
    async with async_playwright() as pw:
        for name,engine,pages,widths in [('chromium',pw.chromium,PAGES,[375,1440]),('firefox',pw.firefox,SAMPLE,[375,1440]),('webkit',pw.webkit,SAMPLE,[375,1440])]:
            browser=await engine.launch()
            for width in widths:
                q=asyncio.Queue()
                for f in pages:q.put_nowait(f)
                async def worker():
                    ctx=await browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
                    await ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(BASE) else route.abort())
                    await ctx.add_init_script("localStorage.setItem('wf_consent_v3',JSON.stringify({choice:'essential',at:Date.now()}));")
                    while not q.empty():
                        try:f=q.get_nowait()
                        except asyncio.QueueEmpty:break
                        p=await ctx.new_page();errors=[];missing=[]
                        p.on('pageerror',lambda e:errors.append(str(e)))
                        p.on('response',lambda r:missing.append(r.url) if r.url.startswith(BASE) and r.status>=400 and not r.url.endswith('favicon.ico') else None)
                        document_fetches=[]
                        p.on('request',lambda r:document_fetches.append(r.url) if r.resource_type in ('fetch','xhr') and r.url.split('#')[0]==BASE else None)
                        key=[name,width,f]
                        try:
                            await p.goto(BASE+('' if f=='index.html' else f),wait_until='domcontentloaded',timeout=30000)
                            await p.locator('h1:visible').first.wait_for(timeout=15000)
                            if await p.locator('x-dc').count():await p.locator('x-dc').first.wait_for(state='detached',timeout=15000)
                            await p.wait_for_function("typeof window.WFTrack==='function'",timeout=10000)
                            # Ensure visible images decode; lazy images beyond viewport are covered by source audit.
                            data=await p.evaluate("""async()=>{const v=[...document.images].filter(i=>{const r=i.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0});await Promise.race([Promise.all(v.map(i=>i.decode().catch(()=>{}))),new Promise(r=>setTimeout(r,3000))]);return {h1:[...document.querySelectorAll('h1')].filter(x=>x.getClientRects().length).length,overflow:document.documentElement.scrollWidth>innerWidth+2,broken:v.filter(i=>i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src')),icons:[...document.querySelectorAll('[data-lucide]:not(svg)')].map(x=>x.getAttribute('data-lucide')),title:document.title,settings:!!document.querySelector('a[href="cookie-policy.html"],a[href="/cookie-policy.html"],a[href="https://www.wallnfloor.com/cookie-policy.html"],[data-wf-cookie-settings],#wf-cookie-settings'),activeAds:document.querySelectorAll('.wf-ad-slot:not([hidden])').length}}""")
                            if data['h1']!=1 or not data['title'] or data['broken'] or not data['settings'] or data['activeAds']:issues.append(key+['render',data])
                            if data['overflow']:issues.append(key+['horizontal overflow'])
                            # Icons may be mounted by React shortly after the DOM is ready.
                            if data['icons']:
                                await p.evaluate("window.lucide?.createIcons()")
                                if await p.locator('[data-lucide]:not(svg)').count():issues.append(key+['unrendered icons',data['icons']])
                            if f=='index.html' and document_fetches:issues.append(key+['redundant homepage fetch',document_fetches])
                            if f=='index.html':
                                for section in ['wallpapers','wall-panels','wall-blinds','ceiling','moulding','flooring','curtains','turnkey']:
                                    target=p.locator('#'+section).first
                                    await target.scroll_into_view_if_needed(timeout=10000)
                                    await p.wait_for_function('(id)=>{const e=document.getElementById(id);return e && Number(getComputedStyle(e).opacity)>0.9}',arg=section,timeout=5000)
                                await p.evaluate('window.scrollTo(0,0)')
                            # Inspect rendered navigation after hydration and homepage lazy sections.
                            hrefs=await p.locator('a[href],area[href]').evaluate_all(
                                "(els)=>els.map(el=>[el.getAttribute('href'),el.href?.baseVal ?? el.href ?? el.getAttribute('href')])")
                            for raw,resolved in hrefs:
                                finding=navigation_issue(p.url,raw) or navigation_issue(p.url,resolved)
                                if finding:issues.append(key+['navigation',finding,raw])
                            if errors:issues.append(key+['page errors',errors[:4]])
                            if missing:issues.append(key+['missing local resources',missing[:6]])
                            results.append(key)
                            if name=='chromium' and f in SAMPLE:
                                folder=ROOT/'batch06-screenshots';folder.mkdir(exist_ok=True)
                                await p.screenshot(path=str(folder/f'{f[:-5]}-{width}.jpg'),type='jpeg',quality=75,animations='disabled')
                        except Exception as e:issues.append(key+[str(e)])
                        finally:await p.close();q.task_done()
                    await ctx.close()
                await asyncio.gather(*(worker() for _ in range(4 if name=='chromium' else 2)))
            await browser.close()
    report={'indexable_pages':len(PAGES),'completed_render_checks':len(results),'expected_checks':len(PAGES)*2+len(SAMPLE)*4,'issues':issues,'scope':'Chromium all pages, Firefox/WebKit representative; localhost, external requests blocked'}
    (ROOT/'batch06-render-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    if issues or len(results)!=report['expected_checks']:raise SystemExit(1)
if __name__=='__main__':asyncio.run(run())
