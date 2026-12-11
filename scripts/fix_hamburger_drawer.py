import os
import re

project_dir = 'f:/Wallnfloor/project'

# 1. Update support.js with class toggling
supp_path = os.path.join(project_dir, 'support.js')
with open(supp_path, 'r', encoding='utf-8') as f:
    supp_content = f.read()

# Ensure CSS rule for .wf-mobile-drawer.is-open exists in BASE_CSS or styles
drawer_css_rule = '''
    .wf-mobile-drawer.is-open, .wf-mobile-drawer.open {
      opacity: 1 !important;
      transform: translateX(0) !important;
      pointer-events: auto !important;
      visibility: visible !important;
    }
'''

if '.wf-mobile-drawer.is-open' not in supp_content:
    supp_content = supp_content.replace('var BASE_CSS = `', 'var BASE_CSS = `' + drawer_css_rule)

# Update click handler in support.js
new_handler = '''      if (menuBtn && drawer) {
        e.preventDefault();
        e.stopPropagation();
        drawer.classList.toggle('is-open');
        drawer.classList.toggle('open');
      } else if ((closeBtn || e.target.closest('.wf-mobile-drawer a')) && drawer) {
        drawer.classList.remove('is-open', 'open');
      }'''

supp_content = re.sub(
    r'if\s*\(menuBtn\s*&&\s*drawer\)\s*\{.*?\}\s*else\s*if\s*\(\(closeBtn.*?\)\s*&&\s*drawer\)\s*\{.*?\}',
    new_handler,
    supp_content,
    flags=re.DOTALL
)

with open(supp_path, 'w', encoding='utf-8') as f:
    f.write(supp_content)

print("Updated support.js drawer click handler!")

# 2. Add .wf-mobile-drawer.is-open rule to all HTML files inside <style>
html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

count = 0
for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if '.wf-mobile-drawer.is-open' not in content:
        if '</style>' in content:
            content = content.replace('</style>', drawer_css_rule + '\n</style>', 1)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

print(f"Updated CSS in {count} HTML files!")
