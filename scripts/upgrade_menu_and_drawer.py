import glob
import re

new_drawer_html = '''  <!-- mobile / full drawer -->
  <div style="position:fixed; inset:0; z-index:100; background:rgba(16,13,11,0.98); backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px); display:flex; flex-direction:column; align-items:stretch; overflow-y:auto; opacity:{{ menuOpen ? 1 : 0 }}; pointer-events:{{ menuOpen ? 'auto' : 'none' }}; transform:{{ menuOpen ? 'translateX(0)' : 'translateX(100%)' }}; transition:opacity 0.28s cubic-bezier(0.22,1,0.36,1), transform 0.28s cubic-bezier(0.22,1,0.36,1);">
    <!-- Top bar: label + close -->
    <div style="display:flex; align-items:center; justify-content:space-between; padding:1.2rem 1.4rem; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0;">
      <span style="font-family:var(--font-display); font-size:0.9rem; font-weight:700; letter-spacing:0.18em; text-transform:uppercase; color:var(--accent-gold);">WALL &amp; FLOOR</span>
      <button onClick="{{ closeMenu }}" aria-label="Close menu" style="width:2.4rem; height:2.4rem; display:inline-flex; align-items:center; justify-content:center; border:1px solid rgba(212,163,74,0.4); background:rgba(255,255,255,0.06); color:#FFFFFF; cursor:pointer; border-radius:4px;">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
    <!-- Nav links in a row -->
    <div style="display:flex; align-items:stretch; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0; background:rgba(255,255,255,0.02);">
      <a href="index.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none; transition:background 0.2s, color 0.2s;">Home</a>
      <a href="about-us.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none; transition:background 0.2s, color 0.2s;">About</a>
      <a href="contact-us.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none; transition:background 0.2s, color 0.2s;">Contact</a>
      <a href="blog.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; text-align:center; text-decoration:none; transition:background 0.2s, color 0.2s;">Blog</a>
    </div>
    <!-- Categories accordion -->
    <div style="flex-shrink:0; border-bottom:1px solid rgba(212,163,74,0.25);">
      <button onClick="{{ toggleDrawerCats }}" style="width:100%; display:flex; align-items:center; justify-content:space-between; padding:1.1rem 1.4rem; background:transparent; border:none; cursor:pointer; color:#FFFFFF;">
        <span style="font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:var(--accent-gold);">Categories</span>
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" style="{{ drawerCatsChevronStyle }}"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <sc-if value="{{ drawerCatsOpen }}" hint-placeholder-val="{{ false }}">
        <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.6rem; padding:0.4rem 1.2rem 1.2rem; background:rgba(0,0,0,0.3);">
          <a href="index.html#wallpapers" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wallpapers</a>
          <a href="index.html#wall-panels" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Panels</a>
          <a href="index.html#wall-blinds" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Blinds</a>
          <a href="index.html#ceiling" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Ceiling</a>
          <a href="index.html#moulding" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Moulding</a>
          <a href="index.html#flooring" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Flooring</a>
          <a href="index.html#curtains" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Motorized Curtains</a>
          <a href="index.html#turnkey" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Turnkey Interior</a>
        </div>
      </sc-if>
    </div>
    <!-- Get Quote -->
    <div style="padding:1.4rem; flex-shrink:0;">
      <a href="{{ waLinkGeneral }}" target="_blank" rel="noopener" onClick="{{ closeMenu }}" class="wf-btn wf-btn--primary" style="width:100%; text-align:center; display:block; box-sizing:border-box; padding:0.9rem; font-size:0.85rem; font-weight:700; letter-spacing:0.08em;">Get Quote on WhatsApp</a>
    </div>
  </div>'''

def main():
    html_files = glob.glob("*.html")
    count = 0
    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content

        # 1. Update music button z-index from 9999 to 38 so it stays under drawer
        content = content.replace('z-index:9999;', 'z-index:38;')
        content = content.replace('z-index: 9999;', 'z-index: 38;')

        # 2. Update desktop header nav links to be bright white and bold
        content = re.sub(
            r'<nav style="[^"]*class="header-nav-desktop">.*?</nav>',
            '''<nav style="display:flex; align-items:center; gap:1.6rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Home</a>
        <a href="about-us.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">About</a>
        <a href="contact-us.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Contact</a>
        <a href="blog.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Blog</a>
      </nav>''',
            content,
            flags=re.DOTALL | re.IGNORECASE
        )

        # 3. Replace mobile drawer HTML block
        pattern = r'<!-- mobile.*?drawer -->.*?(?=<!-- [A-Z0-9]+|<section)'
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, new_drawer_html + '\n', content, flags=re.DOTALL)

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Upgraded menu and drawer typography & colors in {count} HTML files.")

if __name__ == '__main__':
    main()
