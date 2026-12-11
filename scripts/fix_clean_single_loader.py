import os
import re

project_dir = 'f:/Wallnfloor/project'

# 1. Update support.js to eliminate skeleton placeholder boxes
with open(os.path.join(project_dir, 'support.js'), 'r', encoding='utf-8') as f:
    supp_content = f.read()

supp_content = re.sub(
    r'\.sc-placeholder\{[^}]*\}',
    '.sc-placeholder{display:none!important;opacity:0!important;visibility:hidden!important}',
    supp_content
)
supp_content = re.sub(
    r'\.sc-interp\.sc-missing\{[^}]*\}',
    '.sc-interp.sc-missing{display:none!important;opacity:0!important;visibility:hidden!important}',
    supp_content
)

with open(os.path.join(project_dir, 'support.js'), 'w', encoding='utf-8') as f:
    f.write(supp_content)

print("Updated support.js!")

# 2. Update all HTML files with robust clean loader CSS and auto-dismiss script
html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

loader_override_css = '''
/* Hide all skeleton box placeholders and enforce single clean page loader */
.sc-placeholder, .sc-interp.sc-missing, html.sc-dc-streaming .sc-placeholder {
  display: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
}
@keyframes wfPulse {
  0% { transform: scale(0.95); opacity: 0.4; }
  50% { transform: scale(1.05); opacity: 0.85; }
  100% { transform: scale(0.95); opacity: 0.4; }
}
.wf-page-loader {
  position: fixed !important;
  inset: 0 !important;
  background: #100D0B !important;
  z-index: 99999 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  opacity: 1;
  visibility: visible;
  transition: opacity 0.35s ease, visibility 0.35s ease;
  pointer-events: none !important;
}
.wf-page-loader.wf-hidden {
  opacity: 0 !important;
  visibility: hidden !important;
}
'''

new_loader_block = '''<div class="wf-page-loader" id="pageLoader"><img decoding="async" loading="eager" fetchpriority="high" alt="Wall & Floor Home Interior" src="assets/mark-dark.webp?v=10" style="width: 52px; opacity: 0.75; animation: wfPulse 1.8s infinite ease-in-out;" width="150" height="151" /></div>
  <script>
    (function() {
      function dismissLoader() {
        var el = document.getElementById('pageLoader');
        if (el) el.classList.add('wf-hidden');
      }
      if (document.readyState === 'complete' || document.readyState === 'interactive') {
        setTimeout(dismissLoader, 100);
      } else {
        document.addEventListener('DOMContentLoaded', function() { setTimeout(dismissLoader, 100); });
        window.addEventListener('load', dismissLoader);
      }
      setTimeout(dismissLoader, 500);
    })();
  </script>'''

for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove old loader override CSS if present, then add clean loader CSS
    content = re.sub(
        r'/\* Hide all skeleton box placeholders.*?\*/\s*\.sc-placeholder.*?\n\}',
        '',
        content,
        flags=re.DOTALL
    )
    
    if '/* Hide all skeleton box placeholders' not in content:
        if '</style>' in content:
            content = content.replace('</style>', loader_override_css + '\n</style>', 1)

    # Clean up any existing pageLoader divs or scripts
    content = re.sub(
        r'<div class="wf-page-loader"[^>]*>.*?</div>(\s*<script>.*?</script>)?',
        new_loader_block,
        content,
        flags=re.DOTALL
    )
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Successfully updated {len(html_files)} HTML files with robust auto-dismissing single loader!")
