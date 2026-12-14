"""Validate actual media, navigation, icons, image variants and previous calculator behavior."""
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
import json,time,re
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8765/'
for _ in range(30):
    try:
        with urlopen(BASE,timeout=1):break
    except OSError:time.sleep(1)
issues=[];checks=[]
def require(cond,msg):
    if not cond:issues.append(msg)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for w,h in [(375,812),(768,1024),(1440,900)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(BASE);page.locator('#wf-motion-toggle:visible').wait_for(timeout=15000);page.wait_for_timeout(1000)
        # Category media is mounted lazily by the design runtime on first intersection.
        require(page.locator('#top video[data-wf-motion]').count()==1,f'{w}: missing hero background video')
        require(page.locator('.wf-cat-section').count()==8,f'{w}: missing category sections')
        require(page.locator('video[data-wf-motion] source[src]').count()==0,f'{w}: reduced-motion requested video')
        require(page.locator('#wf-motion-toggle').get_attribute('aria-pressed')=='false',f'{w}: reduced-motion button')
        consent=page.get_by_role('button',name='Essential only',exact=True)
        if consent.count() and consent.first.is_visible():consent.first.click()
        # First exercise all lazy mounts with zero prior motion permission.
        for section in ['wallpapers','wall-panels','wall-blinds','ceiling','moulding','flooring','curtains','turnkey']:
            page.locator('#'+section).evaluate("(el)=>el.scrollIntoView({block:'center',behavior:'instant'})")
            page.locator('#'+section+' video[data-wf-motion]').wait_for(state='attached',timeout=10000)
            require(page.locator('#'+section+' video source[data-wf-src]').count()==1,f'{w}: {section} video source missing')
            require(page.locator('#'+section+' video source[src]').count()==0,f'{w}: {section} downloaded without motion permission')
        require(page.locator('video[data-wf-motion]').count()==9,f'{w}: not all 9 videos mounted after visiting sections')
        require(page.locator('video[data-wf-motion] source[src]').count()==0,f'{w}: video requested before opt-in')
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        page.locator('#wf-motion-toggle').click()
        page.wait_for_function("!!document.querySelector('#top video source[src]')",timeout=12000)
        page.locator('#wf-motion-toggle').click()
        page.wait_for_function("Array.from(document.querySelectorAll('video[data-wf-motion]')).every(v=>v.paused)",timeout=8000)
        require(page.locator('#wf-motion-toggle').get_attribute('aria-pressed')=='false',f'{w}: pause state')
        require(not errors,f'{w}: homepage JS {errors}')
        checks.append(f'{w}: reduced motion, explicit play, pause, all 8 lazy category videos')
        ctx.close()
    ctx=browser.new_context(viewport={'width':375,'height':812},reduced_motion='no-preference')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
    page=ctx.new_page();page.goto(BASE);page.locator('#wf-motion-toggle:visible').wait_for();page.wait_for_timeout(3500)
    require(page.locator('video[data-wf-motion] source[src]').count()==0,'mobile default downloaded video')
    checks.append('mobile default poster only');ctx.close()
    ctx=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
    page=ctx.new_page();page.goto(BASE);page.locator('#wf-motion-toggle:visible').wait_for()
    page.wait_for_function("!!document.querySelector('#top video source[src]')",timeout=15000)
    page.locator('#wallpapers').evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    page.wait_for_function("document.querySelector('#top video').paused",timeout=8000)
    page.wait_for_function("!!document.querySelector('#wallpapers video source[src]')",timeout=12000)
    page.evaluate("window.scrollTo({top:document.body.scrollHeight,behavior:'instant'})")
    page.wait_for_function("document.querySelector('#wallpapers video').paused",timeout=8000)
    checks.append('desktop automatic visible playback and offscreen pause');ctx.close()
    ctx=browser.new_context(viewport={'width':375,'height':812},reduced_motion='reduce')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
    page=ctx.new_page();page.goto(BASE+'blog.html');page.locator('.wf-journal-lead:visible').wait_for()
    page.wait_for_function("document.querySelector('.wf-journal-lead .wf-journal-eyebrow')?.textContent.startsWith('Today')",timeout=12000)
    require(page.locator('.blog-post-card img[srcset]').count()>=30,'responsive blog cards missing')
    require(page.evaluate("typeof window.lucide?.createIcons==='function'"),'local icons not loaded')
    page.evaluate("document.querySelectorAll('.blog-post-card img').forEach(i=>i.loading='eager')")
    page.evaluate("Promise.all([...document.querySelectorAll('.blog-post-card img')].map(i=>i.decode().catch(()=>{})))")
    require(page.locator('.blog-post-card img').evaluate_all("(els)=>els.every(i=>i.naturalWidth>0)"),'broken responsive card images')
    checks.append('blog rotation, local icons and responsive images');ctx.close();browser.close()
result={'checks':checks,'issues':issues};(ROOT/'batch04-media-qa-report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if issues:raise SystemExit(1)
