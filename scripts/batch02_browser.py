"""Render blog pages with Chromium at mobile, tablet and desktop widths.
Start a static HTTP server on localhost:8765 before running.
"""
import asyncio, json
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
async def main():
    pages=['blog.html']+[p.name for p in sorted(ROOT.glob('blog-*.html'))]
    issues=[];screens=ROOT/'batch02-screenshots';screens.mkdir(exist_ok=True)
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True)
        for w,h in [(375,812),(768,1024),(1440,900)]:
            context=await browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
            # Do not issue analytics/ad requests during QA.
            await context.route('**/*', lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:8765/') else route.abort())
            for name in pages:
                page=await context.new_page()
                page.on('pageerror',lambda error,n=name,v=w:issues.append(f'{n} {v}px JS: {error}'))
                try:
                    response=await page.goto('http://127.0.0.1:8765/'+name,wait_until='domcontentloaded',timeout=20000)
                    if not response or response.status!=200:issues.append(f'{name} {w}px HTTP error')
                    await page.locator('h1:visible').first.wait_for(timeout=10000)
                    await page.evaluate("document.querySelectorAll('img').forEach(i => i.loading='eager')")
                    await page.evaluate("Promise.all(Array.from(document.images).map(i => i.decode().catch(()=>{})))")
                    data=await page.evaluate("""() => ({
                        width:document.documentElement.scrollWidth, viewport:innerWidth,
                        badImages:[...document.images].filter(i=>i.getClientRects().length && !i.naturalWidth).map(i=>i.getAttribute('src')),
                        visibleH1:[...document.querySelectorAll('h1')].filter(i=>i.getClientRects().length).length
                    })""")
                    if data['width']>data['viewport']+2:issues.append(f'{name} {w}px overflow: {data["width"]}')
                    if data['badImages']:issues.append(f'{name} {w}px broken images: {data["badImages"]}')
                    if data['visibleH1']!=1:issues.append(f'{name} {w}px visible H1: {data["visibleH1"]}')
                    faq=page.locator('details:visible > summary').first
                    if await faq.count():
                        await faq.click(timeout=5000)
                        if not await faq.evaluate("(el)=>el.parentElement.open"):issues.append(f'{name} {w}px FAQ did not open')
                        await faq.click(timeout=5000)
                    if name in ['blog.html','blog-kids-suede-vinyl.html','blog-office-gym-laminate.html','blog-remote-living-curtains.html','blog-customized-3d-wallpapers-living-room-bedroom.html']:
                        await page.screenshot(path=str(screens/f'{name[:-5]}-{w}.png'),full_page=True,animations='disabled',timeout=20000)
                except Exception as e:issues.append(f'{name} {w}px {e}')
                finally:await page.close()
            await context.close()
        await browser.close()
    report={'pages':len(pages),'viewports':3,'render_checks':len(pages)*3,'issues':issues}
    (ROOT/'batch02-browser-report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    if issues:raise SystemExit(1)
if __name__=='__main__':asyncio.run(main())
