import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the Why Choose section header with editorial centered layout
old_why_header = re.search(r'<!-- Section Title \(Centered\) -->.*?</div>', content, re.DOTALL)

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

if old_why_header:
    content = content.replace(old_why_header.group(0), new_why_header)
else:
    # Pattern fallback
    pattern = r'<div style="text-align:center; max-width:850px; margin-inline:auto; margin-bottom:2.8rem;">.*?</div>'
    content = re.sub(pattern, new_why_header, content, flags=re.DOTALL)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated Why Choose section with luxury editorial typography and centered badge!")
