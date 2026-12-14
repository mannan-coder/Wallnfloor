"""Keep brand-page sitemaps aligned and prevent dormant ad inventory from rendering."""
from pathlib import Path
from urllib.parse import quote
import re,xml.etree.ElementTree as ET
from batch03_seo import ROOT,Page,content_images,canonical,NS,IMG,xml_write
for p in ROOT.glob('*.html'):
    s=p.read_text(encoding='utf-8');n=s.replace('./support.js?v=3','./support.js?v=4').replace('assets/css/privacy-controls.css?v=1','assets/css/privacy-controls.css?v=2')
    # Explicit true boolean survives both native HTML and the design runtime.
    n=n.replace('<aside class="wf-ad-slot" hidden ','<aside class="wf-ad-slot" hidden="hidden" ')
    if n!=s:p.write_text(n,encoding='utf-8')
targets={'about-us.html','contact-us.html'}
path=ROOT/'image-sitemap.xml';tree=ET.parse(path);root=tree.getroot()
for p in targets:
    u=canonical(p)
    for node in list(root):
        if node.findtext('{'+NS+'}loc')==u:root.remove(node)
    node=ET.SubElement(root,'{'+NS+'}url');ET.SubElement(node,'{'+NS+'}loc').text=u
    for q in content_images(Page((ROOT/p).read_text(encoding='utf-8')),p):
        x=ET.SubElement(node,'{'+IMG+'}image');ET.SubElement(x,'{'+IMG+'}loc').text='https://www.wallnfloor.com/'+quote(q,safe='/')
xml_write(path,root)
path=ROOT/'sitemap.xml';tree=ET.parse(path);root=tree.getroot()
for node in root:
    if node.findtext('{'+NS+'}loc') in {canonical(p) for p in targets}:
        last=node.find('{'+NS+'}lastmod')
        if last is None:last=ET.SubElement(node,'{'+NS+'}lastmod')
        last.text='2026-12-14'
xml_write(path,root)
print('Brand sitemap updated; dormant ads explicitly hidden; shared runtime cache version refreshed.')
