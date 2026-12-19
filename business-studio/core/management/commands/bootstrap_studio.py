"""Idempotent, read-only import of public page metadata. Does not publish."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from core.models import SiteImport, Page, AdSettings, AdNetwork, CalculatorRate, AgentProfile

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title=False
        self.parts=[]
        self.description=""
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="title": self.in_title=True
        if tag=="meta" and d.get("name","").lower()=="description":
            self.description=d.get("content","")
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.parts.append(data)

class Command(BaseCommand):
    help="Import existing sitemap page metadata and seed disabled advertising and agent records."
    def add_arguments(self,p):
        p.add_argument("--source", default=str(settings.BASE_DIR.parent))
    @transaction.atomic
    def handle(self,*args,**opts):
        root=Path(opts["source"]).resolve()
        sitemap=root/"sitemap.xml"
        if not sitemap.is_file(): raise CommandError("sitemap.xml not found")
        urls=ET.parse(sitemap).findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        categories={"wallpapers","wall-panels","wall-blinds","ceiling","moulding","flooring","motorized-curtains","turnkey-interior-works"}
        count=0
        for elem in urls:
            u=urlsplit(elem.text)
            if u.scheme!="https" or u.netloc!="www.wallnfloor.com" or u.query or u.fragment:
                raise CommandError(f"Unexpected URL: {elem.text}")
            name=unquote(u.path.lstrip("/")) or "index.html"
            p=(root/name).resolve()
            if p.parent!=root or p.suffix!=".html" or not p.is_file():
                raise CommandError(f"Invalid source page: {name}")
            m=Metadata();m.feed(p.read_text(encoding="utf-8"))
            slug=p.stem
            title=" ".join("".join(m.parts).split()) or slug
            kind="home" if slug=="index" else "blog" if slug=="blog" or slug.startswith("blog-") else "calculator" if slug.endswith("-calculator") else "category" if slug in categories else "standard"
            _,created=Page.objects.get_or_create(slug=slug,defaults={"title":title[:220],"kind":kind,"source_path":name,"seo_title":title[:220],"seo_description":m.description,"status":"draft"})
            count+=int(created)
        AdSettings.objects.get_or_create(name="default",defaults={"enabled":False,"strict_family_safe":True,"blocked_categories":["adult","gambling","alcohol","dating","tobacco","misleading_downloads","popups"]})
        for provider,pid,site in (("adsense","ca-pub-8770030989673919",""),("infolinks","3450765","0"),("adsterra","","")):
            AdNetwork.objects.get_or_create(provider=provider,defaults={"publisher_id":pid,"site_id":site,"enabled":False,"approval":"pending"})
        data=[
            ("wallpaper","roll",15,10,[(1800,3800),(2500,5500),(4500,12000)]),
            ("flooring","sq.ft",15,10,[(80,250),(180,420),(280,750)]),
            ("wall-panel","sq.ft",20,10,[(180,450),(250,600),(350,900)]),
            ("blinds","sq.ft",10,0,[(120,300),(180,480),(320,900)]),
            ("curtains","sq.ft",15,0,[(120,300),(200,550),(350,850)]),
            ("ceiling","sq.ft",25,0,[(90,200),(120,350),(220,650)]),
            ("moulding","ft",20,10,[(40,120),(60,180),(80,230)]),
        ]
        for category,unit,install,waste,tiers in data:
            for tier,(low,high) in zip(("economy","standard","premium"),tiers):
                if SiteImport.objects.filter(key=f'deleted:{category}:{tier}').exists():
                    continue
                CalculatorRate.objects.get_or_create(category=category,tier=tier,defaults={"unit":unit,"minimum":low,"maximum":high,"installation_pct":install,"wastage_pct":waste,"verified":False})
        for role in ("research","writing","design","seo","publishing","social","revenue","support"):
            AgentProfile.objects.get_or_create(name=role.title()+" Agent",defaults={"role":role,"enabled":False})
        self.stdout.write(self.style.SUCCESS(f"Imported {count} new page metadata records; total {Page.objects.count()}. Existing edits preserved. No live changes."))
