import glob
import re
import os

def cleanup_duplicate_back_buttons():
    html_files = glob.glob("*.html")
    cleaned_count = 0

    back_button_html = '''<!-- Global Back Button -->
<a href="{target}" aria-label="{aria}" class="wf-global-back-btn" style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;" onmouseover="this.style.transform='scale(1.08)'; this.style.background='#fff';" onmouseout="this.style.transform='scale(1)'; this.style.background='var(--accent-gold)';">
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <line x1="19" y1="12" x2="5" y2="12"></line>
    <polyline points="12 19 5 12 12 5"></polyline>
  </svg>
</a>'''

    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename in ["index.html", "blog.html"]:
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Remove ALL back button tags first
        new_content = re.sub(r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', content, flags=re.DOTALL)
        new_content = re.sub(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', new_content, flags=re.DOTALL)

        # Insert exactly ONE clean back button at original left: 74px; top: 84px; position
        if filename.startswith("blog-"):
            btn = back_button_html.format(target="blog.html", aria="Go Back to All Blogs")
        else:
            btn = back_button_html.format(target="index.html", aria="Go Back to Main Page")

        if '<!-- Background Music Player -->' in new_content:
            new_content = new_content.replace('<!-- Background Music Player -->', btn + '\n\n<!-- Background Music Player -->')
        elif '</body>' in new_content:
            new_content = new_content.replace('</body>', btn + '\n</body>')

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            cleaned_count += 1

    print(f"Cleaned and restored exact single back button across {cleaned_count} files.")

if __name__ == '__main__':
    cleanup_duplicate_back_buttons()
