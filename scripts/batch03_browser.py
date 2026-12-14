"""Sample actual rendered SEO metadata and new visible planning navigation."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
import json,time
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8765/'
report=json.loads((ROOT/'batch03-seo-report.json').read_text(encoding='utf-8'))
records={r['page']:r for r in report['pages']}
sample=['index.html','contact-us.html','wallpapers.html','kids-wallpapers.html','wall-panels.html','tv-wall-panels.html','flooring.html','spc-flooring.html','wall-blinds.html','zebra-blinds.html','motorized-curtains.html','smart-tracks.html','ceiling.html','gypsum-ceiling.html','moulding.html','skirting.html','turnkey-interior-works.html','apartment-interior.html','blog.html','blog-wallpapers-buying-guide-islamabad.html','flooring-calculator.html','interior-cost-calculator.html']
for _ in range(30):
    try:
        with urlopen(BASE,timeout=1):break
    except OSError:time.sleep(1)
issues=[];checks=0
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for w,h in [(375,812),(1440,900)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        for name in sample:
            page=ctx.new_page()
            try:
                page.goto(BASE+('' if name=='index.html' else name),wait_until='domcontentloaded',timeout=30000)
                page.locator('h1:visible').first.wait_for(timeout=12000)
                if page.locator('x-dc').count():page.locator('x-dc').first.wait_for(state='detached',timeout=12000)
                data=page.evaluate("""() => ({title:document.title,description:document.querySelector('meta[name=description]')?.content,canon:[...document.querySelectorAll('link[rel=canonical]')].map(e=>e.href),h1:[...document.querySelectorAll('h1')].filter(e=>e.getClientRects().length).length,planning:[...document.querySelectorAll('.wf-seo-planning a')].map(e=>e.getAttribute('href')),width:document.documentElement.scrollWidth,viewport:innerWidth})""")
                r=records[name]
                if data['title']!=r['title']:issues.append([name,w,'rendered title',data['title'],r['title']])
                if data['description']!=r['description']:issues.append([name,w,'rendered description'])
                if data['canon']!=[r['canonical']]:issues.append([name,w,'rendered canonical',data['canon']])
                if data['h1']!=1:issues.append([name,w,'visible H1',data['h1']])
                if r['search_intent'] in ('commercial product','commercial service') and len(data['planning'])<4:issues.append([name,w,'planning links missing',data['planning']])
                if data['width']>data['viewport']+2:issues.append([name,w,'horizontal overflow',data['width']])
                checks+=1
            except Exception as e:issues.append([name,w,str(e)])
            finally:page.close()
        ctx.close()
    browser.close()
result={'sample_pages':len(sample),'viewports':2,'checks':checks,'issues':issues}
(ROOT/'batch03-browser-report.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if issues:raise SystemExit(1)
