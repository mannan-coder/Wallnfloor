import os
import re

EXCLUDE = {'index.html', 'privacy-policy.html', 'terms-conditions.html', 'about-us-print-1dprefs.html'}

back_button_html = '''<!-- Global Back Button -->
<a href="{target}" aria-label="Go back" class="wf-global-back-btn" style="position:fixed; top:84px; left:20px; z-index:10001; width:40px; height:40px; border-radius:50%; background:rgba(18,14,11,0.88); border:1.5px solid #D4A34A; color:#D4A34A; display:flex; align-items:center; justify-content:center; text-decoration:none; backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px); box-shadow:0 4px 14px rgba(0,0,0,0.5), 0 0 10px rgba(212,163,74,0.25); transition:transform 0.3s ease, border-color 0.3s ease;">
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#D4A34A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
</a>'''

def fix_every_single_html():
    files = [f for f in os.listdir('.') if f.endswith('.html')]
    print(f"Total HTML files found: {len(files)}")
    
    updated = 0
    added = 0

    for filename in files:
        if filename in EXCLUDE:
            continue

        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()

        target = "index.html"
        if filename.startswith("blog-"):
            target = "blog.html"

        formatted_btn = back_button_html.format(target=target)

        # Check if wf-global-back-btn anchor tag exists
        if '<a href=' in content and 'wf-global-back-btn' in content:
            # Replace existing anchor tag
            new_content = re.sub(
                r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>',
                formatted_btn,
                content,
                flags=re.DOTALL
            )
            if new_content == content:
                new_content = re.sub(
                    r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>',
                    formatted_btn,
                    content,
                    flags=re.DOTALL
                )
            if new_content != content:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                updated += 1
        else:
            # Insert after </header>
            if '</header>' in content:
                new_content = content.replace('</header>', '</header>\n\n  ' + formatted_btn, 1)
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                added += 1
                print(f"ADDED back button to: {filename}")

    print(f"Summary: ADDED to {added} files, UPDATED {updated} files.")

if __name__ == '__main__':
    fix_every_single_html()
