import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove the extra wf-global-back-btn html block
btn_pattern = r'<!-- Global Back Button -->\s*<a href="index\.html" aria-label="Go back" class="wf-global-back-btn"[^>]*>.*?</a>'
content = re.sub(btn_pattern, '', content, flags=re.DOTALL)

# Also remove any leftover .wf-global-back-btn CSS in style block
css_pattern = r'\.wf-global-back-btn\s*\{[^}]*\}'
content = re.sub(css_pattern, '', content)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Removed extra wf-global-back-btn from wallpapers.html successfully!")
