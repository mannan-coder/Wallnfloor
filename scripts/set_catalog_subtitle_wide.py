import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace Complete Catalog section header with exact layout from screenshot 2
old_catalog = re.search(r'<!-- 14 SUBTYPES GRID SECTION.*?<!-- 14 Types Grid Cards', content, re.DOTALL)

new_catalog = '''<!-- 14 SUBTYPES GRID SECTION (Exact User Layout) -->
      <div style="text-align:center; width:100%; max-width:980px; margin-inline:auto; margin-top:4rem; margin-bottom:2.5rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">COMPLETE CATALOG</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase; text-align:center;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
        <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.7; font-weight:300; width:100% !important; max-width:980px !important; margin:0 auto; text-align:center;">
          Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
        </p>
      </div>

      <!-- 14 Types Grid Cards'''

if old_catalog:
    content = content.replace(old_catalog.group(0), new_catalog)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated catalog subtitle to exact wide layout from screenshot 2!")
