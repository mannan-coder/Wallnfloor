import glob
import re

html_files = glob.glob('*.dc.html')
count = 0

correct_drawer_style = """drawerStyle: {
        position: 'fixed', inset: 0, zIndex: 60,
        background: 'rgba(16,13,11,0.97)', backdropFilter: 'blur(8px)', WebkitBackdropFilter: 'blur(8px)',
        display: 'flex', flexDirection: 'column', alignItems: 'stretch', overflowY: 'auto',
        opacity: this.state.menuOpen ? 1 : 0,
        transform: this.state.menuOpen ? 'translateX(0)' : 'translateX(100%)',
        pointerEvents: this.state.menuOpen ? 'auto' : 'none',
        transition: 'opacity 0.28s ease, transform 0.28s ease'
      }"""

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    
    # Replace existing drawerStyle
    pattern = r'drawerStyle:\s*\{[^}]+\}'
    content = re.sub(pattern, correct_drawer_style, content)
    
    if original_content != content:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Updated drawerStyle in {count} files')
