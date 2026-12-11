import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update style tag to forcefully override p max-width from base.css
if 'p { max-width: 980px !important; }' not in content:
    content = content.replace('</style>\n</helmet>', '\n/* Force override base.css p max-width */\np {\n    max-width: 980px !important;\n}\n</style>\n</helmet>')

# 2. Update catalog subtitle paragraph tag with explicit inline !important
old_p_catalog = r'<p style="color:var\(--text-dim\); font-size:1\.02rem; line-height:1\.7; max-width:850px; margin:0 auto; text-align:center;">'
new_p_catalog = '<p style="color:var(--text-dim); font-size:1.05rem; line-height:1.7; font-weight:300; width:100% !important; max-width:980px !important; margin:0 auto 2.5rem !important; text-align:center !important;">'

content = re.sub(old_p_catalog, new_p_catalog, content)

# 3. Also update the Why Choose paragraph with explicit inline !important
old_p_why = r'<p style="color:var\(--text-dim\); font-size:1\.05rem; line-height:1\.75; font-weight:300; max-width:850px; margin:0 auto; text-align:center;">'
new_p_why = '<p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; width:100% !important; max-width:980px !important; margin:0 auto 2.8rem !important; text-align:center !important;">'

content = re.sub(old_p_why, new_p_why, content)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Applied explicit inline !important max-width: 980px to catalog subtitle and intro paragraphs!")
