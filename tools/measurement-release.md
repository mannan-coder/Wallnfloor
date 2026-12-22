# Analytics only

Use the single GTM container GTM-MC8M8FPG. No AdSense loader, new consent records or prompts. The loader checks Global Privacy Control but no longer reads old site preferences or sets country defaults. The standard Analytics tag may use cookies automatically, including for visitors who previously declined. Do not deploy where this conflicts with consent obligations. Verify applicable permission and deployment regions before rollout. Keep ads off. Reassess the CMP requirements before enabling ads.

Run node tests/measurement.cjs and node tests/global-browser.cjs with Chromium installed. In Preview inspect the live container destinations and check that a page load generates one page_view. Test a campaign landing URL, quote and calculator events. Inspect automatic outbound and form events for personal data before publishing. Browser and GTM settings can affect delivery.

Keep tests and tools off the web server. Back up the current site, replace files from the package in public_html and purge caches.
