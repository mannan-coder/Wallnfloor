import glob
import re

html_files = glob.glob('*.dc.html')
count = 0

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    
    # Check if they are already injected
    if 'drawerCatsOpen: this.state.drawerCatsOpen' not in content:
        # Find menuOpen: this.state.menuOpen, and replace it to inject our props
        pattern = r'menuOpen:\s*this\.state\.menuOpen,'
        
        replacement = """menuOpen: this.state.menuOpen,
      drawerCatsOpen: this.state.drawerCatsOpen,
      toggleDrawerCats: this.toggleDrawerCats,
      drawerCatsChevronStyle: this.state.drawerCatsOpen ? 'transform:rotate(180deg); transition:transform 0.25s ease;' : 'transition:transform 0.25s ease;',"""
        
        content = re.sub(pattern, replacement, content)
        
    if original_content != content:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Injected drawer props in {count} files')
