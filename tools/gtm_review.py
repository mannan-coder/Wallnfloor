"""Run locally: py tools/gtm_review.py container.json
Static review only. Does not contact Google or print IDs, tag code, or user data.
"""
import json, sys
from pathlib import Path
from collections import Counter

def review(export):
    container = export.get('containerVersion', {})
    if not isinstance(container.get('tag'), list):
        raise ValueError('Expected a GTM web container export')
    if container.get('container', {}).get('publicId') != 'GTM-MC8M8FPG':
        raise ValueError('Verify that this is the WallnFloor container')
    triggers = {t['triggerId']:t['type'] for t in container.get('trigger', [])}
    triggers['2147479553'] = 'PAGEVIEW'
    results = []
    for n, tag in enumerate(container['tag'],1):
        if tag.get('paused'): continue
        kind=tag.get('type','unknown')
        values=json.dumps(tag.get('parameter',[]))
        risks=[]
        if kind in ('googtag','gaawc'): risks.append('config: check automatic page_view')
        if 'page_view' in values: risks.append('check explicit page_view')
        if 'whatsapp_click' in values: risks.append('check overlap with GA4 derived click')
        if 'wallnfloor' in values.lower(): risks.append('review wallnfloor mapping')
        # Flag potential personal-data sources without printing their values.
        lowered = values.lower()
        if any(key in lowered for key in ('link_url', 'click url', 'click text', 'form_text', 'form_destination', 'form_id')):
            risks.append('review automatic link/form parameters for personal data')
        if any(key in lowered for key in ('user_data', 'user_id', 'email', 'phone', 'enhanced_conversion')):
            risks.append('review identity and contact-data mapping')
        if any(key in lowered for key in ('page_location', 'page_referrer', 'page url', 'referrer')):
            risks.append('verify sanitized page and referrer overrides')
        if any(key in lowered for key in ('enhanced_measurement', 'send_page_view', 'outbound')):
            risks.append('review automatic collection and duplicate events')
        if kind=='html': risks.append('manual custom HTML review')
        if 'G-2KHFN7QFXQ' in values: risks.append('GA4 destination literal found')
        events=[triggers.get(i,'unknown') for i in tag.get('firingTriggerId',[])]
        if any(x in ('PAGEVIEW','INIT','CONSENT_INIT','DOM_READY','WINDOW_LOADED') for x in events):
            risks.append('test before user response')
        results.append((n,kind,events,tag.get('consentSettings',{}).get('consentStatus','unspecified'),risks))
    return results

if __name__=='__main__':
    rows=review(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
    print('Active tag types:',dict(Counter(x[1] for x in rows)))
    for n,kind,events,status,risks in rows:
        print(n,kind,','.join(events),status,' | '.join(risks))
    print('GA4 stream settings: separately verify outbound clicks, form interactions, site search, URL redaction and automatic page views.')
    print('Verify trigger conditions, variables, built-in consent checks and network requests in Preview. No automatic pass.')
