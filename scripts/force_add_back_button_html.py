import glob
import os
import re

EXCLUDE = {'index.html', 'privacy-policy.html', 'terms-conditions.html', 'about-us-print-1dprefs.html'}

back_button_html = '''<!-- Global Back Button -->
<a href="{target}" aria-label="Go back" class="wf-global-back-btn" style="position:fixed; top:84px; left:20px; z-index:10001; width:40px; height:40px; border-radius:50%; background:rgba(18,14,11,0.88); border:1.5px solid #D4A34A; color:#D4A34A; display:flex; align-items:center; justify-content:center; text-decoration:none; backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px); box-shadow:0 4px 14px rgba(0,0,0,0.5), 0 0 10px rgba(212,163,74,0.25); transition:transform 0.3s ease, border-color 0.3s ease;">
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#D4A34A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
</a>'''

def force_add():
    html_files = glob.glob("*.html")
    added = 0

    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename in EXCLUDE:
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if the HTML anchor tag actually exists
        has_anchor = bool(re.search(r'<a\s+[^>]*class="wf-global-back-btn"', content))

        target = "index.html"
        if filename.startswith("blog-"):
            target = "blog.html"

        formatted_btn = back_button_html.format(target=target)

        if not has_anchor:
            if '</header>' in content:
                new_content = content.replace('</header>', '</header>\n\n  ' + formatted_btn, 1)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                added += 1
                print(f"Added back button HTML anchor to: {filename}")

    print(f"\nDone! Force-added back button HTML tag to {added} files.")

if __name__ == '__main__':
    force_add()
