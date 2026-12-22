# WallnFloor measurement release

Publish the changed public HTML, JS and CSS files only. Keep tools, logs, tests and Git metadata outside public_html. Purge the HTML and script cache. Run node tests/measurement.cjs before release.

## Baseline

The default is opt-in, including unknown locations. No action or dismissal leaves analytics storage denied. Check existing hosting reports independently. For Apache combined logs from this host only, run python tools/count_page_requests.py access.log > daily.csv locally. Compare equal complete weeks in the same timezone. Counts include repeat requests and can include unrecognised bots. Never add them to GA4 users.

## GTM-MC8M8FPG

Export a backup before editing. Preview the published container and identify all destinations. Ensure a single Google tag sends one page_view per full navigation to G-2KHFN7QFXQ. Inspect the tag sending wallnfloor before changing it. Do not install a second GA snippet. Disable unnecessary tags, automatic form collection and any outbound collection that sends customer messages. In GA4 Data Redaction include text, phone, email, name and message. Confirm link_url contains no message or identifiers in network traffic.

After opt-in, use a GTM custom event trigger matching this regex with one GA4 event tag using the built-in Event variable as its name:

    ^wf_(calculator_start|calculator_estimate_generated|calculator_quote_click|get_quote_click|gallery_open|product_view|motion_enable_click|phone_click|email_click|consultation_whatsapp_open|maps_open)$

Require analytics_storage granted. Pass only wf_page_path and wf_page_type from data layer variables. Do not forward wf_whatsapp_click while a GA4 click-based whatsapp_click rule exists. Do not sum quote intent and WhatsApp as unique leads. If disabling outbound clicks, first replace the derived WhatsApp event with a single tested GTM mapping. Do not send generate_lead without confirmed inquiry receipt.

## Regional rollout

Only after reviewing the region's permitted measurement, consent notices, published container, and actual network payloads, the trusted edge may insert <meta name="wf-measurement" content="advanced-reviewed"> before gtm-config.js in eligible HTML responses only. Never insert globally or based on a browser hint. Partition CDN cache by eligibility, including the default. No review or no region signal means omit the marker. Global Privacy Control suppresses the advanced bootstrap. No ad permission is granted here. In advanced mode Google tags may send denied-state signals. Verify no analytics cookies, marketing tags, personal URLs or custom events before consent. Remove marker and purge cache to roll back. Test accept, decline, dismiss, revoke, reload and cross-tab changes in Tag Assistant.

## Advertising

No ads are enabled. After approval use AdSense Privacy & messaging, configure the applicable certified CMP, coordinate analytics and ad choices so prompts do not overlap, and update both policies before launch. Exclude errors and non-content pages. Test the consent optimization option if offered. Compare earnings, coverage, viewability and Page RPM by device and country over comparable weeks. Avoid placements near WhatsApp, quote or calculator buttons.

## Offline diagnosis

Open tools/traffic.html locally in Chrome. Use uncompressed Apache combined logs or CSV with ISO dates and full GET request lines. Validate parsed totals against the original export. Exclude partial days, overlap, bot requests and development visits. Google referrals are a subset, not Search Console clicks. Do not share raw IP or query logs.

Run py tools/gtm_review.py container.json against a local export of the published container. This reports review candidates, not a conclusive duplicate count. Keep both the export and this tool off the public server.

## Hostinger regional option

Before rollout preview the reviewed GTM workspace, disable automatic form and outbound URL capture if it sends personal data, and confirm the published version has only the intended tags. Confirm that limited measurement is appropriate for the audience. Upload the two policy pages and gtm-config.js, then wf-region.php last. Use HTTPS www only. Purge CDN and LiteSpeed caches and exclude /wf-region.php from all caching. The PHP endpoint accepts only server GeoIP variables GEOIP_COUNTRY_CODE or GEOIP2_COUNTRY_CODE for Pakistan. It does not accept browser country hints, query parameters or proxy country headers. If PHP or GeoIP is unavailable, keep basic mode. Test /wf-region.php in Pakistan for {"limited":true} and outside Pakistan for false. Never hardcode true. Remove the PHP endpoint to disable regional rollout. Do not enable the separate edge marker at the same time.
