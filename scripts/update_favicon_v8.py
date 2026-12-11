import glob
import re

def update_favicon_v8():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update header logo & silver favicon versioning to ?v=8.")
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Strip old favicon tags
        content = re.sub(
            r'<link\s+rel="icon"\s+type="image/[^"]+"\s+href="assets/mark-[^"]+">',
            '',
            content
        )
        content = re.sub(
            r'<link\s+rel="shortcut icon"\s+href="favicon\.ico[^"]*">',
            '',
            content
        )
        
        # Header logo uses mark-dark.webp (Pure White box)
        # Favicon uses mark-light.webp & favicon.ico (Bright Silver box)
        fresh_favicon_tags = (
            '<link rel="icon" type="image/webp" href="assets/mark-light.webp?v=8">\n'
            '<link rel="icon" type="image/png" href="assets/mark-light.png?v=8">\n'
            '<link rel="shortcut icon" href="favicon.ico?v=8">'
        )
        
        if '<head>' in content:
            content = content.replace('<head>', '<head>\n' + fresh_favicon_tags, 1)
            
        # Ensure header logo uses mark-dark.webp?v=8
        content = content.replace('src="assets/mark-dark.webp"', 'src="assets/mark-dark.webp?v=8"')
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated Header Logo to Pure White & Favicon to Bright Silver in {count} HTML files!")

if __name__ == "__main__":
    update_favicon_v8()
