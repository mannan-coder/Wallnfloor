import re
import os

def remove_filter_chips():
    for fname in os.listdir('.'):
        if not fname.endswith('.html'):
            continue
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'portfolio-filter-bar' not in content and '.pf-chip' not in content:
            continue

        # 1. Remove the entire portfolio-filter-bar HTML block
        content = re.sub(
            r'<!-- PORTFOLIO CATEGORY FILTER BAR -->\s*<div class="portfolio-filter-bar".*?</div>',
            '',
            content,
            flags=re.DOTALL
        )
        content = re.sub(
            r'<div class="portfolio-filter-bar".*?</div>',
            '',
            content,
            flags=re.DOTALL
        )

        # 2. Remove pf-chip CSS block
        content = re.sub(
            r'<style>\s*\.pf-chip\.active\s*\{.*?\}\s*</style>',
            '',
            content,
            flags=re.DOTALL
        )

        # 3. Clean up dataset/class edits on portfolio-card-item if present
        content = content.replace('portfolio-card-item', '')
        content = re.sub(r'data-cat="\{\{\s*item\.key\s*\}\}"', '', content)

        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Removed filter chips bar from {fname}")

if __name__ == '__main__':
    remove_filter_chips()
