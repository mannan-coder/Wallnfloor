"""Functional browser smoke: menu motion preferences, loop and legacy controls."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8765/'
checks=[];issues=[]
def require(ok,label):
    if not ok:issues.append(label)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (375,1440):
        ctx=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        ctx.add_init_script("localStorage.setItem('wf_consent_v3',JSON.stringify({choice:'essential',at:Date.now()}));")
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(BASE,wait_until='domcontentloaded')
        page.locator('h1:visible').first.wait_for()
        page.locator('#top video[data-wf-motion]').wait_for(state='attached')
        page.locator('#wf-motion-toggle').wait_for(state='attached')
        require(page.locator('#top #wf-motion-toggle').count()==0,f'{width}: overlay motion control')
        require(page.locator('#top video').evaluate('(v)=>v.loop'),f'{width}: hero does not loop')
        require(page.locator('video[data-wf-motion] source[src]').count()==0,f'{width}: reduced motion loaded a video')
        require(page.locator('a.wf-global-back-btn:visible,button#bgMusicToggle:visible').count()==0,f'{width}: legacy control visible')
        menu=page.get_by_role('button',name='Open menu',exact=True).first
        menu.click()
        button=page.locator('#wf-motion-toggle')
        button.wait_for(state='visible')
        require(button.get_attribute('aria-pressed')=='false',f'{width}: initial motion state')
        button.click()
        page.wait_for_function("!!document.querySelector('#top video source[src]')",timeout=15000)
        require(button.get_attribute('aria-pressed')=='true',f'{width}: play state')
        button.click()
        page.wait_for_function("Array.from(document.querySelectorAll('video[data-wf-motion]')).every(v=>v.paused)",timeout=10000)
        require(button.get_attribute('aria-pressed')=='false',f'{width}: pause state')
        page.reload(wait_until='domcontentloaded')
        page.locator('h1:visible').first.wait_for()
        require(page.locator('a.wf-global-back-btn:visible,button#bgMusicToggle:visible').count()==0,f'{width}: legacy control after reload')
        page.goto(BASE+'wallpaper-calculator.html',wait_until='domcontentloaded')
        page.locator('h1:visible').first.wait_for()
        page.locator('#wf-menu-utilities').wait_for(state='attached')
        require(page.locator('a.wf-global-back-btn:visible,button#bgMusicToggle:visible').count()==0,f'{width}: calculator legacy controls')
        require(not errors,f'{width}: JS errors {errors}')
        checks.append(f'{width}: motion menu, loop, reduced motion, play/pause and legacy controls')
        ctx.close()
    ctx=browser.new_context(viewport={'width':375,'height':812},reduced_motion='no-preference')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
    page=ctx.new_page();page.goto(BASE);page.locator('#top video[data-wf-motion]').wait_for(state='attached')
    page.wait_for_timeout(3500)
    require(page.locator('video[data-wf-motion] source[src]').count()==0,'mobile default downloaded video')
    checks.append('mobile poster-first mode')
    ctx.close();browser.close()
report={'checks':checks,'issues':issues}
(ROOT/'final-media-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if issues:raise SystemExit(1)
