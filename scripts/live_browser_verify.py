import json
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='https://www.wallnfloor.com/'
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (375,1440):
        ctx=browser.new_context(viewport={'width':width,'height':900},reduced_motion='no-preference')
        page=ctx.new_page()
        for path in ('','silk-texture.html','blog.html','contact-us.html','wallpaper-calculator.html'):
            rec={'width':width,'path':path,'errors':[]}
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            try:
                response=page.goto(BASE+path,wait_until='domcontentloaded',timeout=30000)
                rec['status']=response.status
                page.locator('h1:visible').first.wait_for(timeout=15000)
                page.wait_for_timeout(2000)
                essential=page.get_by_role('button',name='Essential only',exact=True)
                if essential.count() and essential.first.is_visible():essential.first.click(timeout=5000)
                rec['layout']=page.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,header:[...document.querySelectorAll('header .wf-header-actions>:is(.wf-get-quote-btn,.header-menu-btn,.wf-header-sound)')].filter(n=>n.getClientRects().length).map(n=>{let r=n.getBoundingClientRect();return {class:n.className,height:r.height,left:r.left,right:r.right,mid:r.top+r.height/2}}),logo:document.querySelector('header .wf-logo-title')?.textContent})""")
                if path=='':
                    page.wait_for_timeout(2500)
                    rec['video']=page.locator('#top video[data-wf-motion]').evaluate("""v=>({paused:v.paused,currentTime:v.currentTime,readyState:v.readyState,networkState:v.networkState,error:v.error&&{code:v.error.code,message:v.error.message},source:v.currentSrc,muted:v.muted,loop:v.loop,inline:v.playsInline})""")
                    snd=page.locator('header .wf-header-sound')
                    if snd.count():
                        snd.click(timeout=5000);page.wait_for_timeout(1000)
                        rec['sound_on']=snd.get_attribute('aria-pressed')
                        snd.click(timeout=5000);rec['sound_off']=snd.get_attribute('aria-pressed')
                menu=page.get_by_role('button',name='Open menu',exact=True).first
                menu.click(timeout=6000)
                rec['category_count']=page.locator('.wf-drawer-categories-grid>a:visible').count()
                rec['old_toggle_count']=page.locator('.wf-mobile-drawer button[data-wf-react-menu="categories"]').count()
                close=page.get_by_role('button',name='Close menu',exact=True).first
                close.click(timeout=5000)
                if path=='wallpaper-calculator.html':
                    page.locator('#c-length').fill('14');page.locator('#c-width').fill('12')
                    page.locator('#c-calc-btn').click()
                    rec['estimate_visible']=page.locator('#c-box').is_visible()
                    rec['estimate_total']=page.locator('#wf-report-total').inner_text()
                if path in ('','silk-texture.html'):
                    page.screenshot(path=f'live-audit-{width}-{path or "home"}.png')
            except Exception as e:rec['exception']=str(e)
            rec['errors']=errors;results.append(rec)
            print(json.dumps(rec),flush=True)
        ctx.close()
    browser.close()
Path('live-browser-report.json').write_text(json.dumps(results,indent=2))
