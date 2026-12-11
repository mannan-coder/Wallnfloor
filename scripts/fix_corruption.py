import glob
import os
import re

html_files = glob.glob('*.dc.html')

old_drawer_code = """<!-- Top bar -->
    <div style="display:flex; align-items:center; justify-content:space-between; width:100%; padding:1.2rem; border-bottom:1px solid var(--border);">
      <span style="font-family:var(--font-display); font-size:1.1rem; font-weight:600; letter-spacing:0.1em; color:var(--text-strong);">MENU</span>
      <button onClick="{{ closeMenu }}" aria-label="Close menu" style="display:inline-flex; align-items:center; justify-content:center; width:2.4rem; height:2.4rem; border-radius:var(--radius-xs); border:1px solid var(--border-strong); background:transparent; color:var(--text-strong); cursor:pointer;">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
    <!-- Nav links in a single row -->
    <div style="display:flex; justify-content:center; gap:2rem; width:100%; padding:1.2rem 1rem; border-bottom:1px solid var(--border);">
      <a href="Wall &amp; Floor Website.dc.html#top" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:0.9rem; color:var(--text-strong); text-decoration:none;">Home</a>
      <a href="About Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:0.9rem; color:var(--text-strong); text-decoration:none;">About</a>
      <a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:0.9rem; color:var(--text-strong); text-decoration:none;">Contact</a>
    </div>
    <!-- Categories Accordion (Pure CSS) -->
    <style>
      #wf-cat-toggle:checked ~ .wf-cat-content { display: grid !important; }
      #wf-cat-toggle:checked + label svg { transform: rotate(180deg); }
    </style>
    <div style="width:100%;">
      <input type="checkbox" id="wf-cat-toggle" hidden>
      <label for="wf-cat-toggle" style="width:100%; display:flex; align-items:center; justify-content:space-between; padding:1.2rem; background:transparent; border-bottom:1px solid var(--border); color:var(--accent-gold); font-family:var(--font-display); font-size:0.95rem; text-transform:uppercase; letter-spacing:0.08em; cursor:pointer;">
        <span>Categories</span>
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" style="transition:transform 0.25s ease;"><polyline points="6 9 12 15 18 9"></polyline></svg>
      </label>
      <div class="wf-cat-content" style="display:none; grid-template-columns:1fr 1fr; gap:1rem; padding:1.2rem; background:rgba(0,0,0,0.2);">
        <a href="Wall &amp; Floor Website.dc.html#wallpapers" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Wallpapers</a>
        <a href="Wall &amp; Floor Website.dc.html#wall-panels" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Wall Panels</a>
        <a href="Wall &amp; Floor Website.dc.html#wall-blinds" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Wall Blinds</a>
        <a href="Wall &amp; Floor Website.dc.html#ceiling" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Ceiling</a>
        <a href="Wall &amp; Floor Website.dc.html#moulding" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Moulding</a>
        <a href="Wall &amp; Floor Website.dc.html#flooring" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Flooring</a>
        <a href="Wall &amp; Floor Website.dc.html#curtains" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Motorized Curtains</a>
        <a href="Wall &amp; Floor Website.dc.html#turnkey" onClick="{{ closeMenu }}" class="wf-btn wf-btn--outline" style="font-size:0.75rem; padding:0.6rem; text-align:center; display:flex; align-items:center; justify-content:center; height:100%; text-decoration:none; border-radius:0;">Turnkey Interior</a>
      </div>
    </div>
    <!-- Bottom CTA -->
    <div style="width:100%; padding:1.2rem; margin-top:auto;">
      <a href="{{ waLinkGeneral }}" target="_blank" rel="noopener" onClick="{{ closeMenu }}" class="wf-btn wf-btn--primary" style="width:100%; text-align:center; border-radius:0;">Get Quote on WhatsApp</a>
    </div>
  </div>"""

count = 0
for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    if old_drawer_code in content:
        content = content.replace(old_drawer_code, '')
    
    # It's possible there are newline differences or spaces, so let's fall back to regex if simple replace fails.
    if original_content == content:
        import re
        # Convert exact string to a regex that allows variable whitespace.
        pattern = r'<!-- Top bar -->\s*<div style="display:flex;[^>]+>\s*<span[^>]*>MENU</span>.*?<!-- Bottom CTA -->.*?<a href="\{\{\s*waLinkGeneral\s*\}\}"[^>]*>Get Quote on WhatsApp</a>\s*</div>\s*</div>'
        content = re.sub(pattern, '', content, flags=re.DOTALL)
        
    if original_content != content:
        # Also clean up multiple empty newlines if created
        content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Fixed corruption in {count} files')
