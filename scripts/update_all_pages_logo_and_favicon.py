import os
import glob
import re

def update_html_files():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update.")
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # 1. Update favicon link to use mark-light.webp for modern light grey badge in Google Search
        # <link rel="icon" type="image/png" href="assets/mark-dark.webp"> -> href="assets/mark-light.webp"
        content = re.sub(
            r'<link\s+rel="icon"\s+type="image/png"\s+href="assets/mark-dark\.webp">',
            '<link rel="icon" type="image/webp" href="assets/mark-light.webp">\n<link rel="icon" type="image/png" href="assets/mark-light.png">',
            content
        )
        
        # Also ensure favicon.ico link exists
        if '<link rel="shortcut icon" href="favicon.ico">' not in content:
            content = content.replace(
                '<meta charset="utf-8">',
                '<link rel="shortcut icon" href="favicon.ico">\n<meta charset="utf-8">'
            )
            
        # 2. Update og:image / twitter:image / json-ld logo to mark-light.webp for search engines
        content = content.replace(
            '"url": "https://www.wallnfloor.com/assets/mark-dark.webp"',
            '"url": "https://www.wallnfloor.com/assets/mark-light.webp"'
        )
        content = content.replace(
            '"image": "https://www.wallnfloor.com/assets/mark-dark.webp"',
            '"image": "https://www.wallnfloor.com/assets/mark-light.webp"'
        )
        content = content.replace(
            'content="https://www.wallnfloor.com/assets/mark-dark.webp"',
            'content="https://www.wallnfloor.com/assets/mark-light.webp"'
        )

        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated favicon & logo metadata in {count} HTML files!")

if __name__ == "__main__":
    update_html_files()
