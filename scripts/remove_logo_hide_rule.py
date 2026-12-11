import glob
import re

def fix_mobile_logo_in_html():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update mobile logo CSS rules.")
    
    count = 0
    pattern = re.compile(r'\.wf-logo-text\s+span:last-child\s*\{\s*display:\s*none;\s*\}')
    
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Replace the hide rule with display flex rule
        content = pattern.sub('.wf-logo-text span:last-child { display: flex !important; }', content)
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully fixed mobile logo hide rules in {count} HTML files!")

if __name__ == "__main__":
    fix_mobile_logo_in_html()
