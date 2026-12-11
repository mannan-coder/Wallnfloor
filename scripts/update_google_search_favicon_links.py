import glob
import re

def update_favicon_google_proof():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update Google Search proof favicon tags.")
    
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
        
        # Insert fresh versioned Google Search proof favicon tags (mark-light.webp is the dark obsidian badge)
        fresh_favicon_tags = (
            '<link rel="icon" type="image/webp" href="assets/mark-light.webp?v=5">\n'
            '<link rel="icon" type="image/png" href="assets/mark-light.png?v=5">\n'
            '<link rel="shortcut icon" href="favicon.ico?v=5">'
        )
        
        if '<head>' in content:
            content = content.replace('<head>', '<head>\n' + fresh_favicon_tags, 1)
            
        # Update OpenGraph & Schema logo links to use mark-light.webp?v=5
        content = content.replace(
            '"url": "https://www.wallnfloor.com/assets/mark-dark.webp"',
            '"url": "https://www.wallnfloor.com/assets/mark-light.webp?v=5"'
        )
        content = content.replace(
            '"image": "https://www.wallnfloor.com/assets/mark-dark.webp"',
            '"image": "https://www.wallnfloor.com/assets/mark-light.webp?v=5"'
        )
        content = content.replace(
            'content="https://www.wallnfloor.com/assets/mark-dark.webp"',
            'content="https://www.wallnfloor.com/assets/mark-light.webp?v=5"'
        )
            
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated Google Search proof favicon links in {count} HTML files!")

if __name__ == "__main__":
    update_favicon_google_proof()
