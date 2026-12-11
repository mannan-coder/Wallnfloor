import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Features Card CSS to be centered
features_css_old = '''.wf-feature-card {
    background: rgba(26, 22, 19, 0.7);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 10px;
    padding: 1.5rem;
    transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
}'''

features_css_new = '''.wf-feature-card {
    background: rgba(26, 22, 19, 0.7);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 12px;
    padding: 1.6rem 1.4rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
}'''

if features_css_old in content:
    content = content.replace(features_css_old, features_css_new)

# 2. Update Why Choose section to be center-aligned
old_why_section = '''      <!-- Section Title -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin-bottom:2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">INTERIOR ELEGANCE</span>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1vw, 2.4rem); color:var(--text-strong); margin:0;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
      </div>

      <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; margin-bottom:2.2rem;">
        Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in DHA Islamabad, a formal drawing room in Bahria Town, or an executive office fitout in Rawalpindi, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding 10 years.
      </p>'''

new_why_section = '''      <!-- Section Title (Centered) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-bottom:2.8rem;">
        <span style="font-family:var(--font-serif); font-size:0.78rem; letter-spacing:0.22em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem;">INTERIOR ELEGANCE</span>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1vw, 2.4rem); color:var(--text-strong); margin:0 0 1.2rem; line-height:1.2;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
        <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; margin:0;">
          Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in DHA Islamabad, a formal drawing room in Bahria Town, or an executive office fitout in Rawalpindi, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding 10 years.
        </p>
      </div>'''

if old_why_section in content:
    content = content.replace(old_why_section, new_why_section)

# 3. Update Complete Catalog section header to be centered
old_catalog_header = '''      <!-- 14 SUBTYPES GRID SECTION -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin:3.5rem 0 1.2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">COMPLETE CATALOG</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0; text-transform:uppercase;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
      </div>

      <p style="color:var(--text-dim); font-size:1.02rem; line-height:1.7; margin-bottom:2rem;">
        Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
      </p>'''

new_catalog_header = '''      <!-- 14 SUBTYPES GRID SECTION (Centered) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-top:4rem; margin-bottom:2.5rem;">
        <span style="font-family:var(--font-serif); font-size:0.78rem; letter-spacing:0.22em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem;">COMPLETE CATALOG</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
        <p style="color:var(--text-dim); font-size:1.02rem; line-height:1.7; margin:0;">
          Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
        </p>
      </div>'''

if old_catalog_header in content:
    content = content.replace(old_catalog_header, new_catalog_header)

# 4. Update Price Specs Header to be centered
old_specs_header = '''      <!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin:3rem 0 1.2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">2026 PRICE &amp; SPECS</span>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0; text-transform:uppercase;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
      </div>'''

new_specs_header = '''      <!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE (Centered) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-top:4rem; margin-bottom:2rem;">
        <span style="font-family:var(--font-serif); font-size:0.78rem; letter-spacing:0.22em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem;">2026 PRICE &amp; SPECS</span>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0; text-transform:uppercase;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
      </div>'''

if old_specs_header in content:
    content = content.replace(old_specs_header, new_specs_header)

# 5. Center Ideal Applications, Professional Installation, FAQ titles
content = content.replace(
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:2.5rem 0 1rem;">\n        Ideal Applications Across Your Home &amp; Office\n      </h3>',
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3.5rem 0 1.2rem; text-align:center; text-transform:uppercase;">Ideal Applications Across Your Home &amp; Office</h3>'
)

content = content.replace(
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:2.5rem 0 1rem;">\n        Professional Installation Workflow\n      </h3>',
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3.5rem 0 1.2rem; text-align:center; text-transform:uppercase;">Professional Installation Workflow</h3>'
)

content = content.replace(
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3rem 0 1.2rem;">\n        Frequently Asked Questions\n      </h3>',
    '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3.5rem 0 1.2rem; text-align:center; text-transform:uppercase;">Frequently Asked Questions</h3>'
)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated wallpapers.html section headers, intro text, and feature cards to be centered!")
