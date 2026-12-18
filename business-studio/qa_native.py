"""Regression for real original pages and their preserved interactions."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

base='http://127.0.0.1:8091'
out=Path('qa-screenshots')
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('STUDIO_QA_CHROMIUM'))
    for width,height in [(1440,900),(375,812)]:
        ctx=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
        ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/') else route.abort())
        page=ctx.new_page()
        for name in ('index.html','zebra-blinds.html','blog-wallpapers-buying-guide-islamabad.html','blinds-calculator.html'):
            r=page.goto(base+'/'+name,wait_until='domcontentloaded',timeout=45000)
            assert r.status==200,(name,r.status)
            assert page.locator('.wf-split-header .wf-logo').count()==1
            assert page.locator('.wf-header-actions a.wf-btn--primary').count()==1
            assert page.locator('.wf-header-actions a.wf-btn--primary').get_attribute('href').startswith('https://wa.me/')
            assert page.locator('.wf-footer-container').count()==1
            assert page.locator('.wf-mobile-drawer').count()==1
            if name=='index.html':
                assert page.locator('#top .wf-hero-grid a').count()==8
                # Exercise site-owned controls without visiting outside websites.
                page.locator('.wf-header-actions button[aria-label="Open menu"]').click(force=True)
                page.wait_for_function("document.querySelector('.wf-mobile-drawer').classList.contains('open') || document.querySelector('.wf-mobile-drawer').classList.contains('is-open')")
                page.locator('.wf-mobile-drawer button[aria-label="Close menu"]').click(force=True)
                page.wait_for_function("!document.querySelector('.wf-mobile-drawer').classList.contains('open') && !document.querySelector('.wf-mobile-drawer').classList.contains('is-open')")
            if name=='blinds-calculator.html':
                page.locator('#c-length').fill('5')
                page.locator('#c-width').fill('6')
                page.locator('#c-qty').fill('2')
                page.locator('#c-calc-btn').click(force=True)
                page.locator('#c-box').wait_for(state='visible')
            page.screenshot(path=str(out/f'native-{name[:-5]}-{width}.png'),full_page=False,timeout=30000)
        ctx.close()
    browser.close()
print('Native preview desktop/mobile regression passed.')
