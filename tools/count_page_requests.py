"""Run locally with Python 3: python tools/count_page_requests.py access.log > daily.csv
Use non-overlapping Apache combined access logs from this domain only.
Counts successful page requests by server date, not unique people.
Excludes obvious crawlers. Cached views and disguised bots can affect totals.
Never publishes logs or exports IPs, query strings, referrers or user agents.
"""
from collections import Counter
import csv, re, sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

def main(files):
    root = Path(__file__).resolve().parents[1]
    pages = {urlsplit(x.text).path for x in ElementTree.parse(root/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    counts = Counter()
    parsed = 0
    for name in files:
        with open(name, encoding='utf-8', errors='replace') as lines:
            for line in lines:
                match = re.search(r'\[(\d{2}/[A-Za-z]{3}/\d{4}):[^]]+\] "\S+ (\S+) HTTP/[^"]+" (\d{3}) \S+ "[^"]*" "([^"]*)"',line)
                if not match:
                    continue
                parsed += 1
                day, target, status, agent = match.groups()
                if '"GET ' not in match[0] or status not in ('200','304') or re.search('bot|crawler|spider|headless|curl/|wget/|preview|python-requests',agent,re.I):
                    continue
                page = target.split('?',1)[0]
                if page == '/index.html':
                    page = '/'
                if page in pages:
                    counts[datetime.strptime(day,'%d/%b/%Y').date(),page] += 1
    if not parsed:
        raise SystemExit('No Apache combined log lines found. Check export format.')
    writer = csv.writer(sys.stdout)
    writer.writerow(['server_date','page','requests'])
    for (day,page),count in sorted(counts.items()):
        writer.writerow([day,page,count])

if __name__ == '__main__':
    main(sys.argv[1:])
