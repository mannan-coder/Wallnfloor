# Final production release candidate — 16 December 2026

Base: preview/unified-jost-site commit 120b9485546ead18e45aad041c2a1daf68a1a93c. Premium layout, Jost typography, menu-based motion control, inline looping video logic and nested calculator schema are preserved. No live deployment or ad activation performed.

## Changes
- Calculator engine rejects nonnumeric coercions; optional zero fields and blank maximum quotes work without hiding invalid ranges. Report receives focus. All calculator cache revisions updated.
- Room estimator requires wall height only when wallpaper is selected; fallback description matches the four actual room tools.
- Removed unverified homepage project/experience numbers in its fallback and qualified specific wallpaper/UV/adhesive claims.
- Contact form provides a real WhatsApp draft link if a popup is blocked; clears link when inputs change.
- Preview paths blocked by Apache; development folders restricted; SEO and browser QA exclude preview documents.
- Added 30 passing calculation-engine assertions.

## Release gate
Full-site source and browser regression, mobile and desktop Lighthouse, accessibility, real production HTTP headers, GA4/GTM and Search Console still require verified results. Business must verify all rates, remaining claims, image/video rights, authorship and dates. Ads remain disabled intentionally until Google approval, live ads.txt, applicable CMP/consent and publisher setup are verified. Do not upload the complete development repository to the public document root.

## QA follow-up
First release workflow: source SEO (148 unique titles/descriptions, no reported broken references), 328 render checks, 24 calculator browser checks and 14 brand checks passed; Lighthouse report generation passed. Consent browser test failed because it targeted a retired ID and button label; updated to exercise the actual granular preferences flow. New article-body duplicate audit added and final ZIP promotion requires every workflow job to succeed. Lighthouse metrics are reported, not silently equated with a performance pass. Live hosting, Search Console and Google AdSense account acceptance remain external gates.

The editorial gate found one reused CTA paragraph across 11 articles and no near-duplicate article pairs. Replaced the 11 generic paragraphs with relevant measuring, installation and product-selection advice; updated their sitemap and schema modification dates. Subsequent CI must validate the final commit.

## Performance and media follow-up
Latest source gate passed: 148 pages, 565 JSON-LD objects, 1,390 image tags, 2,146 internal link edges; zero reported duplicates, broken local references or missing ALT attributes. Mobile Lighthouse was below target. Replaced blocking Google Fonts CSS import with locally hosted OFL Jost variable subsets, corrected Contact hero preload, reused cached raw template request, and kept desktop video looping while mobile defaults to poster with explicit playback available from the menu. Added dedicated media-control regression. Re-measure performance before declaring targets achieved.

User-requested mobile autoplay restored: normal mobile visitors receive muted inline looping video, with one visible video at a time; reduced-motion, Save-Data and 2G defaults remain respected. Browser regression now checks actual hero playback and playback transfer to the wallpaper section.
