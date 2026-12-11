import glob
import re

inline_style = 'style="position:fixed; inset:0; z-index:38; display:flex; align-items:center; justify-content:center; pointer-events:none; background:var(--bg); opacity:0; visibility:hidden; transition:opacity 0.3s ease;"'

files = glob.glob('*.html')
updated = 0

for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Match <div class="wf-page-loader" id="pageLoader"...> without inline position:fixed
    pattern = r'<div\s+class="wf-page-loader"\s+id="pageLoader"(?:\s+style="[^"]*")?>'
    
    if re.search(pattern, content):
        new_tag = f'<div class="wf-page-loader" id="pageLoader" {inline_style}>'
        new_content = re.sub(pattern, new_tag, content)
        if new_content != content:
            with open(file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1

print(f"Successfully injected inline fixed styles into #pageLoader across {updated} HTML files!")
