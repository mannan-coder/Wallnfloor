import glob
import re

html_files = glob.glob('*.dc.html')
count = 0

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    
    # Replace object syntax with string syntax
    pattern = r"drawerCatsChevronStyle:\s*\{\s*transform:\s*this\.state\.drawerCatsOpen\s*\?\s*'rotate\(180deg\)'\s*:\s*'none',\s*transition:\s*'transform 0\.3s ease'\s*\}"
    replacement = "drawerCatsChevronStyle: this.state.drawerCatsOpen ? 'transform:rotate(180deg); transition:transform 0.25s ease;' : 'transition:transform 0.25s ease;'"
    
    content = re.sub(pattern, replacement, content)
    
    if original_content != content:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Fixed chevron style in {count} files')
