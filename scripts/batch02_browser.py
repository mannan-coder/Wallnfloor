"""Render blog pages with Chromium at mobile, tablet and desktop widths.
Start a static HTTP server on localhost:8765 before running.
"""
import asyncio, json
from html.parser import HTMLParser
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
async def main():
    pages=['blog.html']+[p.name for p in sorted(ROOT.glob('blog-*.html'))]
    pages += sorted(p.name for p in ROOT.glob('*-calculator.html'))
    assert len(pages)==43, pages
    titles={slug+'.html': title for f in sorted((ROOT/'scripts/editorial-content').glob('part-*.json')) for slug,title,dek,kind,sections in json.loads(f.read_text(encoding='utf-8'))}
    # Editorial JSON defines blog listing-card headlines; on-page SEO H1 may be shorter.
    # Validate both independently without weakening the browser assertions.
    class ArticleH1Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.in_heading=False
            self.count=0
            self.parts=[]
        def handle_starttag(self, tag, attrs):
            if tag=='h1':
                self.count+=1
                self.in_heading=True
        def handle_data(self, data):
            if self.in_heading:
                self.parts.append(data)
        def handle_endtag(self, tag):
            if tag=='h1':
                self.in_heading=False
    def authored_h1(name):
        parser=ArticleH1Parser()
        parser.feed((ROOT/name).read_text(encoding='utf-8'))
        value=' '.join(''.join(parser.parts).split())
        if parser.count!=1 or not value:
            raise AssertionError(f'{name}: expected one nonempty authored H1')
        return value
    authored_titles={name:authored_h1(name) for name in titles}
    if len(authored_titles)!=34 or len(set(authored_titles.values()))!=34:
        raise AssertionError('Missing or duplicate blog article H1')
    issues=[];calculator_checks=0;title_checks=0;screens=ROOT/'batch02-screenshots';screens.mkdir(exist_ok=True)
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
                    consent=page.get_by_role('button',name='Essential only',exact=True)
                    if await consent.count() and await consent.first.is_visible():await consent.first.click()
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
                    if name in titles:
                        if ' '.join((await page.locator('h1:visible').first.inner_text()).split())!=authored_titles[name]:issues.append(f'{name} {w}px visible article H1 differs from authored source')
                        else:title_checks+=1
                    if name=='blog.html':
                        cards=await page.locator('.blog-post-card').evaluate_all("(cards)=>Object.fromEntries(cards.map(a=>[a.getAttribute('href'),a.querySelector('h3')?.textContent.trim()]))")
                        if cards!=titles:issues.append(f'{name} {w}px card titles mismatch')
                    if name.endswith('-calculator.html'):
                        article_links=await page.locator('.wf-journal-calc-grid a').evaluate_all("(els)=>els.map(a=>a.getAttribute('href'))")
                        if len(set(article_links))!=3 or not all(a in titles for a in article_links):issues.append(f'{name} {w}px calculator article links')
                        prefix='m' if name=='interior-cost-calculator.html' else 'c'
                        for field,value in [('length','12'),('width','10'),('height','9')]:
                            input_field=page.locator('#'+prefix+'-'+field)
                            if await input_field.count() and await input_field.is_visible():await input_field.fill(value)
                        if prefix=='m':
                            chip=page.locator('.calc-chip[data-cat="flooring"]')
                            if await chip.count() and 'active' not in (await chip.get_attribute('class') or '').split() and 'selected' not in (await chip.get_attribute('class') or '').split():await chip.click()
                        await page.locator('#'+prefix+'-calc-btn').click()
                        total=page.locator('#m-total' if prefix=='m' else '#wf-report-total')
                        await total.wait_for(state='visible',timeout=5000)
                        number=await total.inner_text()
                        if not any(ch.isdigit() and ch!='0' for ch in number):issues.append(f'{name} {w}px no positive-looking report total: {number}')
                        else:calculator_checks+=1
                    faq=page.locator('details:visible > summary').first
                    if await faq.count():
                        await faq.click(timeout=5000)
                        if not await faq.evaluate("(el)=>el.parentElement.open"):issues.append(f'{name} {w}px FAQ did not open')
                        await faq.click(timeout=5000)
                    if name in ['blog.html','blog-kids-suede-vinyl.html','blog-office-gym-laminate.html','blog-remote-living-curtains.html','blog-customized-3d-wallpapers-living-room-bedroom.html','flooring-calculator.html']:
                        await page.evaluate('window.scrollTo(0,0)')
                        await page.screenshot(path=str(screens/f'{name[:-5]}-{w}.png'),full_page=True,animations='disabled',timeout=20000)
                except Exception as e:issues.append(f'{name} {w}px {e}')
                finally:await page.close()
            await context.close()
        await browser.close()
    report={'pages':len(pages),'viewports':3,'render_checks':len(pages)*3,'article_title_checks':title_checks,'calculator_smoke_checks':calculator_checks,'issues':issues}
    (ROOT/'batch02-browser-report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    if issues:raise SystemExit(1)
if __name__=='__main__':asyncio.run(main())
