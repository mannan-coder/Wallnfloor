import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    'https://www.wallnfloor.com/',
    'https://www.wallnfloor.com/gtm-config.js',
    'https://www.wallnfloor.com/llms.txt',
    'https://www.wallnfloor.com/assets/hero-poster.webp',
    'https://www.wallnfloor.com/assets/wf-wallpapers-poster.webp',
    'https://www.googletagmanager.com/gtm.js?id=GTM-MC8M8FPG'
]

print("\n============================================================")
print("  CHECKING LIVE WEBSITE & ASSETS (wallnfloor.com)")
print("============================================================\n")

for url in urls:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            data = resp.read()
            print(f"[STATUS {resp.status}] SUCCESS: {url} ({len(data)} bytes)")
            if 'gtm-config.js' in url:
                print("   [INFO] gtm-config.js is live!")
            elif url == 'https://www.wallnfloor.com/':
                content = data.decode('utf-8', errors='ignore')
                has_hero_poster = 'hero-poster.webp' in content
                has_defer = 'defer' in content
                print(f"   [INFO] Live index.html updated check:")
                print(f"          - hero-poster.webp included: {has_hero_poster}")
                print(f"          - defer attributes present: {has_defer}")
    except Exception as e:
        print(f"[ERROR] FAILED {url}: {e}")

print("\n============================================================\n")
