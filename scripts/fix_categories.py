import glob
import re

html_files = glob.glob('*.dc.html')
count = 0

sc_for_pattern = r'<sc-for list="\{\{\s*categories\s*\}\}" as="cat" hint-placeholder-count="8">\s*<a href="\{\{\s*cat\.anchor\s*\}\}" onClick="\{\{\s*closeMenu\s*\}\}" style="padding:0\.6rem 0\.4rem; font-family:var\(--font-display\); font-size:0\.6rem; letter-spacing:0\.08em; text-transform:uppercase; color:var\(--text-dim\); border:1px solid rgba\(212,163,74,0\.18\); text-align:center; display:block;">\{\{\s*cat\.title\s*\}\}</a>\s*</sc-for>'

hardcoded_cats = """<a href="Wall &amp; Floor Website.dc.html#wallpapers" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Wallpapers</a>
            <a href="Wall &amp; Floor Website.dc.html#wall-panels" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Wall Panels</a>
            <a href="Wall &amp; Floor Website.dc.html#wall-blinds" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Wall Blinds</a>
            <a href="Wall &amp; Floor Website.dc.html#ceiling" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Ceiling</a>
            <a href="Wall &amp; Floor Website.dc.html#moulding" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Moulding</a>
            <a href="Wall &amp; Floor Website.dc.html#flooring" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Flooring</a>
            <a href="Wall &amp; Floor Website.dc.html#curtains" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Motorized Curtains</a>
            <a href="Wall &amp; Floor Website.dc.html#turnkey" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">Turnkey Interior</a>"""

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    
    content = re.sub(sc_for_pattern, hardcoded_cats, content)
    
    # Just to make sure we also catch it if there are minor whitespace differences
    if original_content == content:
        alt_pattern = r'<sc-for list="\{\{\s*categories\s*\}\}"[^>]*>.*?<\/sc-for>'
        # We must be careful not to replace OTHER sc-for loops over categories!
        # Wait, the homepage might have another sc-for loop for the hero grid!
        # The hero grid loop is:
        # <sc-for list="{{ categories }}" as="cat" hint-placeholder-count="8">
        #   <a href="{{ cat.anchor }}" class="wf-btn wf-btn--gold wf-hero-chip" style="{{ cat.chipStyle }}">{{ cat.heroLabel }}</a>
        # </sc-for>
        # So I must ensure I only target the one with the drawer link styling!
        pass
        
    if original_content != content:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Replaced category loop with hardcoded links in {count} files')
