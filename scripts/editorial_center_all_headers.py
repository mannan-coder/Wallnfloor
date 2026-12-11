import re

# First execute refine_intro_typography.py logic
with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Why Choose section
new_why_header = '''<!-- Section Title (Editorial Centered) -->
      <div style="text-align:center; max-width:760px; margin-inline:auto; margin-bottom:3.2rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> INTERIOR ELEGANCE
        </div>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.9rem, 1.6rem + 1.2vw, 2.6rem); color:var(--text-strong); margin:0 0 1rem; line-height:1.2; letter-spacing:0.02em;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
        <p style="color:var(--text-dim); font-size:1.08rem; line-height:1.8; font-weight:300; max-width:68ch; margin:0 auto; text-align:center;">
          Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in <strong style="color:var(--text-strong); font-weight:500;">DHA Islamabad</strong>, a formal drawing room in <strong style="color:var(--text-strong); font-weight:500;">Bahria Town</strong>, or an executive office fitout in <strong style="color:var(--text-strong); font-weight:500;">Rawalpindi</strong>, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding <span style="color:var(--accent-gold); font-weight:500;">10 years</span>.
        </p>
      </div>'''

pattern_why = r'<!-- Section Title.*?</div>\s*<p.*?</p>'
content = re.sub(pattern_why, new_why_header, content, flags=re.DOTALL)

# 2. Update Complete Catalog section header
new_catalog_header = '''<!-- 14 SUBTYPES GRID SECTION (Editorial Centered) -->
      <div style="text-align:center; max-width:760px; margin-inline:auto; margin-top:4.5rem; margin-bottom:3rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> COMPLETE CATALOG
        </div>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.8rem, 1.5rem + 1.2vw, 2.4rem); color:var(--text-strong); margin:0 0 1rem; text-transform:uppercase; letter-spacing:0.02em;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
        <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; max-width:68ch; margin:0 auto; text-align:center;">
          Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
        </p>
      </div>'''

pattern_catalog = r'<!-- 14 SUBTYPES GRID SECTION.*?</div>\s*<p.*?</p>'
content = re.sub(pattern_catalog, new_catalog_header, content, flags=re.DOTALL)

# 3. Update Price Specs Header
new_specs_header = '''<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE (Editorial Centered) -->
      <div style="text-align:center; max-width:760px; margin-inline:auto; margin-top:4.5rem; margin-bottom:2.5rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> 2026 PRICE &amp; SPECS
        </div>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.6rem, 1.3rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 1rem; text-transform:uppercase;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
      </div>'''

pattern_specs = r'<!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE.*?</div>'
content = re.sub(pattern_specs, new_specs_header, content, flags=re.DOTALL)

# 4. Update Ideal Applications Header
new_apps_header = '''<div style="text-align:center; max-width:760px; margin-inline:auto; margin-top:4rem; margin-bottom:2rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> APPLICATION GUIDE
        </div>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0 0 1rem; text-transform:uppercase;">
          Ideal Applications Across Your Home &amp; Office
        </h3>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
      </div>'''

pattern_apps = r'<h3[^>]*>Ideal Applications Across Your Home &amp; Office</h3>'
content = re.sub(pattern_apps, new_apps_header, content)

# 5. Update Professional Installation Header
new_install_header = '''<div style="text-align:center; max-width:760px; margin-inline:auto; margin-top:4rem; margin-bottom:2rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> EXPERT WORKFLOW
        </div>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0 0 1rem; text-transform:uppercase;">
          Professional Installation Workflow
        </h3>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
      </div>'''

pattern_install = r'<h3[^>]*>Professional Installation Workflow</h3>'
content = re.sub(pattern_install, new_install_header, content)

# 6. Update FAQ Header
new_faq_header = '''<div style="text-align:center; max-width:760px; margin-inline:auto; margin-top:4rem; margin-bottom:2rem;">
        <div style="display:inline-flex; align-items:center; gap:0.5rem; padding:0.35rem 1rem; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin-bottom:1.2rem;">
          <span style="width:6px; height:6px; border-radius:50%; background:var(--accent-gold);"></span> FAQ &amp; HELP
        </div>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0 0 1rem; text-transform:uppercase;">
          Frequently Asked Questions
        </h3>
        <div style="width:60px; height:2px; background:linear-gradient(90deg, transparent, var(--accent-gold), transparent); margin:0 auto 1.5rem;"></div>
      </div>'''

pattern_faq = r'<h3[^>]*>Frequently Asked Questions</h3>'
content = re.sub(pattern_faq, new_faq_header, content)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated wallpapers.html with luxury gold pill badges and gold gradient dividers for all section headers!")
