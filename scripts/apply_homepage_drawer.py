import glob
import re
import os

html_files = glob.glob('*.dc.html')

drawer_html = '''  <!-- mobile / full drawer -->
  <div style="{{ drawerStyle }}">
    <!-- Top bar: label + close -->
    <div style="display:flex; align-items:center; justify-content:space-between; padding:1rem 1.2rem; border-bottom:1px solid rgba(212,163,74,0.15); flex-shrink:0;">
      <span style="font-family:var(--font-display); font-size:0.62rem; letter-spacing:0.25em; text-transform:uppercase; color:var(--accent-gold);">Wall &amp; Floor</span>
      <button onClick="{{ closeMenu }}" aria-label="Close menu" style="width:2rem; height:2rem; display:inline-flex; align-items:center; justify-content:center; border:1px solid var(--border-strong); background:transparent; color:var(--text-strong); cursor:pointer; border-radius:2px;">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
    <!-- Nav links in a single row -->
    <div style="display:flex; align-items:stretch; border-bottom:1px solid rgba(212,163,74,0.15); flex-shrink:0;">
      <a href="Wall &amp; Floor Website.dc.html#top" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:0.85rem 0.4rem; font-family:var(--font-display); font-size:0.68rem; letter-spacing:0.12em; text-transform:uppercase; color:var(--text-dim); border-right:1px solid rgba(212,163,74,0.15); text-align:center;">Home</a>
      <a href="About Us.dc.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:0.85rem 0.4rem; font-family:var(--font-display); font-size:0.68rem; letter-spacing:0.12em; text-transform:uppercase; color:var(--text-dim); border-right:1px solid rgba(212,163,74,0.15); text-align:center;">About</a>
      <a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:0.85rem 0.4rem; font-family:var(--font-display); font-size:0.68rem; letter-spacing:0.12em; text-transform:uppercase; color:var(--text-dim); text-align:center;">Contact</a>
    </div>
    <!-- Categories accordion -->
    <div style="flex-shrink:0; border-bottom:1px solid rgba(212,163,74,0.15);">
      <button onClick="{{ toggleDrawerCats }}" style="width:100%; display:flex; align-items:center; justify-content:space-between; padding:0.85rem 1.2rem; background:transparent; border:none; cursor:pointer; color:var(--text-strong);">
        <span style="font-family:var(--font-display); font-size:0.68rem; letter-spacing:0.14em; text-transform:uppercase; color:var(--accent-gold);">Categories</span>
        <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" style="{{ drawerCatsChevronStyle }}"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <sc-if value="{{ drawerCatsOpen }}" hint-placeholder-val="{{ false }}">
        <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.4rem; padding:0.3rem 1.2rem 1rem;">
          <sc-for list="{{ categories }}" as="cat" hint-placeholder-count="8">
            <a href="{{ cat.anchor }}" onClick="{{ closeMenu }}" style="padding:0.6rem 0.4rem; font-family:var(--font-display); font-size:0.6rem; letter-spacing:0.08em; text-transform:uppercase; color:var(--text-dim); border:1px solid rgba(212,163,74,0.18); text-align:center; display:block;">{{ cat.title }}</a>
          </sc-for>
        </div>
      </sc-if>
    </div>
    <!-- Get Quote -->
    <div style="padding:1rem 1.2rem; flex-shrink:0;">
      <a href="{{ waLinkGeneral }}" target="_blank" rel="noopener" onClick="{{ closeMenu }}" class="wf-btn wf-btn--primary" style="width:100%; text-align:center; display:block; box-sizing:border-box;">Get Quote on WhatsApp</a>
    </div>
  </div>'''

count = 0
for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content

    # 1. Replace the drawer HTML
    # We find <!-- mobile drawer --> or <!-- mobile / full drawer -->
    # and replace everything up to but not including the next <!-- or <section
    pattern = r'<!-- mobile.*?drawer -->.*?(?=<!-- [A-Z0-9]+|<section)'
    
    if re.search(pattern, content, re.DOTALL):
        content = re.sub(pattern, drawer_html + '\n', content, flags=re.DOTALL)
    
    # 2. Inject state logic
    class_match = re.search(r'class\s+Component\s+extends\s+DCLogic\s*\{', content)
    if class_match:
        # State injection
        state_match = re.search(r'state\s*=\s*\{([^}]+)\}', content)
        if state_match:
            if 'drawerCatsOpen' not in state_match.group(1):
                content = re.sub(r'(state\s*=\s*\{)', r'\1drawerCatsOpen: false, ', content)
        
        # Method injection
        if 'toggleDrawerCats =' not in content and 'toggleDrawerCats=' not in content:
            pos = content.find('state =')
            if pos == -1: pos = content.find('state=')
            if pos != -1:
                state_end = content.find('};', pos)
                if state_end != -1:
                    inject_pos = state_end + 2
                    content = content[:inject_pos] + '\n  toggleDrawerCats = () => this.setState((s) => ({ drawerCatsOpen: !s.drawerCatsOpen }));' + content[inject_pos:]

        # renderVals injection
        render_vals_match = re.search(r'renderVals\(\)\s*\{[^{]*\breturn\s*\{', content)
        if render_vals_match:
            return_pos = render_vals_match.end()
            
            props_to_inject = []
            if 'drawerCatsOpen:' not in content[return_pos:return_pos+2000]:
                props_to_inject.append('drawerCatsOpen: this.state.drawerCatsOpen')
            if 'toggleDrawerCats:' not in content[return_pos:return_pos+2000]:
                props_to_inject.append('toggleDrawerCats: this.toggleDrawerCats')
            if 'drawerCatsChevronStyle:' not in content[return_pos:return_pos+2000]:
                props_to_inject.append("drawerCatsChevronStyle: { transform: this.state.drawerCatsOpen ? 'rotate(180deg)' : 'none', transition: 'transform 0.3s ease' }")
            
            if props_to_inject:
                inject_str = '\n      ' + ',\n      '.join(props_to_inject) + ','
                content = content[:return_pos] + inject_str + content[return_pos:]

    if original_content != content:
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f'Updated drawer to homepage style in {count} files')
