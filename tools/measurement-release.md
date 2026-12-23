# Analytics only

Use the single GTM container GTM-MC8M8FPG. No AdSense loader, new consent records or prompts. A prior Essential only choice and Global Privacy Control suppress the loader. The EEA, UK and Switzerland have analytics storage denied via Google regional defaults. Elsewhere the standard Analytics tag may set cookies automatically. Verify applicable permission and deployment regions before rollout. Keep ads off. Reassess the CMP requirements before enabling ads.

Run node tests/measurement.cjs and node tests/global-browser.cjs with Chromium installed. In Preview inspect the live container destinations and check that a page load generates one page_view. Test a campaign landing URL, quote and calculator events. Inspect automatic outbound and form events for personal data before publishing. Browser and GTM settings can affect delivery.

Keep tests and tools off the web server. Back up the current site, replace files from the package in public_html and purge caches.

## Enquiry privacy release gate

Keep existing page-view and regional consent configuration. Do not introduce a global consent prompt. In GA4 Enhanced Measurement disable automatic outbound clicks and form interactions if they cannot be safely sanitized; retain page views and existing safe custom events. Inspect all GTM tags and variables for DOM form values, link URLs and user-provided data. Use dummy name, phone and message to test normal WhatsApp launch and popup-blocked fallback; inspect decoded analytics requests for those values. Verify one consultation intent event per submission and confirm the full enquiry reaches WhatsApp. The event is an intent, not a confirmed message. Compare page-view and campaign reporting before and after. These are manual release gates, not completed tests.
