# European privacy message

Configure Google AdSense Privacy & messaging for wallnfloor.com. Publish the European message with accept, reject, manage and revocation controls, and enable both advertising and analytics consent mode support. Review account-wide impact. Keep Auto ads disabled until separately approved. Do not add another AdSense or GA script.

Google's message determines eligibility for the EEA, UK and Switzerland. A grant starts analytics. A non-applicable response starts standard GA4 with the regional storage defaults. This is not a legal determination for other markets. Check applicable rules before expanding to new audiences. Legacy local choices from the removed banner are not imported. GPC suppresses this loader. Failure, missing configuration or no callback leaves GTM off.

Test Google message visibility, reject, reopen, accept, withdrawal, and a non-European location before production campaigns. Verify one page view and check that no personal data reaches automatic outbound events.
 
Run node tests/measurement.cjs and node tests/global-browser.cjs with Chromium installed. In Preview inspect the live container destinations and check that a page load generates one page_view. Test a campaign landing URL, quote and calculator events. Inspect automatic outbound and form events for personal data before publishing. Browser and GTM settings can affect delivery.

Keep tests and tools off the web server. Back up the current site, replace files from the package in public_html and purge caches.
