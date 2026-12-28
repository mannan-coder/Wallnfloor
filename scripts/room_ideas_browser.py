"""Room Ideas interaction regression test. Serve repository via HTTP on port 8765."""
import shutil
from playwright.sync_api import sync_playwright, expect
BASE = "http://127.0.0.1:8765/"
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which("chromium") or None, args=["--no-sandbox"])
    for width in (390,1366):
        page = browser.new_page(viewport={"width":width,"height":850})
        page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page.goto(BASE+"interior-ideas.html",wait_until="domcontentloaded")
        cards = page.locator(".wf-hub-card[id^='room-category-']")
        expect(cards).to_have_count(9)
        expect(page.locator("html")).to_have_attribute("data-room-ideas-ready","true")
        page.locator("#wf-room-budget").select_option("25000")
        expect(cards.filter(visible=True)).to_have_count(4)
        page.locator("#wf-room-style").select_option("Minimalist")
        expect(cards.filter(visible=True)).to_have_count(2)
        page.locator("#wf-room-sort").select_option("low")
        assert cards.filter(visible=True).first.get_attribute("id") == "room-category-2"
        page.locator("#wf-room-reset").click()
        expect(cards.filter(visible=True)).to_have_count(9)
        page.locator('[data-room-filter="room-category-1"]').click()
        expect(cards.filter(visible=True)).to_have_count(1)
        page.locator("#room-category-1").click()
        expect(page).to_have_url(BASE+"idea-minimalist-bedroom.html")
        form = page.locator(".wf-local-budget")
        form.wait_for()
        for i,value in enumerate(["4","25","24","5","10","20","0"]):
            form.locator("input[type=number]").nth(i).fill(value)
        form.locator("button").click()
        expect(form.locator("output")).to_contain_text("Planning total: PKR 250.00")
        page.locator('a[href*="roomIdea=minimalist-bedroom"]').click()
        expect(page.locator("#wf-enquiry-message")).to_have_value("I am interested in the Calm minimalist bedroom room idea. Please help me with a measured quotation.")
        page.goto(BASE+"idea-executive-office.html")
        page.locator('a[href*="room=Executive%20office"]').first.click()
        expect(page.locator("#rp-room")).to_have_value("Executive office")
        expect(page.locator("#rp-length")).to_have_value("4.5")
        page.locator("#rp-budget").fill("50000")
        page.locator("#rp-generate").click()
        expect(page.locator("#rp-result")).to_contain_text("Executive office")
        page.close()
        print(width,"Room Ideas passed")
    browser.close()
