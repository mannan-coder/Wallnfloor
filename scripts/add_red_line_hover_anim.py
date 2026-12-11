import re

with open('f:/Wallnfloor/project/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update red line divs with class wf-cat-red-line
old_red_line = '<div style="width:48px; height:3px; background:var(--wf-red, #C4141B); margin:0.4rem 0 0.5rem;"></div>'
new_red_line = '<div class="wf-cat-red-line" style="width:48px; height:3px; background:var(--wf-red, #C4141B); margin:0.4rem 0 0.5rem; transition:width 0.45s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.35s ease, box-shadow 0.35s ease;"></div>'

content = content.replace(old_red_line, new_red_line)

# 2. Add CSS rules to helmet style tag
red_line_css = '''
/* Category Red Line Hover Expand Animation */
.wf-cat-red-line {
  width: 48px;
  height: 3px;
  background: var(--wf-red, #C4141B);
  margin: 0.4rem 0 0.5rem;
  transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.35s ease, box-shadow 0.35s ease !important;
}

.wf-cat-title:hover + .wf-cat-red-line,
.wf-cat-content:hover .wf-cat-red-line,
.wf-cat-section:hover .wf-cat-red-line {
  width: 160px !important;
  background: #E50914 !important;
  box-shadow: 0 0 12px rgba(229, 9, 20, 0.7) !important;
}

.wf-cat-title a {
  transition: color 0.3s ease, letter-spacing 0.3s ease !important;
}
.wf-cat-title a:hover {
  color: #FFFFFF !important;
}
'''

if '.wf-cat-red-line' not in content:
    content = content.replace('</style>\n</helmet>', red_line_css + '\n</style>\n</helmet>')

with open('f:/Wallnfloor/project/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Added red line expand hover animation to category headings in index.html successfully!")
