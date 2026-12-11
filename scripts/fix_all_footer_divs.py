import glob
import re
import os

def fix_footer_brand_div():
    html_files = glob.glob("*.html")
    fixed_files = []

    # Pattern where </div> is missing right after <span ...>WALL &amp; FLOOR</span> inside <div class="wf-footer-brand">
    pattern = re.compile(
        r'(<div class="wf-footer-brand">\s*<img[^>]*>\s*<span[^>]*>WALL &amp; FLOOR</span>)\s*\r?\n\s*(<div class="wf-footer-nav">)',
        re.IGNORECASE
    )

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if pattern.search(content):
            new_content = pattern.sub(r'\1\n      </div>\n\n      \2', content)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            fixed_files.append(os.path.basename(filepath))

    print(f"Fixed missing </div> in footer brand in {len(fixed_files)} files: {fixed_files}")

if __name__ == '__main__':
    fix_footer_brand_div()
