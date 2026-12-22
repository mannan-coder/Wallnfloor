# WallnFloor measurement release

Publish the changed public HTML, JS and CSS files only. Keep tools, logs, tests and Git metadata outside public_html. Purge the HTML and script cache. Run node tests/measurement.cjs before release.

## Baseline

Google Tag Manager waits for the Google CMP result. Storage defaults to denied. A saved Essential only choice prevents loading. No action or dismissal leaves analytics storage denied. Check existing hosting reports independently. For Apache combined logs from this host only, run python tools/count_page_requests.py access.log > daily.csv locally. Compare equal complete weeks in the same timezone. Counts include repeat requests and can include unrecognised bots. Never add them to GA4 users.

## GTM-MC8M8FPG

Export a backup before editing. Preview the published container and identify all destinations. Ensure a single Google tag sends one page_view per full navigation to G-2KHFN7QFXQ. Inspect the tag sending wallnfloor before changing it. Do not install a second GA snippet. Disable unnecessary tags, automatic form collection and any outbound collection that sends customer messages. In GA4 Data Redaction include text, phone, email, name and message. Confirm link_url contains no message or identifiers in network traffic.

After opt-in, use a GTM custom event trigger matching this regex with one GA4 event tag using the built-in Event variable as its name:

    ^wf_(calculator_start|calculator_estimate_generated|calculator_quote_click|get_quote_click|gallery_open|product_view|motion_enable_click|phone_click|email_click|consultation_whatsapp_open|maps_open)$

Require analytics_storage granted. Pass only wf_page_path and wf_page_type from data layer variables. Do not forward wf_whatsapp_click while a GA4 click-based whatsapp_click rule exists. Do not sum quote intent and WhatsApp as unique leads. If disabling outbound clicks, first replace the derived WhatsApp event with a single tested GTM mapping. Do not send generate_lead without confirmed inquiry receipt.

## Google CMP rollout

Staging only. Keep Auto ads off until advertising is approved and separately enabled. Before deployment configure a European message for wallnfloor.com in AdSense Privacy & messaging, with consent, decline and manage options. Enable both advertising and analytics consent mode support. Review account-wide effects first. The website loads the publisher script. Do not add a second copy in GTM. Never deploy while the message is unconfigured. Test the published message and footer control on the target site.

The site waits for Google's consent result. No response or unconfigured analytics keeps GTM off. An inapplicable European message is not a grant. It allows limited measurement and manual footer controls only, unless the visitor has already opted in. A script load failure does not start automatic measurement. Prior site refusals prevent automatic startup. No regional auto-grants. Verify Google consent and withdrawal in Tag Assistant, check opt-out persistence, check a single page_view per navigation, confirm no customer information in outbound events, and test non-European fallback and GPC. Roll back the three public files together to ff49bb5 if consent messaging fails.
 
## Offline diagnosis

Open tools/traffic.html locally in Chrome. Use uncompressed Apache combined logs or CSV with ISO dates and full GET request lines. Validate parsed totals against the original export. Exclude partial days, overlap, bot requests and development visits. Google referrals are a subset, not Search Console clicks. Do not share raw IP or query logs.

Run py tools/gtm_review.py container.json against a local export of the published container. This reports review candidates, not a conclusive duplicate count. Keep both the export and this tool off the public server.
