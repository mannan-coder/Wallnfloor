import os
import re

project_dir = 'f:/Wallnfloor/project'

drawer_js_head = '''<script>
  function wfToggleMenu(e) {
    if (e) {
      if (e.preventDefault) e.preventDefault();
      if (e.stopPropagation) e.stopPropagation();
    }
    var drawer = document.querySelector('.wf-mobile-drawer');
    if (!drawer) return;
    var isOpen = drawer.classList.contains('is-open') || drawer.getAttribute('data-open') === 'true';
    if (isOpen) {
      drawer.classList.remove('is-open', 'open');
      drawer.setAttribute('data-open', 'false');
      drawer.style.cssText = 'position:fixed !important; inset:0 !important; z-index:100000 !important; background:rgba(16,13,11,0.98) !important; backdrop-filter:blur(12px) !important; -webkit-backdrop-filter:blur(12px) !important; display:flex !important; flex-direction:column !important; align-items:stretch !important; overflow-y:auto !important; opacity:0 !important; transform:translateX(100%) !important; pointer-events:none !important; transition:opacity 0.3s ease, transform 0.3s ease !important;';
    } else {
      drawer.classList.add('is-open', 'open');
      drawer.setAttribute('data-open', 'true');
      drawer.style.cssText = 'position:fixed !important; inset:0 !important; z-index:100000 !important; background:rgba(16,13,11,0.98) !important; backdrop-filter:blur(12px) !important; -webkit-backdrop-filter:blur(12px) !important; display:flex !important; flex-direction:column !important; align-items:stretch !important; overflow-y:auto !important; opacity:1 !important; transform:translateX(0) !important; pointer-events:auto !important; visibility:visible !important; transition:opacity 0.3s ease, transform 0.3s ease !important;';
    }
  }
  function wfCloseMenu(e) {
    if (e) {
      if (e.preventDefault) e.preventDefault();
      if (e.stopPropagation) e.stopPropagation();
    }
    var drawer = document.querySelector('.wf-mobile-drawer');
    if (!drawer) return;
    drawer.classList.remove('is-open', 'open');
    drawer.setAttribute('data-open', 'false');
    drawer.style.cssText = 'position:fixed !important; inset:0 !important; z-index:100000 !important; background:rgba(16,13,11,0.98) !important; backdrop-filter:blur(12px) !important; -webkit-backdrop-filter:blur(12px) !important; display:flex !important; flex-direction:column !important; align-items:stretch !important; overflow-y:auto !important; opacity:0 !important; transform:translateX(100%) !important; pointer-events:none !important; transition:opacity 0.3s ease, transform 0.3s ease !important;';
  }
</script>'''

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

count = 0
for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Inject wfToggleMenu script before </head> if not present
    if 'wfToggleMenu' not in content:
        if '</head>' in content:
            content = content.replace('</head>', drawer_js_head + '\n</head>', 1)
    
    # 2. Add onclick="wfToggleMenu(event)" to header menu buttons
    content = re.sub(
        r'(class="[^"]*header-menu-btn[^"]*")',
        r'\1 onclick="wfToggleMenu(event)"',
        content
    )
    content = re.sub(
        r'(aria-label="Open menu")',
        r'\1 onclick="wfToggleMenu(event)"',
        content
    )
    
    # Avoid duplicate onclicks
    content = content.replace('onclick="wfToggleMenu(event)" onclick="wfToggleMenu(event)"', 'onclick="wfToggleMenu(event)"')
    
    # 3. Add onclick="wfCloseMenu(event)" to close buttons
    content = re.sub(
        r'(aria-label="Close menu")',
        r'\1 onclick="wfCloseMenu(event)"',
        content
    )
    content = content.replace('onclick="wfCloseMenu(event)" onclick="wfCloseMenu(event)"', 'onclick="wfCloseMenu(event)"')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    count += 1

print(f"Applied bulletproof drawer toggle handlers to {count} HTML files!")
