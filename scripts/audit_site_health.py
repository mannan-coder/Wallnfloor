import os
import re

project_dir = 'f:/Wallnfloor/project'
html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

# Collect all real files
existing_files = set(os.listdir(project_dir))
if os.path.exists(os.path.join(project_dir, 'assets')):
    assets_files = set('assets/' + f for f in os.listdir(os.path.join(project_dir, 'assets')))
else:
    assets_files = set()

all_known_files = existing_files.union(assets_files)

# Add _ds paths to known files
for root, dirs, files in os.walk(os.path.join(project_dir, '_ds')):
    rel_dir = os.path.relpath(root, project_dir).replace('\\', '/')
    for file in files:
        all_known_files.add(f"{rel_dir}/{file}")

real_broken_links = []
real_broken_images = []

for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Find href links
    hrefs = re.findall(r'href=["\']([^"\'#]+)(?:#[^"\']*)?["\']', content)
    for href in hrefs:
        href_clean = href.split('?')[0].strip()
        if not href_clean or href_clean.startswith(('http://', 'https://', 'mailto:', 'tel:', 'javascript:', 'data:', '{{', '{')):
            continue
        if href_clean not in all_known_files:
            real_broken_links.append((hfile, href))

    # Find img src (excluding script tags src)
    img_srcs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', content)
    for src in img_srcs:
        src_clean = src.split('?')[0].strip()
        if not src_clean or src_clean.startswith(('http://', 'https://', 'data:', '{{', '{')):
            continue
        if src_clean not in all_known_files:
            real_broken_images.append((hfile, src))

print(f"Audit completed on {len(html_files)} HTML files!")
print(f"REAL Broken Internal Links: {len(real_broken_links)}")
print(f"REAL Broken Images: {len(real_broken_images)}")

if real_broken_links:
    print("\nBroken Links Found:")
    for b in real_broken_links:
        print(f"  In {b[0]} -> {b[1]}")

if real_broken_images:
    print("\nBroken Images Found:")
    for b in real_broken_images:
        print(f"  In {b[0]} -> {b[1]}")
