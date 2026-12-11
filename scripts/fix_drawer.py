import glob
import re

html_files = glob.glob('*.dc.html')

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Update the drawer div template style attribute
    old_div_pattern = r'<div\s+style="position:\s*fixed;\s*inset:\s*0;\s*z-index:\s*60;\s*background:\s*rgba\(16,13,11,0\.97\);[^"]*opacity:\s*\{\{\s*menuOpen\s*\?\s*1\s*:\s*0\s*\}\}[^"]*">'
    
    if re.search(old_div_pattern, content):
        content = re.sub(old_div_pattern, '<div style="{{ drawerStyle }}">', content)
        print(f"Updated drawer template style in {file}")

    # 2. Add Component logic if it is missing
    class_match = re.search(r'class\s+Component\s+extends\s+DCLogic\s*\{', content)
    if class_match:
        # Check if state is defined
        has_state = 'state =' in content or 'state=' in content
        if not has_state:
            pos = class_match.end()
            content = content[:pos] + '\n  state = { menuOpen: false };' + content[pos:]
            print(f"Injected state in {file}")
        else:
            state_match = re.search(r'state\s*=\s*\{([^}]+)\}', content)
            if state_match and 'menuOpen' not in state_match.group(1):
                content = re.sub(r'(state\s*=\s*\{)', r'\1menuOpen: false, ', content)
                print(f"Added menuOpen to state in {file}")

        # Check and inject closeMenu / toggleMenu methods
        if 'closeMenu =' not in content and 'closeMenu=' not in content:
            pos = content.find('state =')
            if pos == -1:
                pos = content.find('state=')
            if pos != -1:
                state_end = content.find('};', pos)
                if state_end != -1:
                    inject_pos = state_end + 2
                    content = content[:inject_pos] + '\n  closeMenu = () => this.setState({ menuOpen: false });\n  toggleMenu = () => this.setState((s) => ({ menuOpen: !s.menuOpen }));' + content[inject_pos:]
                    print(f"Injected closeMenu/toggleMenu methods in {file}")

        # Check and inject renderVals return properties
        render_vals_match = re.search(r'renderVals\(\)\s*\{[^{]*\breturn\s*\{', content)
        if render_vals_match:
            return_pos = render_vals_match.end()
            
            # Check and inject menuOpen, toggleMenu, closeMenu in renderVals
            for prop in ['menuOpen', 'toggleMenu', 'closeMenu']:
                if f'{prop}:' not in content[return_pos:return_pos+2000]:
                    if prop == 'menuOpen':
                        val = 'this.state.menuOpen'
                    else:
                        val = f'this.{prop}'
                    content = content[:return_pos] + f'\n      {prop}: {val},' + content[return_pos:]
                    print(f"Injected {prop} in renderVals in {file}")
            
            # Check and inject drawerStyle in renderVals
            if 'drawerStyle:' not in content[return_pos:return_pos+2000]:
                drawer_style_js = """\n      drawerStyle: {
        position: 'fixed', inset: 0, zIndex: 60,
        background: 'rgba(16,13,11,0.97)', backdropFilter: 'blur(8px)', WebkitBackdropFilter: 'blur(8px)',
        display: 'flex', flexDirection: 'column', alignItems: 'stretch', overflowY: 'auto',
        opacity: this.state.menuOpen ? 1 : 0,
        transform: this.state.menuOpen ? 'translateX(0)' : 'translateX(100%)',
        pointerEvents: this.state.menuOpen ? 'auto' : 'none',
        transition: 'opacity 0.28s ease, transform 0.28s ease'
      },"""
                content = content[:return_pos] + drawer_style_js + content[return_pos:]
                print(f"Injected drawerStyle in renderVals in {file}")

    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)
