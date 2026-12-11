import glob
import re

def update_favicon_cachebust():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update favicon links with cache busting.")
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Replace old favicon links with versioned mark-dark.webp & favicon.ico
        # <link rel="icon" ...>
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
        
        # Insert fresh versioned favicon tags right after <head>
        fresh_favicon_tags = (
            '<link rel="icon" type="image/webp" href="assets/mark-dark.webp?v=3">\n'
            '<link rel="icon" type="image/png" href="assets/mark-dark.png?v=3">\n'
            '<link rel="shortcut icon" href="favicon.ico?v=3">'
        )
        
        if '<head>' in content:
            content = content.replace('<head>', '<head>\n' + fresh_favicon_tags, 1)
            
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated favicon links with cache busting in {count} HTML files!")

if __name__ == "__main__":
    update_favicon_cachebust()
