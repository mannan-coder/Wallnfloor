import glob
import re

def update_favicon_v9():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update logo & favicon versioning to ?v=9.")
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Update versioning to ?v=9
        content = content.replace('assets/mark-dark.webp?v=8', 'assets/mark-dark.webp?v=9')
        content = content.replace('assets/mark-light.webp?v=8', 'assets/mark-light.webp?v=9')
        content = content.replace('assets/mark-light.png?v=8', 'assets/mark-light.png?v=9')
        content = content.replace('favicon.ico?v=8', 'favicon.ico?v=9')
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated HTML files with 100% identical boxes version ?v=9 in {count} HTML files!")

if __name__ == "__main__":
    update_favicon_v9()
