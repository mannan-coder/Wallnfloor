"""From the repository root run python scripts/build-public-guides.py with lxml installed after editing HTML."""
from pathlib import Path as P
from lxml import html
from urllib.parse import urljoin
import json
base='https://www.wallnfloor.com/'
md=P('read');md.mkdir(exist_ok=True)
def clean(t):return ' '.join(t.split())
def text(n):return clean(' '.join(n.itertext()))
def save(n,data):P(n).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
catalog=[]
for p in sorted(P().glob('*.html')):
 if p.name=='404.html':continue
 s=p.read_text(encoding='utf-8')
 d=html.fromstring(s)
 assert len(d.xpath('//h1'))==1,p
 name=p.stem
 title=text((d.xpath('//noscript//*[@role="heading"]') or d.xpath('//h1'))[0])
 desc=clean(d.xpath('//meta[@name="description"]/@content')[0])
 url=d.xpath('//link[@rel="canonical"]/@href')[0]
 alt=base+'read/'+name+'.markdown'
 assert d.xpath('//link[@type="text/markdown"]/@href')==[alt],p
 catalog.append(dict(title=title,url=url,description=desc,markdown=alt))
 for node in d.xpath('//noscript|//script|//style|//nav|//footer|//header[not(.//h2)]|//template|//button|//svg|//section[@id="c-box"]|//dialog|//*[@aria-hidden="true"]|//*[@hidden]|//*[contains(concat(" ",normalize-space(@class)," ")," wf-ad-slot ")]'):
  node.drop_tree()
 out=['# '+title,'[View the full page]('+url+')',desc];seen={title,desc}
 for el in d.xpath('//h2|//h3|//h4|//p|//li|//summary|//tr|//figcaption|//blockquote|//div[contains(concat(" ",normalize-space(@class)," ")," wf-faq-answer ")]|//a[@class="wf-collection-link"]'):
  t=text(el)
  if not t or (t in seen and el.tag not in ('h2','h3','h4','summary')) or '{{' in t or '}}' in t or len(t)>2600:continue
  if el.tag=='tr':t=' · '.join(text(z) for z in el.xpath('./td|./th'))
  if el.tag=='a':
   out.append('- ['+t+']('+urljoin(url,el.get('href'))+')');seen.update(text(z) for z in el.iter());continue
  if el.xpath('ancestor::li|ancestor::tr|ancestor::blockquote|ancestor::div[contains(concat(" ",normalize-space(@class)," ")," wf-faq-answer ")]'):continue
  if el.tag=='p' and t in ['Get Quote','View all','Read more']:continue
  seen.add(t)
  out.append({'h2':'## ','h3':'### ','h4':'#### ','summary':'### ','li':'- ','tr':'- ','blockquote':'> '}.get(el.tag,'')+t)
 if name=='index':
  out+=['## Explore collections']+['- ['+text(a)+']('+urljoin(url,a.get('href'))+')' for a in d.xpath('//h2/a[@href]')]
 if name.endswith('calculator'):out+=['[Enter measurements for an interactive estimate]('+url+'). Prices are indicative. Confirm material, fitting and delivery costs before ordering.']
 out+=['[All guides and tools]('+base+'llms.txt)']
 (md/(name+'.markdown')).write_text('\n\n'.join(out)+'\n',encoding='utf-8')
save('assets/wf-pages.json',catalog)
groups={'Start here':[],'Calculators':[],'Articles':[],'Products and services':[]}
for a in catalog:
 f=a['url'].split('/')[-1]
 group='Start here' if f in ['','blog.html','guide-standards.html','about-us.html','contact-us.html','gallery.html','privacy-policy.html','cookie-policy.html','terms-conditions.html','disclaimer.html','faq.html'] else 'Articles' if f.startswith('blog-') else 'Calculators' if f.endswith('calculator.html') else 'Products and services'
 groups[group].append(f"- [{a['title']}]({a['markdown']})")
P('llms.txt').write_text('# Wall & Floor Home Interior\n\n> Interior finishes and installation in Rawalpindi and Islamabad, Pakistan. Prices are indicative PKR estimates. Catalogue illustrations do not document completed work.\n\n'+'\n\n'.join('## '+g+'\n\n'+'\n'.join(v) for g,v in groups.items())+'\n')
