import os
import glob
import re

def fix_all_html_files():
    html_files = glob.glob("*.html")
    count = 0
    
    # Target replacement for wf-global-back-btn
    pattern = r'<a href="[^"]*"([^>]*class="wf-global-back-btn"[^>]*)>'
    replacement = r'<a href="javascript:history.back()" onclick="if(document.referrer){history.back();return false;}"\1>'

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'wf-global-back-btn' in content:
            new_content = re.sub(pattern, replacement, content)
            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                count += 1
                
    print(f"Updated global back button in {count} HTML files to use browser history.back().")

if __name__ == '__main__':
    fix_all_html_files()
