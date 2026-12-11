import glob

count = 0
for f in glob.glob('*.html'):
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    modified = False
    
    target_str = '<a href="contact-us.html" style="color:var(--text-dim); font-size:0.82rem;">Contact</a>'
    if target_str in content:
        if 'sitemap.xml' not in content:
            replacement = '<a href="contact-us.html" style="color:var(--text-dim); font-size:0.82rem;">Contact</a>\n            <a href="sitemap.xml" style="color:var(--text-dim); font-size:0.82rem;">Sitemap</a>'
            content = content.replace(target_str, replacement)
            modified = True
            
    if 'Terms &amp; Conditions.dc.html' in content:
        content = content.replace('Terms &amp; Conditions.dc.html', 'terms-conditions.html')
        modified = True
        
    if modified:
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)
        count += 1

print(f"Modified {count} files.")
