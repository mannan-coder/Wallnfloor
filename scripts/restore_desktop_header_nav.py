import glob
import re

original_desktop_nav = '''<nav style="display:flex; align-items:center; gap:1.4rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html" style="font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500; color:var(--text-dim); white-space:nowrap; flex:none; text-decoration:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='var(--text-dim)'">Home</a>
        <a href="about-us.html" style="font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500; color:var(--text-dim); white-space:nowrap; flex:none; text-decoration:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='var(--text-dim)'">About</a>
        <a href="contact-us.html" style="font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500; color:var(--text-dim); white-space:nowrap; flex:none; text-decoration:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='var(--text-dim)'">Contact Us</a>
        <a href="blog.html" style="font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500; color:var(--text-dim); white-space:nowrap; flex:none; text-decoration:none; transition:color 0.2s;" onmouseover="this.style.color='var(--accent-gold)'" onmouseout="this.style.color='var(--text-dim)'">Blog</a>
      </nav>'''

def main():
    html_files = glob.glob("*.html")
    count = 0
    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Replace desktop nav block
        content = re.sub(
            r'<nav[^>]*class="header-nav-desktop"[^>]*>.*?</nav>',
            original_desktop_nav,
            content,
            flags=re.DOTALL | re.IGNORECASE
        )

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Restored original desktop header nav in {count} HTML files.")

if __name__ == '__main__':
    main()
