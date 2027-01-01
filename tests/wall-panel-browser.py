"""Browser smoke test for the fourteen wall-panel product detail pages."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765"
PAGES = ["pvc-panel","wpc-panel","ps-solid-panel","3d-wall-panel","pu-panel","marble-sheet","bamboo-charcoal-sheets","composite-cladding","fluted-wall-panels","wooden-wall-panels","charcoal-panels","tv-wall-panels","waterproof-panels","classic-wall-frames"]
SECTIONS = ["overview", "applications", "specs", "gallery", "planning", "installation", "care", "faq"]
OUT = Path("wall-panel-browser-artifacts")
OUT.mkdir(exist_ok=True)
results = []
with sync_playwright() as p:
    browser = p.chromium.launch()
    for label, width, height in [("desktop", 1440, 1000), ("mobile", 390, 844)]:
        context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=label == "mobile", has_touch=label == "mobile")
        for slug in PAGES:
            page = context.new_page()
            errors = []
            bad = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("response", lambda r: bad.append(r.url) if r.url.startswith(BASE + "/") and r.status >= 400 else None)
            result = {"page": slug, "viewport": label, "failures": []}
            try:
                response = page.goto(f"{BASE}/{slug}.html", wait_until="load", timeout=30000)
                assert response and response.ok, "Product page failed to load"
                for section in SECTIONS:
                    assert page.locator("#wf-detail-" + section).count() == 1, f"Missing or duplicate section: {section}"
                page.locator("img").evaluate_all("(imgs) => imgs.forEach(i => i.loading = 'eager')")
                page.evaluate("Promise.all([...document.images].filter(i => i.src.startsWith(location.origin)).map(i => i.decode().catch(() => null)))")
                broken = page.evaluate("[...document.images].filter(i => i.src.startsWith(location.origin) && !i.naturalWidth).map(i => i.src)")
                assert not broken, f"Broken images: {broken}"
                if slug not in ("pvc-panel", "wpc-panel"):
                    stage = page.locator("#pdp-stage .wf-product-photo")
                    assert stage.is_visible(), "Gallery image is not visible"
                    sample = context.request.get(f"{BASE}/assets/{slug}-sample-collection.webp")
                    assert sample.ok, "Sample collection did not load"
                    controls = page.locator(".pdp-gallery-controls button[data-index]")
                    assert controls.count() == 5, "Gallery control count"
                    sources = set()
                    for idx in range(1, 5):
                        controls.nth(idx).click()
                        assert controls.nth(idx).get_attribute("aria-pressed") == "true", "Finish selection failed"
                        expected = f"assets/{slug}-finish-{idx}.webp"
                        assert stage.get_attribute("src") == expected, "Main image did not change"
                        assert stage.evaluate("(i) => i.decode().then(() => i.naturalWidth > 0)"), "Selected image did not load"
                        sources.add(stage.get_attribute("src"))
                        finish = page.locator(f'#pvc-finish-selector button[data-index="{idx-1}"]')
                        assert finish.get_attribute("aria-pressed") == "true", "Swatch selection did not sync"
                        finish.click()
                        assert stage.get_attribute("src") == expected, "Swatch failed to select image"
                    assert len(sources) == 4
                    controls.first.click()
                    assert controls.first.get_attribute("aria-pressed") == "true"
                    assert stage.get_attribute("src") == f"assets/{slug}-sample-collection.webp"
                    planner = page.locator("#wf-inline-quantity, .wf-sheet-planner, .wf-final-planner")
                    assert planner.count() == 0, "Unexpected inline calculator"
                    planning = page.locator('section[aria-labelledby="wf-detail-planning"]')
                    assert planning.is_visible(), "Quantity guidance not visible"
                    assert len(planning.inner_text().strip()) > 100, "Quantity guidance missing"
                    assert page.locator('a[href="interior-cost-calculator.html"]').count() > 0, "Separate estimate link missing"
                    estimate = context.request.get(f"{BASE}/interior-cost-calculator.html")
                    assert estimate.ok, "Separate estimate page unavailable"
                else:
                    controls = page.locator("button[data-photo][data-finish]")
                    assert controls.count() >= 4, "Missing finish controls"
                    controls.nth(1).click()
                    assert controls.nth(1).get_attribute("aria-pressed") == "true", "Finish selection failed"
                overflow = page.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth")
                if overflow > 3:
                    result["failures"].append(f"Horizontal overflow: {overflow}px")
            except Exception as exc:
                result["failures"].append(str(exc))
            result["failures"].extend(errors)
            result["failures"].extend(f"HTTP error: {url}" for url in sorted(set(bad)))
            try:
                page.screenshot(path=str(OUT / f"{slug}-{label}.png"), full_page=True, timeout=20000)
            except Exception as exc:
                result["failures"].append(f"Screenshot: {exc}")
            results.append(result)
            print(json.dumps(result), flush=True)
            page.close()
        context.close()
    browser.close()
(OUT / "report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
assert len(results) == 28
assert not any(r["failures"] for r in results), "Browser acceptance failures; see exported report and screenshots."
