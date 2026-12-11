import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Why Choose section to exact user layout (max-width 850px, centered text, clean gold eyebrow)
old_why_section = re.search(r'<!-- Section Title.*?<!-- Features Cards Grid -->', content, re.DOTALL)

new_why_section = '''<!-- Section Title (Exact User Layout) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-bottom:2.8rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">INTERIOR ELEGANCE</span>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1vw, 2.4rem); color:var(--text-strong); margin:0 0 1.2rem; text-align:center; line-height:1.2;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
        <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; max-width:850px; margin:0 auto; text-align:center;">
          Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in DHA Islamabad, a formal drawing room in Bahria Town, or an executive office fitout in Rawalpindi, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding 10 years.
        </p>
      </div>

      <!-- Features Cards Grid -->'''

if old_why_section:
    content = content.replace(old_why_section.group(0), new_why_section)

# 2. Update Complete Catalog section header to exact user layout
old_catalog_section = re.search(r'<!-- 14 SUBTYPES GRID SECTION.*?<!-- 14 Types Grid Cards', content, re.DOTALL)

new_catalog_section = '''<!-- 14 SUBTYPES GRID SECTION (Exact User Layout) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-top:4rem; margin-bottom:2.5rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">COMPLETE CATALOG</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase; text-align:center;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
        <p style="color:var(--text-dim); font-size:1.02rem; line-height:1.7; max-width:850px; margin:0 auto; text-align:center;">
          Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
        </p>
      </div>

      <!-- 14 Types Grid Cards'''

if old_catalog_section:
    content = content.replace(old_catalog_section.group(0), new_catalog_section)

# 3. Update Technical Specs section header
old_specs_section = re.search(r'<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE.*?<div class="wf-table-responsive">', content, re.DOTALL)

new_specs_section = '''<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE (Exact User Layout) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-top:4rem; margin-bottom:2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">2026 PRICE &amp; SPECS</span>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0; text-transform:uppercase; text-align:center;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
      </div>

      <div class="wf-table-responsive">'''

if old_specs_section:
    content = content.replace(old_specs_section.group(0), new_specs_section)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Restored exact user layout from screenshot 2 in wallpapers.html!")
