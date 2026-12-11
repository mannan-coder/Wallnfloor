import glob
import re

def update_favicon_v10():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update logo & favicon versioning to ?v=10.")
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Update versioning to ?v=10
        content = content.replace('assets/mark-dark.webp?v=9', 'assets/mark-dark.webp?v=10')
        content = content.replace('assets/mark-light.webp?v=9', 'assets/mark-light.webp?v=10')
        content = content.replace('assets/mark-light.png?v=9', 'assets/mark-light.png?v=10')
        content = content.replace('favicon.ico?v=9', 'favicon.ico?v=10')
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated HTML files with optically balanced version ?v=10 in {count} HTML files!")

if __name__ == "__main__":
    update_favicon_v10()
