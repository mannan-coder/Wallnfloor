import os
import re

project_dir = 'f:/Wallnfloor/project'

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

CORRECT_SCRIPT = '''<script>
  function wfToggleMenu(e) {
    if (e) { if (e.stopPropagation) e.stopPropagation(); }
    var drawer = document.querySelector('.wf-mobile-drawer');
    if (!drawer) return;
    var isOpen = drawer.classList.contains('is-open') || drawer.getAttribute('data-open') === 'true';
    if (isOpen) {
      wfCloseMenu(e);
    } else {
      drawer.classList.add('is-open', 'open');
      drawer.setAttribute('data-open', 'true');
      drawer.style.cssText = 'position:fixed !important; inset:0 !important; z-index:100000 !important; background:rgba(16,13,11,0.98) !important; backdrop-filter:blur(12px) !important; -webkit-backdrop-filter:blur(12px) !important; display:flex !important; flex-direction:column !important; align-items:stretch !important; overflow-y:auto !important; opacity:1 !important; transform:translateX(0) !important; pointer-events:auto !important; visibility:visible !important; transition:opacity 0.3s ease, transform 0.3s ease !important;';
    }
  }
  function wfCloseMenu(e) {
    if (e) { if (e.stopPropagation) e.stopPropagation(); }
    var drawer = document.querySelector('.wf-mobile-drawer');
    if (!drawer) return;
    drawer.classList.remove('is-open', 'open');
    drawer.setAttribute('data-open', 'false');
    drawer.style.cssText = 'position:fixed !important; inset:0 !important; z-index:100000 !important; background:rgba(16,13,11,0.98) !important; backdrop-filter:blur(12px) !important; -webkit-backdrop-filter:blur(12px) !important; display:flex !important; flex-direction:column !important; align-items:stretch !important; overflow-y:auto !important; opacity:0 !important; transform:translateX(100%) !important; pointer-events:none !important; transition:opacity 0.3s ease, transform 0.3s ease !important;';
  }
</script>'''

updated_count = 0
error_files = []

for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    orig_content = content

    # Replace the ENTIRE <script> block that contains wfToggleMenu
    # Match from <script> containing wfToggleMenu all the way to the matching </script>
    pattern = re.compile(
        r'<script>\s*\n\s*function wfToggleMenu\(e\)\s*\{.*?</script>',
        re.DOTALL
    )
    
    match = pattern.search(content)
    if match:
        content = content[:match.start()] + CORRECT_SCRIPT + content[match.end():]
    
    if content != orig_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        updated_count += 1

print(f"Fixed wfToggleMenu/wfCloseMenu script block in {updated_count} HTML files!")
