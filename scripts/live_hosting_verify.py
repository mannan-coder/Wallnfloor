"""Read-only deployed site audit; no forms submitted, no hosting mutations."""
import concurrent.futures as cf, hashlib, json, ssl, socket, urllib.request as ur, urllib.error as ue, xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
BASE='https://www.wallnfloor.com/'
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
ROOT=Path(__file__).resolve().parents[1]
def fetch(url,headers=None):
    try:
        with ur.urlopen(ur.Request(url,headers={'User-Agent':'WallnFloor-owner-deployment-audit/1.0',**(headers or {})}),timeout=15) as r:
            return {'status':r.status,'final':r.url,'headers':dict((k.lower(),v) for k,v in r.headers.items()),'body':r.read()}
    except ue.HTTPError as e:return {'status':e.code,'final':e.url,'headers':dict(e.headers),'body':b''}
    except Exception as e:return {'error':str(e),'body':b''}
def public(r):
    return {k:v for k,v in r.items() if k!='body'}
def compare(url,path):
    r=fetch(url)
    expected=ROOT/path
    return {'path':path,'status':r.get('status'),'final':r.get('final'),'error':r.get('error'),'bytes':len(r['body']),'exact_source_match':expected.is_file() and hashlib.sha256(r['body']).digest()==hashlib.sha256(expected.read_bytes()).digest()}
urls=[e.text for e in ET.parse(ROOT/'sitemap.xml').findall('.//'+NS+'loc')]
report={}
try:
    report['dns']=sorted({x[4][0] for x in socket.getaddrinfo('www.wallnfloor.com',443)})
    with socket.create_connection(('www.wallnfloor.com',443),timeout=10) as s:
        with ssl.create_default_context().wrap_socket(s,server_hostname='www.wallnfloor.com') as t:
            cert=t.getpeercert();report['tls']={'protocol':t.version(),'expires':cert.get('notAfter'),'issuer':cert.get('issuer')}
except Exception as e:report['tls_error']=str(e)
home=fetch(BASE)
report['home']=public(home)
report['redirects']=[dict(request=url,**{k:v for k,v in public(fetch(url)).items() if k!='headers'}) for url in ['http://wallnfloor.com/','http://www.wallnfloor.com/','https://wallnfloor.com/',BASE+'index.html']]
report['seo_files']=[compare(BASE+p,p) for p in ['robots.txt','sitemap.xml','image-sitemap.xml','ads.txt','llms.txt']]
for p in ['robots.txt','ads.txt']:
    r=fetch(BASE+p);report[p+'_content']=r['body'].decode('utf-8',errors='replace')[:3000]
def check_page(u):return compare(u,unquote(urlsplit(u).path.lstrip('/')) or 'index.html')
with cf.ThreadPoolExecutor(max_workers=4) as pool:pages=list(pool.map(check_page,urls))
report['pages']={'total':len(pages),'http_200':sum(x['status']==200 for x in pages),'exact_matches':sum(x['exact_source_match'] for x in pages),'exceptions':[x for x in pages if x['status']!=200 or not x['exact_source_match']]}
assets=['support.js','gtm-config.js','assets/css/privacy-controls.css','assets/js/site-utility-controls.js','assets/Hero-2.mp4','assets/mark-dark.webp','assets/the_mountain-design-171609.mp3']
report['assets']=[compare(BASE+p,p) for p in assets]
report['range_request']=public(fetch(BASE+'assets/Hero-2.mp4',{'Range':'bytes=0-1023'}))
report['missing_and_private']=[dict(request=p,**{k:v for k,v in public(fetch(BASE+p)).items() if k!='headers'}) for p in ['missing-owner-audit-page-20261217.html','preview-modern-jost.html','scripts/final_release_package.py','.git/config']]
# Ask for compression on a text response; do not decode compressed bytes for this check.
report['compression']=public(fetch(BASE+'support.js',{'Accept-Encoding':'gzip, br'}))
Path('live-http-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
