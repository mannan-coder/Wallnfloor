import os
import re

category_files = [
    'wallpapers.html',
    'wall-panels.html',
    'wall-blinds.html',
    'ceiling.html',
    'moulding.html',
    'flooring.html',
    'motorized-curtains.html',
    'turnkey-interior-works.html'
]

drawer_cats_html = '''          <a href="wallpapers.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wallpapers</a>
          <a href="wall-panels.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Panels</a>
          <a href="wall-blinds.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Blinds</a>
          <a href="ceiling.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Ceiling</a>
          <a href="moulding.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Moulding</a>
          <a href="flooring.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Flooring</a>
          <a href="motorized-curtains.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Motorized Curtains</a>
          <a href="turnkey-interior-works.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Turnkey Interior</a>'''

# Update index.html drawer and category mapping
with open('f:/Wallnfloor/project/index.html', 'r', encoding='utf-8') as f:
    idx_content = f.read()

# Replace drawer categories in index.html
idx_content = re.sub(
    r'<div style="display:grid; grid-template-columns:repeat\(2, 1fr\); gap:0\.6rem; padding:0\.4rem 1\.2rem 1\.2rem; background:rgba\(0,0,0,0\.3\);">.*?</div>',
    f'<div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.6rem; padding:0.4rem 1.2rem 1.2rem; background:rgba(0,0,0,0.3);">\n{drawer_cats_html}\n        </div>',
    idx_content,
    flags=re.DOTALL
)

# Update index.html categories mapping
old_blog_mapping = r'blogUrl: cat\.id === \'wallpapers\' \? \'wallpapers\.html\' : null,\s*hasBlogUrl: cat\.id === \'wallpapers\','
new_blog_mapping = '''const catPageMap = {
        'wallpapers': 'wallpapers.html',
        'wall-panels': 'wall-panels.html',
        'wall-blinds': 'wall-blinds.html',
        'ceiling': 'ceiling.html',
        'moulding': 'moulding.html',
        'flooring': 'flooring.html',
        'curtains': 'motorized-curtains.html',
        'turnkey': 'turnkey-interior-works.html'
      };
      blogUrl: catPageMap[cat.id] || null,
      hasBlogUrl: !!catPageMap[cat.id],'''

idx_content = re.sub(old_blog_mapping, new_blog_mapping, idx_content)

with open('f:/Wallnfloor/project/index.html', 'w', encoding='utf-8') as f:
    f.write(idx_content)

print("Updated index.html drawer links and category title routing!")

# Update drawer categories in all 8 category pages
for cfile in category_files:
    filepath = os.path.join('f:/Wallnfloor/project', cfile)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            c_content = f.read()
        c_content = re.sub(
            r'<div style="display:grid; grid-template-columns:repeat\(2, 1fr\); gap:0\.6rem; padding:0\.4rem 1\.2rem 1\.2rem; background:rgba\(0,0,0,0\.3\);">.*?</div>',
            f'<div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.6rem; padding:0.4rem 1.2rem 1.2rem; background:rgba(0,0,0,0.3);">\n{drawer_cats_html}\n        </div>',
            c_content,
            flags=re.DOTALL
        )
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(c_content)
        print(f"Updated drawer menu in {cfile}")

print("All category pages and index.html cross-linking updated successfully!")
