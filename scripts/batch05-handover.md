# Batch 05: monetization and security handover

Advertising stays disabled. The existing publisher ID and ads.txt authorization are retained. A hidden placement inventory is supplied on articles and calculators without an AdSense request or blank visual gap. This is not an approved or active AdSense integration.

## Activation gate (account owner)
1. Check AdSense Sites status and Policy Center; confirm the publisher ID and ads.txt after live deployment.
2. In AdSense Privacy & messaging, configure a Google-certified TCF CMP for EEA, UK and Switzerland and applicable US state messages; review other applicable jurisdictions. The local analytics banner is not a certified advertising CMP. Coordinate it with the chosen CMP; do not infer ad consent from analytics consent.
3. Create real responsive display ad units in the publisher account. Review article and calculator placement inventory individually against content and policy, disable intrusive auto formats, keep placements separated from buttons/navigation and reserve dimensions before eligible requests. Never encourage ad clicks or test with real ad clicks.
4. Implement and test the provider-specific CMP/ad integration before enabling ad scripts. Update the privacy notice to describe the actual serving configuration. Do not simply remove the hidden attribute or add the old global AdSense loader.
5. Confirm GTM container GTM-MC8M8FPG and GA4 property in Tag Assistant. Map allowlisted events wf_whatsapp_click, wf_phone_click, wf_email_click, wf_consultation_whatsapp_open, wf_calculator_estimate_generated, wf_calculator_quote_click, wf_maps_open to GA4; do not label a WhatsApp open as a completed sale. Configure built-in and additional consent checks; disable unneeded enhanced-measurement form/outbound tracking and prevent query strings or contact/quote text reaching analytics. Review all existing container tags, including advertising tags. Live GTM publishing is not performed from source code.
6. Confirm actual hosting log retention, contact-data retention and commercial terms with the business owner. Standard payment milestones remain 50/40/10; custom or other deposit schedules must explicitly total 100%. No invented custom balance or legal compliance certification.
7. Validate headers, redirect and access controls on Hostinger/LiteSpeed; strict script/style CSP is report-only because existing template runtime evaluates code and uses inline styles. No report collection endpoint is configured. Remove unsafe runtime patterns before a strict enforcement rollout.

References:
- https://support.google.com/adsense/answer/13554116
- https://developers.google.com/tag-platform/security/guides/consent
- https://support.google.com/publisherpolicies/answer/48182

Tests use mocked external endpoints at a simulated production origin; no actual analytics, AdSense or WhatsApp request is sent. Account approval, live CMP configuration, tag publication and production header checks remain external launch gates.
