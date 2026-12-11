import glob
import re
import os

def fix_header_nav_div():
    html_files = glob.glob("*.html")
    fixed_files = []

    pattern = re.compile(
        r'(</nav>)\s*\r?\n\s*</div>\s*\r?\n(\s*<div style="display:flex; align-items:center; gap:1rem; flex:none; justify-self:end;">)',
        re.IGNORECASE
    )

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if pattern.search(content):
            new_content = pattern.sub(r'\1\n\2', content)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            fixed_files.append(os.path.basename(filepath))

    print(f"Fixed stray </div> in header in {len(fixed_files)} files: {fixed_files}")

if __name__ == '__main__':
    fix_header_nav_div()
