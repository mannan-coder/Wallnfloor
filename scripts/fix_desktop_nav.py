import glob
import re

def fix_desktop_nav():
    html_files = glob.glob("*.html")
    count = 0
    
    desktop_nav_replacement = '''<nav style="display:flex; align-items:center; gap:1.6rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Home</a>
        <a href="about-us.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">About</a>
        <a href="contact-us.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Contact</a>
        <a href="blog.html" style="font-size:0.88rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:700; color:#FFFFFF; text-decoration:none; white-space:nowrap; flex:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='#FFFFFF'">Blog</a>
      </nav>'''

    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Match <nav ... class="header-nav-desktop">...</nav>
        content = re.sub(
            r'<nav[^>]*class="header-nav-desktop"[^>]*>.*?</nav>',
            desktop_nav_replacement,
            content,
            flags=re.DOTALL | re.IGNORECASE
        )

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Fixed desktop header nav in {count} HTML files.")

if __name__ == '__main__':
    fix_desktop_nav()
