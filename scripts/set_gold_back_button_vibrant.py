import glob
import re
import os

def update_back_buttons():
    html_files = glob.glob("*.html")
    updated = 0

    back_button_html = '''<!-- Global Back Button -->
<a href="{target}" aria-label="Go back" class="wf-global-back-btn" style="position:fixed; top:84px; left:20px; z-index:10001; width:40px; height:40px; border-radius:50%; background:rgba(18,14,11,0.88); border:1.5px solid #D4A34A; color:#D4A34A; display:flex; align-items:center; justify-content:center; text-decoration:none; backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px); box-shadow:0 4px 14px rgba(0,0,0,0.5), 0 0 10px rgba(212,163,74,0.25); transition:transform 0.3s ease, border-color 0.3s ease;">
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#D4A34A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
</a>'''

    # Ensure blog.html has back button to index.html
    with open("blog.html", "r", encoding="utf-8") as f:
        blog_content = f.read()

    if "wf-global-back-btn" not in blog_content:
        btn_tag = back_button_html.format(target="index.html")
        blog_content = blog_content.replace('<section class="wf-reveal wf-revealed"', btn_tag + '\n\n    <section class="wf-reveal wf-revealed"', 1)
        with open("blog.html", "w", encoding="utf-8") as f:
            f.write(blog_content)
        print("Added back button to blog.html")

    # Now update back button SVG and styles across all HTML files
    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename in ['index.html', 'privacy-policy.html', 'terms-conditions.html', 'about-us-print-1dprefs.html']:
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'wf-global-back-btn' in content:
            target = "index.html"
            if filename.startswith("blog-"):
                target = "blog.html"

            new_btn = back_button_html.format(target=target)
            new_content = re.sub(
                r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>',
                new_btn,
                content,
                flags=re.DOTALL
            )
            if new_content == content:
                new_content = re.sub(
                    r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>',
                    new_btn,
                    content,
                    flags=re.DOTALL
                )

            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                updated += 1

    print(f"\nUpdated vibrant gold back buttons across {updated} HTML files.")

if __name__ == '__main__':
    update_back_buttons()
