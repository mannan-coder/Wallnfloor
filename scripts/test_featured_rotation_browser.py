"""Focused browser test for featured rotation (desktop/mobile, two days, no-JS fallback)."""
from playwright.sync_api import sync_playwright
from datetime import datetime
from urllib.request import urlopen
import time
URL='http://127.0.0.1:8765/blog.html'
for _ in range(30):
    try:
        with urlopen(URL,timeout=1):break
    except OSError:time.sleep(1)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in [(375,812),(1440,900)]:
        context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
        context.route('**/*',lambda route:route.continue_() if route.request.url.startswith('http://127.0.0.1:8765/') else route.abort())
        page=context.new_page()
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def read():
            try:
                page.wait_for_function("document.querySelector('.wf-journal-lead .wf-journal-eyebrow')?.textContent.startsWith('Today')",timeout=12000)
            except Exception:
                print(page.evaluate("""() => ({feature:document.querySelector('.wf-journal-feature')?.outerHTML.slice(0,1500),cards:document.querySelectorAll('.blog-post-card[data-category]').length,first:document.querySelector('.blog-post-card')?.outerHTML.slice(0,1500),errors:document.querySelector('.sc-logic-error')?.textContent})"""),errors,flush=True)
                raise
            return page.evaluate("""() => {
                const cards=new Map([...document.querySelectorAll('.blog-post-card')].map(a=>[a.getAttribute('href'),a]));
                return [...document.querySelectorAll('.wf-journal-feature a')].map(a=>{
                    const href=a.getAttribute('href'), c=cards.get(href);
                    return {href, category:c?.dataset.category, title:a.querySelector('h2').textContent.trim(), expected:c?.querySelector('h3').textContent.trim(), image:a.querySelector('img').getAttribute('src'), expectedImage:c?.querySelector('img').getAttribute('src')};
                });
            }""")
        page.clock.set_fixed_time(datetime.fromisoformat('2026-12-14T10:00:00+00:00'))
        page.goto(URL);a=read()
        assert len(a)==3 and len({x['href'] for x in a})==3 and len({x['category'] for x in a})==3,a
        assert all(x['title']==x['expected'] and x['image']==x['expectedImage'] for x in a),a
        page.reload();assert read()==a
        page.clock.set_fixed_time(datetime.fromisoformat('2026-12-15T10:00:00+00:00'))
        page.reload();b=read();assert not {x['href'] for x in a}&{x['href'] for x in b},(a,b)
        assert all(x['title']==x['expected'] and x['image']==x['expectedImage'] for x in b),b
        assert not errors,errors
        context.close()
    context=browser.new_context(java_script_enabled=False)
    page=context.new_page();page.goto(URL)
    assert page.locator('.wf-journal-feature a').count()==3
    assert page.locator('.blog-post-card').count()>=34
    context.close();browser.close()
print('Featured rotation browser checks passed: desktop, mobile, reload, next date, metadata and no-JavaScript fallback.')
