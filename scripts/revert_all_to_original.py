import glob
import re
import os

def revert_all():
    html_files = glob.glob("*.html")
    reverted_count = 0

    back_button_html = '''<!-- Global Back Button -->
<a href="{target}" aria-label="{aria}" class="wf-global-back-btn" style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;" onmouseover="this.style.transform='scale(1.08)'; this.style.background='#fff';" onmouseout="this.style.transform='scale(1)'; this.style.background='var(--accent-gold)';">
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <line x1="19" y1="12" x2="5" y2="12"></line>
    <polyline points="12 19 5 12 12 5"></polyline>
  </svg>
</a>'''

    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename == "index.html":
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        new_content = content

        # 1. Revert blog-*.html breadcrumb wrapper
        if filename.startswith("blog-"):
            new_content = re.sub(
                r'<div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:1.2rem; flex-wrap:nowrap;">\s*<a [^>]*>.*?</a>\s*<nav aria-label="Breadcrumb" style="margin-bottom:0;">',
                '<nav aria-label="Breadcrumb" style="margin-bottom:1.4rem;">',
                new_content,
                flags=re.DOTALL
            )
            new_content = re.sub(
                r'(<nav aria-label="Breadcrumb".*?</nav>)\s*</div>',
                r'\1',
                new_content,
                flags=re.DOTALL
            )

        # 2. Revert subcategory pages inline eyebrow wrapper
        else:
            new_content = re.sub(
                r'<div style="display:inline-flex; align-items:center; justify-content:center; gap:0.7rem; margin-bottom:0.8rem;">\s*<a [^>]*>.*?</a>\s*<span class="wf-eyebrow',
                '<span class="wf-eyebrow',
                new_content,
                flags=re.DOTALL
            )
            new_content = re.sub(
                r'(<span class="wf-eyebrow.*?</span>)\s*</div>',
                r'\1',
                new_content,
                flags=re.DOTALL
            )

        # 3. Clean up any inline/floating back button tags
        new_content = re.sub(r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', new_content, flags=re.DOTALL)
        new_content = re.sub(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', new_content, flags=re.DOTALL)

        # 4. Insert original clean floating back button (not on index.html and not on blog.html)
        if filename not in ["index.html", "blog.html"]:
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
            reverted_count += 1

    print(f"Reverted {reverted_count} HTML files back to clean original layout!")

def revert_blog_html_css():
    if os.path.exists("blog.html"):
        with open("blog.html", 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Remove mobile margin-inline offset
        new_content = content.replace('  .blog-header-box + div {\n    margin-inline: -0.75rem !important;\n    width: calc(100% + 1.5rem) !important;\n  }\n', '')
        
        if new_content != content:
            with open("blog.html", 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Reverted blog.html mobile CSS changes.")

if __name__ == '__main__':
    revert_all()
    revert_blog_html_css()
