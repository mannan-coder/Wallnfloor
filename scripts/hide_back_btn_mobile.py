import glob
import re

def hide_back_btn_on_mobile():
    html_files = glob.glob("*.html")
    updated = 0
    
    # The CSS rule to add
    hide_rule = "      .wf-global-back-btn { display: none !important; }\n"
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Only process files that have both a back button and a mobile media query
        if 'wf-global-back-btn' not in content:
            continue
        if '@media (max-width: 640px)' not in content:
            continue
        # Skip if already added
        if '.wf-global-back-btn { display: none' in content:
            continue
        
        # Insert the rule right after the opening of the mobile media query
        # Find: @media (max-width: 640px) {
        # Insert the hide rule as the first line inside the block
        new_content = content.replace(
            '@media (max-width: 640px) {\n',
            '@media (max-width: 640px) {\n' + hide_rule
        )
        # Also handle \r\n line endings
        if new_content == content:
            new_content = content.replace(
                '@media (max-width: 640px) {\r\n',
                '@media (max-width: 640px) {\r\n' + hide_rule
            )
        
        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1
    
    print(f"Added mobile back button hide rule to {updated} HTML files.")

if __name__ == '__main__':
    hide_back_btn_on_mobile()
