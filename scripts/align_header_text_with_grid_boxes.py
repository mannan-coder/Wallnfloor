import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Why Choose section container to match grid width perfectly
old_why_block = re.search(r'<!-- Section Title \(Editorial Centered\) -->.*?</div>\s*</div>', content, re.DOTALL)

new_why_block = '''<!-- Section Title (Aligned with Grid Boxes) -->
      <div style="text-align:center; width:100%; max-width:1080px; margin-inline:auto; margin-bottom:3rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> INTERIOR ELEGANCE
        </div>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1.2vw, 2.5rem); color:var(--text-strong); margin:0 0 0.8rem; line-height:1.2; letter-spacing:0.02em;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.4rem;"></div>
        <p style="color:var(--text-dim); font-size:clamp(0.95rem, 0.9rem + 0.3vw, 1.08rem); line-height:1.75; font-weight:300; width:100%; max-width:1040px; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;">
          Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in <strong style="color:var(--text-strong); font-weight:500;">DHA Islamabad</strong>, a formal drawing room in <strong style="color:var(--text-strong); font-weight:500;">Bahria Town</strong>, or an executive office fitout in <strong style="color:var(--text-strong); font-weight:500;">Rawalpindi</strong>, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding <span style="color:var(--accent-gold); font-weight:500;">10 years</span>.
        </p>
      </div>'''

if old_why_block:
    content = content.replace(old_why_block.group(0), new_why_block)

# 2. Update Complete Catalog section header to match grid width perfectly
old_catalog_block = re.search(r'<!-- 14 SUBTYPES GRID SECTION \(Editorial Centered\) -->.*?</div>\s*</div>', content, re.DOTALL)

new_catalog_block = '''<!-- 14 SUBTYPES GRID SECTION (Aligned with Grid Boxes) -->
      <div style="text-align:center; width:100%; max-width:1080px; margin-inline:auto; margin-top:4.5rem; margin-bottom:2.5rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> COMPLETE CATALOG
        </div>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.8rem, 1.5rem + 1.2vw, 2.4rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase; letter-spacing:0.02em;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.4rem;"></div>
        <p style="color:var(--text-dim); font-size:clamp(0.95rem, 0.9rem + 0.3vw, 1.05rem); line-height:1.75; font-weight:300; width:100%; max-width:1040px; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;">
          Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
        </p>
      </div>'''

if old_catalog_block:
    content = content.replace(old_catalog_block.group(0), new_catalog_block)

# 3. Update Price Specs Header to match table width
old_specs_block = re.search(r'<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE \(Editorial Centered\) -->.*?</div>\s*</div>', content, re.DOTALL)

new_specs_block = '''<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE (Aligned with Table) -->
      <div style="text-align:center; width:100%; max-width:1080px; margin-inline:auto; margin-top:4.5rem; margin-bottom:2.2rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> 2026 PRICE &amp; SPECS
        </div>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.6rem, 1.3rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.4rem;"></div>
      </div>'''

if old_specs_block:
    content = content.replace(old_specs_block.group(0), new_specs_block)

# 4. Update Ideal Applications, Installation, FAQ Header widths to 1080px
content = content.replace('max-width:760px;', 'max-width:1080px;')

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated text container widths to 1080px to perfectly match the grid boxes below them on desktop and mobile!")
