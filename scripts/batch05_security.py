"""Batch 05: fail-closed ad readiness, privacy and security source migration."""
from pathlib import Path
import json,re,html
ROOT=Path(__file__).resolve().parents[1]
PUB='ca-pub-8770030989673919'
CSS='<link rel="stylesheet" href="assets/css/privacy-controls.css?v=1">'
JS='<script src="gtm-config.js?v=3" defer></script>'
AD_RE=r'<script\b[^>]*\bsrc\s*=\s*["\']https?://[^"\']*(?:googlesyndication\.com|doubleclick\.net)[^"\']*["\'][^>]*>[\s\S]*?</script\s*>'
GTM_RE=r'<script\b[^>]*\bsrc\s*=\s*["\'](?:\./)?gtm-config\.js(?:\?[^"\']*)?["\'][^>]*>[\s\S]*?</script\s*>'
PRE_RE=r'<link\b[^>]*(?:href\s*=\s*["\']https?://[^"\']*(?:googletagmanager\.com|googlesyndication\.com|doubleclick\.net|google-analytics\.com)[^"\']*["\'])[^>]*>'
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):p.write_text(s,encoding='utf-8')
def slot(pos):
    return '<aside class="wf-ad-slot" hidden aria-label="Advertisement" data-wf-ad-position="'+pos+'"><p>Advertisement</p></aside>'
def replace_card(s,number,heading,paragraphs):
    pattern=r'<div class="wf-legal-card">\s*<h2\b[^>]*>\s*'+str(number)+r'\.[\s\S]*?</div>'
    content='<div class="wf-legal-card"><h2 style="font-family:var(--font-display);font-weight:600;font-size:1.15rem;color:var(--accent-gold);margin:0 0 .8rem;">'+str(number)+'. '+heading+'</h2>'+''.join('<p style="color:var(--text-dim);line-height:1.75;margin:0 0 .7rem;">'+p+'</p>' for p in paragraphs)+'</div>'
    s,n=re.subn(pattern,lambda m:content,s,count=1,flags=re.I)
    assert n==1,('legal card missing',number)
    return s
def privacy(s):
    s=s.replace('Last updated: July 2026','Last updated: December 2026')
    s=replace_card(s,1,'Overview &amp; contact',['Wall &amp; Floor Home Interior operates this website and handles customer enquiries. This policy explains the information involved when using the website, calculators, optional analytics and our contact channels.','Contact us at <a href="mailto:info@wallnfloor.com">info@wallnfloor.com</a>, +92 300 2444460, or Shop # 1, Ashraf Plaza, Opposite Meezan Bank, Adyala Road, Rawalpindi.'])
    s=replace_card(s,2,'Information we receive',['The calculators run in your browser. Room dimensions and estimate amounts are not sent by our website analytics events. If you choose to request a quote, the relevant estimate may be included in a WhatsApp message that you review before sending.','The consultation form prepares your name, phone number, selected interest and message locally, then opens WhatsApp. It does not submit to a website database. When you choose to send a message, email or call, we receive the information you provide through that channel.','Our hosting provider may process standard request and security logs, including IP address, request path and browser information. Optional analytics can process technical and usage information only after your choice.'])
    s=replace_card(s,3,'Why we use information',['We use enquiries to respond, prepare estimates, coordinate measurements or installation, and handle customer service. Website logs can support delivery and security. Optional analytics help us understand how pages and tools are used.','The website sends only predefined interaction event names and page paths to the analytics data layer; it does not intentionally include contact details, calculator measurements, estimate amounts or WhatsApp message contents in those events.'])
    s=replace_card(s,4,'Cookies and optional analytics',['Your analytics choice is stored in your browser for up to 180 days. Essential functionality does not require you to allow analytics. On the production website, Google Tag Manager is loaded only if you choose Allow analytics. You can withdraw that choice using Cookie settings at the bottom of the page.','Google may process analytics data under its own policies: <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">Google Privacy Policy</a>. You can also clear cookies and local storage in your browser. Withdrawal stops future optional analytics from our website; it does not automatically erase information already processed.'])
    s=replace_card(s,5,'Advertising',['Advertising is not active in this website configuration. A Google AdSense publisher identifier and ads.txt record may be present for site verification, but no ad-serving script is loaded by our website.','Before activating advertisements, we will update this notice and implement the applicable consent and publisher requirements.'])
    s=replace_card(s,6,'External services',['WhatsApp, email links, social platforms and Google Maps are external services. Opening them may share technical information and the information you choose to provide with the relevant provider. The embedded map loads only when you request it. Review the provider’s privacy policy before using its service.','Do not enter passwords, financial account details or other sensitive information in a consultation or calculator message.'])
    s=replace_card(s,7,'Data retention and your choices',['We retain enquiry and business information for as long as reasonably needed to respond, provide services, maintain records or meet applicable obligations. Exact retention can depend on the service and the record. Contact us for access, correction, deletion or other requests that apply to your information.','We take reasonable steps to protect information, but no website or communication service can guarantee absolute security.'])
    s=replace_card(s,8,'Contact us about privacy',['For privacy questions or requests, email <a href="mailto:info@wallnfloor.com">info@wallnfloor.com</a> or contact +92 300 2444460. We will respond in accordance with applicable requirements.'])
    return s
def terms(s):
    s=s.replace('Last updated: July 2026','Last updated: December 2026')
    s=s.replace('All initial estimates provided via WhatsApp, telephone, or digital messaging are preliminary estimates','All website calculator estimates and initial estimates provided via WhatsApp, telephone, or digital messaging are preliminary estimates')
    s=s.replace('40% payment is due upon physical arrival of materials at the client\'s project site in Rawalpindi or Islamabad.','For the standard 50% deposit schedule, 40% is due upon material arrival at the client’s project site. For custom orders or a different advance, the remaining milestones must be set out in the written quotation.')
    s=s.replace('The remaining 10% balance is payable immediately upon completion of installation and client sign-off.','Under the standard 50% / 40% schedule, the remaining 10% is payable upon completion and sign-off. For other schedules, the agreed balance applies. All milestones together must equal 100% of the agreed price.')
    return s
def contact(s):
    if 'data-wf-load-map' not in s:
        s,n=re.subn(r'<iframe\b[^>]*src="https://maps\.google\.com/maps[^"]*"[^>]*></iframe>', '<div class="wf-map-preview"><div><button type="button" data-wf-load-map="true">Load showroom map</button><p>Google Maps will receive a request when you load the map. You can also use the directions link below.</p></div></div>',s,count=1,flags=re.I);assert n==1,'map missing'
    s=s.replace('Submitting opens WhatsApp with your details pre-filled so our design team can respond right away.','This opens WhatsApp with your details pre-filled; review the message before sending it. Please do not include sensitive information. See our <a href="privacy-policy.html" style="color:var(--accent-gold);">privacy policy</a>.')
    old="if (!formName || formName.trim() === '') {"
    if old in s:
        s=s.replace(old,"if (!formName || formName.trim() === '' || formName.trim().length > 100) {",1)
        s=s.replace("nextState.formNameError = 'Please Enter Your Name';","nextState.formNameError = 'Enter a name (maximum 100 characters).';",1)
        s=s.replace("if (!formPhone || formPhone.trim() === '') {","if (!formPhone || !/^\\+?[\\d\\s().-]+$/.test(formPhone.trim()) || !/^\\d{7,15}$/.test(formPhone.replace(/\\D/g,''))) {",1)
        s=s.replace("nextState.formPhoneError = 'Please Enter Your Phone Number';","nextState.formPhoneError = 'Enter a valid phone number (7–15 digits).';",1)
        s=s.replace("formMessage ? `Details: ${formMessage.trim()}` : null","formMessage ? `Details: ${formMessage.trim().slice(0, 1200)}` : null",1)
        s=s.replace("    window.open(`https://wa.me/${waNumber}?text=${encodeURIComponent(lines)}`, '_blank', 'noopener');","    window.WFTrack?.('consultation_whatsapp_open');\n    window.open(`https://wa.me/${waNumber}?text=${encodeURIComponent(lines)}`, '_blank', 'noopener,noreferrer');",1)
    assert 'consultation_whatsapp_open' in s and 'formMessage.trim().slice(0, 1200)' in s, 'contact tracking/validation migration incomplete'
    return s
def update(p,s):
    s,n=re.subn(AD_RE,'<!-- Ad serving disabled pending verified publisher consent configuration. -->',s,flags=re.I)
    s=re.sub(PRE_RE,'',s,flags=re.I)
    # Remove legacy ad containers, never add a real ad request.
    s=re.sub(r'<ins\b[^>]*class="[^"]*\badsbygoogle\b[^"]*"[^>]*>[\s\S]*?</ins>','',s,flags=re.I)
    s=re.sub(r'<script\b[^>]*>\s*\(adsbygoogle\s*=\s*window\.adsbygoogle\s*\|\|\s*\[\]\)\.push\(\s*\{\s*\}\s*\)\s*;?\s*</script>','',s,flags=re.I)
    s,k=re.subn(GTM_RE,'',s,flags=re.I)
    if p.name=='404.html':return s,n,0
    s=s.replace(CSS,'')
    s=s.replace('</head>',CSS+'\n'+JS+'\n</head>',1)
    s=re.sub(r'<!-- wf-ad-inventory-start -->[\s\S]*?<!-- wf-ad-inventory-end -->\s*','',s)
    count=0
    if p.name.startswith('blog-'):
        # A single non-interactive future placement, after existing reading content and before new insights.
        m=re.search(r'<h2\b[^>]*id="editorial-insight-2"[^>]*>',s,re.I)
        if m:
            s=s[:m.start()]+'<!-- wf-ad-inventory-start -->'+slot('article-mid')+'<!-- wf-ad-inventory-end -->\n'+s[m.start():];count=1
    elif p.name.endswith('-calculator.html'):
        # Place below informational tools / FAQ, not beside Calculate or result actions.
        m=re.search(r'<footer\b[^>]*>',s,re.I)
        if m:
            s=s[:m.start()]+'<!-- wf-ad-inventory-start -->'+slot('calculator-after-guide')+'<!-- wf-ad-inventory-end -->\n'+s[m.start():];count=1
    if p.name=='privacy-policy.html':s=privacy(s)
    if p.name=='terms-conditions.html':s=terms(s)
    if p.name=='contact-us.html':s=contact(s)
    if p.name=='interior-cost-calculator.html' and "WFTrack?.('calculator_estimate_generated')" not in s:
        s=s.replace('      box.hidden=false;','      box.hidden=false;\n      window.WFTrack?.(\'calculator_estimate_generated\');',1)
    # Every explicitly external blank-target anchor is isolated from window.opener.
    def rel(m):
        tag=m[0]
        if not re.search(r'\btarget=["\']_blank["\']',tag,re.I):return tag
        v=re.search(r'\brel=(["\'])(.*?)\1',tag,re.I)
        vals=list(dict.fromkeys((v[2].split() if v else [])+['noopener','noreferrer']))
        return tag[:v.start()]+ 'rel="'+' '.join(vals)+'"'+tag[v.end():] if v else tag[:-1]+' rel="noopener noreferrer">'
    s=re.sub(r'<a\b[^>]*>',rel,s,flags=re.I)
    return s,n,count
def headers():
    p=ROOT/'.htaccess';s=read(p)
    if '# Batch 05 security baseline' not in s:
        # Avoid duplicate onsuccess/always copies of these response headers.
        s=re.sub(r'^\s*Header set (?:X-Content-Type-Options|X-Frame-Options|Referrer-Policy) [^\n]+\n','\n',s,flags=re.M)
        s+=r'''
# Batch 05 security baseline. Validate on actual Apache/LiteSpeed hosting before release.
Options -Indexes
<IfModule mod_rewrite.c>
    RewriteEngine On
    RewriteRule ^(?:scripts|\.git|\.github)(?:/|$) - [F,L,NC]
    RewriteRule ^(?:batch0[0-9]-.*|package-lock|package|composer(?:\.lock)?)\.json$ - [F,L,NC]
</IfModule>
<IfModule mod_headers.c>
    Header always set X-Content-Type-Options "nosniff"
    Header always set X-Frame-Options "SAMEORIGIN"
    Header always set Referrer-Policy "strict-origin-when-cross-origin"
    Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
    Header always set Strict-Transport-Security "max-age=86400"
    Header always set Content-Security-Policy "object-src 'none'; base-uri 'self'; frame-ancestors 'self'; form-action 'self' https://wa.me"
    # Report-only for script/style until the legacy inline/eval design runtime is replaced.
    Header always set Content-Security-Policy-Report-Only "default-src 'self'; script-src 'self' https://www.googletagmanager.com https://unpkg.com; style-src 'self' https://fonts.googleapis.com; img-src 'self' data: https:; font-src 'self' https://fonts.gstatic.com; connect-src 'self' https://www.google-analytics.com https://*.google-analytics.com https://www.googletagmanager.com; frame-src https://maps.google.com https://www.google.com; object-src 'none'; base-uri 'self'"
</IfModule>
'''
        write(p,s)
def main():
    pages=sorted(p for p in ROOT.glob('*.html') if not p.name.startswith('google'))
    report={'pages':len(pages),'changed':0,'direct_ad_scripts_removed':0,'inactive_ad_inventory':0,'errors':[],'remaining_external_embeds':[]}
    for p in pages:
        old=read(p);new,n,count=update(p,old)
        report['direct_ad_scripts_removed']+=n;report['inactive_ad_inventory']+=count
        if old!=new:write(p,new);report['changed']+=1
        if re.search(AD_RE,new,re.I) or re.search(r'adsbygoogle\s*\.\s*push',new):report['errors'].append([p.name,'direct ad serving remains'])
        if p.name!='404.html' and len(re.findall(GTM_RE,new,re.I))!=1:report['errors'].append([p.name,'consent script count'])
        for f in re.findall(r'<iframe\b[^>]*src=["\'](https?://[^"\']+)["\']',new,re.I):report['remaining_external_embeds'].append([p.name,f])
        for tag in re.findall(r'<aside\b[^>]*class="wf-ad-slot"[^>]*>',new):
            if not re.search(r'\bhidden\b',tag):report['errors'].append([p.name,'visible inactive ad slot'])
    f=ROOT/'assets/js/calculator-report.js';s=read(f)
    if "WFTrack?.('calculator_estimate_generated')" not in s:
        assert 'box.hidden=false;' in s
        write(f,s.replace('box.hidden=false;','box.hidden=false;window.WFTrack?.(\'calculator_estimate_generated\');',1))
    headers()
    # Update the dates only for materially changed policy and contact content.
    sm=ROOT/'sitemap.xml';raw=read(sm)
    def lastmod(m):
        block=m[0]
        if any('/'+p+'</loc>' in block for p in ['privacy-policy.html','terms-conditions.html','contact-us.html']):
            block=re.sub(r'<lastmod>[^<]+</lastmod>','<lastmod>2026-12-14</lastmod>',block)
        return block
    write(sm,re.sub(r'<url>[\s\S]*?</url>',lastmod,raw))
    if read(ROOT/'ads.txt').strip()!='google.com, pub-8770030989673919, DIRECT, f08c47fec0942fa0':report['errors'].append('ads.txt publisher mismatch')
    report['publisher_id']=PUB;report['advertising_active']=False
    report['account_checks_required']=['AdSense site approval and certified CMP','GTM container tag/consent review','GA4 property and event mapping','Hosting headers and server logs retention','Owner approval of commercial terms and retention']
    write(ROOT/'batch05-source-report.json',json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    if report['errors']:raise SystemExit(1)
if __name__=='__main__':main()
