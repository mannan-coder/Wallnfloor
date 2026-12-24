"""Browser verification against a simulated production origin; never contact live Google or WhatsApp."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
from playwright.sync_api import sync_playwright
import json,mimetypes
ROOT=Path(__file__).resolve().parents[1]
ORIGIN='https://www.wallnfloor.com'
issues=[];checks=[]
def check(condition,label):
    if not condition:issues.append(label)
def setup(browser,width=375,production=True,gpc=False):
    ctx=browser.new_context(viewport={'width':width,'height':812},reduced_motion='reduce')
    requests=[]
    base=ORIGIN if production else 'http://127.0.0.1:8081'
    def handle(r):
        u=urlsplit(r.request.url);requests.append(r.request.url)
        if u.hostname in ('www.wallnfloor.com','127.0.0.1'):
            p=(ROOT/(unquote(u.path).lstrip('/') or 'index.html')).resolve()
            if not p.is_relative_to(ROOT) or not p.is_file():return r.fulfill(status=404,body='Not found')
            mime=mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
            return r.fulfill(status=200,content_type=mime,body=p.read_bytes())
        if u.hostname=='www.googletagmanager.com':return r.fulfill(status=200,content_type='application/javascript',body='window.wfMockGTM=true;')
        if u.hostname=='maps.google.com':return r.fulfill(status=200,content_type='text/html',body='<title>Mock map</title><p>Map preview</p>')
        r.abort()
    ctx.route('**/*',handle)
    ctx.add_init_script("Object.defineProperty(navigator, 'globalPrivacyControl', {get:()=>"+str(gpc).lower()+", configurable:true}); window.open=(url,target,features)=>{window.wfTestOpened=String(url);return null;};")
    page=ctx.new_page();page.set_default_timeout(15000)
    return ctx,page,base,requests
def gtm_count(req):return sum(urlsplit(x).hostname=='www.googletagmanager.com' for x in req)
def ad_count(req):return sum(any(y in (urlsplit(x).hostname or '') for y in ('googlesyndication.com','doubleclick.net')) for x in req)
def events(page):
    return page.evaluate("(window.dataLayer||[]).filter(x=>x&&typeof x.event==='string'&&x.event.startsWith('wf_'))")
def accept(page,label='Accept all'):
    page.get_by_role('button',name=label,exact=True).click()
    page.locator('#wf-cookie-banner').wait_for(state='detached')
def ready(page,base,path):
    page.goto(base+'/'+path,wait_until='domcontentloaded')
    page.locator('h1:visible').first.wait_for()
    page.wait_for_function("typeof window.WFTrack==='function'")
with sync_playwright() as p:
    browser=p.chromium.launch()
    for w in [375,1440]:
        ctx,page,base,req=setup(browser,w)
        ready(page,base,'blog.html')
        page.wait_for_function('window.wfMockGTM===true')
        check(gtm_count(req)==1 and ad_count(req)==0,f'{w}: default measurement requests')
        check(page.evaluate("window.WFTrack('whatsapp_click')"),f'{w}: allowlisted event rejected')
        check(not page.evaluate("window.WFTrack('unapproved_event')"),f'{w}: unapproved event accepted')
        check(events(page)==[{'event':'wf_whatsapp_click','wf_page_path':'/blog.html','wf_page_type':'journal'}],f'{w}: event payload mismatch')
        check(page.evaluate("window.dataLayer.some(x=>x[0]==='consent' && x[1]==='default' && x[2].analytics_storage==='denied' && x[2].region.includes('DE'))"),f'{w}: regional default missing')
        ready(page,base,'cookie-policy.html')
        page.locator('#wf-measurement button').wait_for(state='visible')
        check(page.locator('#wf-measurement button').inner_text()=='Turn off analytics',f'{w}: initial preference label')
        page.locator('#wf-measurement button').click()
        ready(page,base,'blog.html')
        check(not page.evaluate("window.WFTrack('whatsapp_click')"),f'{w}: event after opt-out')
        check(gtm_count(req)==1,f'{w}: GTM reloaded after opt-out')
        ready(page,base,'cookie-policy.html')
        page.get_by_role('button',name='Restore default measurement',exact=True).click()
        ready(page,base,'blog.html')
        page.wait_for_function('window.wfMockGTM===true')
        check(gtm_count(req)==2,f'{w}: default restoration failed')
        checks.append(f'{w}: regional defaults, event allowlist, opt-out and restoration')
        ctx.close()
    # Explicitly verify the privacy signal independently of the default browser case.
    ctx,page,base,req=setup(browser,375,gpc=True)
    ready(page,base,'blog.html')
    check(gtm_count(req)==0 and not page.evaluate("window.WFTrack('whatsapp_click')"),'GPC did not block measurement')
    ready(page,base,'cookie-policy.html')
    page.locator('#wf-measurement').wait_for(state='visible')
    check(not page.locator('#wf-measurement button').is_visible(),'GPC preference override available')
    checks.append('GPC blocks analytics and prevents preference override')
    ctx.close()
    ctx,page,base,req=setup(browser,375,False)
    ready(page,base,'blog.html')
    check(gtm_count(req)==0 and not page.evaluate("window.WFTrack('whatsapp_click')"),'localhost analytics not disabled')
    check(ad_count(req)==0,'localhost ad request')
    checks.append('localhost stays analytics- and ad-free')
    ctx.close()
    ctx,page,base,req=setup(browser)
    ready(page,base,'contact-us.html')
    check(not any(urlsplit(x).hostname=='maps.google.com' for x in req),'map requested before explicit action')
    page.wait_for_function('window.wfMockGTM===true')
    page.get_by_role('button',name='Send via WhatsApp',exact=True).click()
    check(not page.evaluate('!!window.wfTestOpened'),'empty consultation opened WhatsApp')
    page.get_by_placeholder('Your name').fill('Test User')
    page.get_by_placeholder('03XX-XXXXXXX').fill('abc123')
    page.get_by_role('button',name='Send via WhatsApp',exact=True).click()
    check(not page.evaluate('!!window.wfTestOpened'),'invalid phone accepted')
    page.get_by_placeholder('03XX-XXXXXXX').fill('03001234567')
    page.get_by_role('button',name='Send via WhatsApp',exact=True).click()
    page.wait_for_function("!!window.wfTestOpened")
    check(page.evaluate("window.wfTestOpened.startsWith('https://wa.me/923002444460?')"),'consultation URL invalid')
    check(page.locator('#wf-enquiry-wa-link').is_visible(),'popup fallback not visible')
    check(page.locator('#wf-enquiry-wa-link').get_attribute('href')==page.evaluate('window.wfTestOpened'),'popup fallback URL mismatch')
    check(any(x['event']=='wf_consultation_whatsapp_open' for x in events(page)),'consultation event missing')
    check('Test User' not in json.dumps(events(page)) and '03001234567' not in json.dumps(events(page)),'PII in analytics payload')
    page.get_by_role('button',name='Load showroom map').click()
    page.locator('iframe.wf-map-frame').wait_for()
    check(any(x['event']=='wf_maps_open' for x in events(page)),'map event missing')
    check(ad_count(req)==0,'contact page ads loaded')
    checks.append('contact validation, private conversion event, explicit map load')
    ctx.close()
    ctx,page,base,req=setup(browser)
    ready(page,base,'flooring-calculator.html');page.wait_for_function('window.wfMockGTM===true')
    page.locator('#c-length').fill('12');page.locator('#c-width').fill('10')
    page.locator('#c-calc-btn').click()
    page.locator('#wf-report-total').wait_for(state='visible')
    check(any(x['event']=='wf_calculator_estimate_generated' for x in events(page)),'calculator successful estimate event missing')
    check(all(set(x)=={'event','wf_page_path','wf_page_type'} for x in events(page)),'calculator event contains extra information')
    check(page.locator('.wf-ad-slot:not([hidden])').count()==0,'inactive calculator ad visible')
    checks.append('calculator estimate, consented analytics event and hidden ad inventory')
    ctx.close();browser.close()
report={'checks':checks,'issues':issues,'production_simulation':True,'external_tags_stubbed':True}
(ROOT/'batch05-browser-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if issues:raise SystemExit(1)
