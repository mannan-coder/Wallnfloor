"""Functional browser smoke: menu motion preferences, loop and legacy controls."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8765/'
checks=[];issues=[]
EXPECTED_CATEGORIES=['wallpapers.html','wall-panels.html','wall-blinds.html','ceiling.html','moulding.html','flooring.html','motorized-curtains.html','turnkey-interior-works.html','turnkey-products.html']
def require(ok,label):
    if not ok:issues.append(label)
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome')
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
        sound=page.locator('header .wf-header-sound')
        sound.wait_for(state='visible')
        require(sound.count()==1,f'{width}: duplicate header speaker')
        require(sound.evaluate("(b)=>b.previousElementSibling?.matches('.header-menu-btn') && !b.nextElementSibling"),f'{width}: speaker not at right edge after hamburger')
        require(page.locator('.wf-mobile-drawer .wf-utility-sound').count()==0,f'{width}: speaker in drawer')
        require(sound.get_attribute('aria-pressed')=='false',f'{width}: audio autoplay')
        sound.click()
        page.wait_for_function("document.querySelector('header .wf-header-sound')?.getAttribute('aria-pressed')==='true'")
        sound.click()
        page.wait_for_function("document.querySelector('header .wf-header-sound')?.getAttribute('aria-pressed')==='false' && document.getElementById('bgMusic').paused")
        menu.click()
        cats=page.locator('.wf-mobile-drawer .wf-drawer-categories-grid>a:visible')
        cats.first.wait_for()
        require(cats.evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==EXPECTED_CATEGORIES,f'{width}: homepage category destinations mismatch')
        require(page.locator('.wf-mobile-drawer button[data-wf-react-menu="categories"]').count()==0,f'{width}: accordion still exists')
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
        page.locator('header .wf-header-sound').wait_for(state='visible')
        require(page.locator('header .wf-header-sound').count()==1,f'{width}: duplicate speaker after reload')
        for path in ('blog.html','contact-us.html','wallpapers.html'):
            page.goto(BASE+path,wait_until='domcontentloaded')
            speaker=page.locator('header .wf-header-sound')
            speaker.wait_for(state='visible')
            require(speaker.count()==1 and speaker.evaluate("(b)=>b.previousElementSibling?.matches('.header-menu-btn') && !b.nextElementSibling"),f'{width}: {path} header speaker')
            require(page.locator('.wf-mobile-drawer .wf-utility-sound').count()==0,f'{width}: {path} menu speaker')
        page.goto(BASE+'wallpaper-calculator.html',wait_until='domcontentloaded')
        page.locator('h1:visible').first.wait_for()
        calculator_sound=page.locator('header .wf-header-sound')
        calculator_sound.wait_for(state='visible')
        require(calculator_sound.count()==1 and calculator_sound.evaluate("(b)=>b.previousElementSibling?.matches('.header-menu-btn') && !b.nextElementSibling"),f'{width}: calculator header speaker position')
        require(calculator_sound.get_attribute('aria-pressed')=='false',f'{width}: calculator audio autoplay')
        calculator_sound.click()
        page.wait_for_function("document.querySelector('header .wf-header-sound')?.getAttribute('aria-pressed')==='true'")
        calculator_sound.click()
        page.wait_for_function("document.querySelector('header .wf-header-sound')?.getAttribute('aria-pressed')==='false' && document.getElementById('bgMusic').paused")
        page.locator('#wf-menu-utilities').wait_for(state='attached')
        require(page.locator('a.wf-global-back-btn:visible,button#bgMusicToggle:visible').count()==0,f'{width}: calculator legacy controls')
        page.get_by_role('button',name='Open menu',exact=True).first.click()
        page.locator('.wf-drawer-categories-grid>a:visible').first.wait_for()
        require(page.locator('.wf-drawer-categories-grid>a:visible').evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==EXPECTED_CATEGORIES,f'{width}: calculator category destinations mismatch')
        require(not errors,f'{width}: JS errors {errors}')
        checks.append(f'{width}: motion menu, loop, reduced motion, play/pause and legacy controls')
        ctx.close()
    # Verify the actual shared header geometry on small mobile and tablet widths.
    for width in (320,375,390,430,768):
        ctx=browser.new_context(viewport={'width':width,'height':667},reduced_motion='reduce')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        ctx.add_init_script("localStorage.setItem('wf_consent_v3',JSON.stringify({choice:'essential',at:Date.now()}));")
        page=ctx.new_page()
        for path in ('index.html','silk-texture.html','blog.html','contact-us.html'):
            page.goto(BASE+path,wait_until='domcontentloaded')
            page.locator('header .wf-header-sound').wait_for(state='visible')
            page.evaluate("document.fonts.ready")
            data=page.locator('header .wf-split-header').evaluate("""el=>{
                const rect=n=>{const r=n.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,height:r.height,mid:r.top+r.height/2}};
                const logo=el.querySelector('.wf-logo'), title=logo.querySelector('.wf-logo-title');
                const controls=[...el.querySelectorAll('.wf-header-actions>:is(.wf-get-quote-btn,.header-menu-btn,.wf-header-sound)')];
                return {logo:rect(logo),title:rect(title),controls:controls.map(rect),visible:controls.every(n=>n.getClientRects().length>0),viewport:innerWidth};
            }""")
            controls=data['controls']
            require(len(controls)==3 and data['visible'],f'{width}: {path} three visible actions')
            if len(controls)==3:
                require(max(c['height'] for c in controls)-min(c['height'] for c in controls)<=1,f'{width}: {path} action height mismatch {controls}')
                require(max(c['mid'] for c in controls)-min(c['mid'] for c in controls)<=1,f'{width}: {path} vertical misalignment')
                require(data['title']['right']<=controls[0]['left'] and data['logo']['right']<=controls[0]['left']+1,f'{width}: {path} logo overlaps actions')
                require(controls[-1]['right']<=width and data['logo']['left']>=0,f'{width}: {path} header overflow')
        checks.append(f'{width}: uniform mobile header geometry on four page types')
        ctx.close()
    ctx=browser.new_context(viewport={'width':375,'height':812},reduced_motion='no-preference')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
    page=ctx.new_page();page.goto(BASE);page.locator('#top video[data-wf-motion]').wait_for(state='attached')
    page.wait_for_function("!!document.querySelector('#top video source[src]')",timeout=20000)
    try:
        page.wait_for_function("(()=>{const v=document.querySelector('#top video');return v&&!v.paused&&v.currentTime>0.15})()",timeout=20000)
    except Exception:
        print('Hero playback diagnostics:',page.locator('#top video').evaluate("""v=>({paused:v.paused,currentTime:v.currentTime,readyState:v.readyState,networkState:v.networkState,error:v.error?{code:v.error.code,message:v.error.message}:null,currentSrc:v.currentSrc,muted:v.muted,visibility:document.visibilityState,codec:v.canPlayType('video/mp4; codecs="avc1.42E01E"'),rect:v.getBoundingClientRect().toJSON()})"""),flush=True)
        raise
    require(page.locator('#top video').evaluate('(v)=>v.muted&&v.loop&&v.playsInline'),'mobile hero missing autoplay-compatible attributes')
    require(page.locator('video[data-wf-motion]').evaluate_all('(vs)=>vs.filter(v=>!v.paused).length<=1'),'mobile multiple videos playing')
    page.locator('#wallpapers').evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    page.wait_for_function("(()=>{const v=document.querySelector('#wallpapers video');return v&&!v.paused&&v.currentTime>0.15})()",timeout=20000)
    require(page.locator('#top video').evaluate('(v)=>v.paused'),'mobile offscreen hero still playing')
    checks.append('mobile default muted inline autoplay, looping and visible-section playback')
    ctx.close();browser.close()
report={'checks':checks,'issues':issues}
(ROOT/'final-media-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if issues:raise SystemExit(1)
