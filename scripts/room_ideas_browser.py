from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8765/'
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (390,1366):
        page=browser.new_page(viewport={'width':width,'height':850})
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page.goto(BASE+'interior-ideas.html',wait_until='domcontentloaded')
        cards=page.locator('.wf-hub-card[id^="room-category-"]')
        assert cards.count()==3
        page.locator('[data-room-filter="room-category-1"]').click()
        assert cards.filter(visible=True).count()==1
        page.locator('#room-category-1').click()
        form=page.locator('.wf-local-budget')
        form.wait_for()
        form.locator('input[type=number]').nth(0).fill('4')
        form.locator('input[type=number]').nth(1).fill('25')
        form.locator('input[type=number]').nth(2).fill('24')
        form.locator('input[type=number]').nth(3).fill('5')
        form.locator('button').click()
        assert '220.00' in form.locator('output').inner_text()
        page.locator('a[href*="room=Bedroom"]').click()
        assert page.locator('#rp-room').input_value()=='Bedroom'
        assert page.locator('#rp-length').input_value()=='3.5'
        page.locator('#rp-generate').click()
        assert 'Bedroom' in page.locator('#rp-result').inner_text()
        page.close()
        print(width,'Room Ideas passed')
    browser.close()
