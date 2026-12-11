import os
import re

project_dir = 'f:/Wallnfloor/project'

local_react_tags = '''<script src="assets/js/react.production.min.js"></script>
<script src="assets/js/react-dom.production.min.js"></script>'''

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

count = 0
for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace unpkg CDN tags or inject local react tags before support.js
    if 'https://unpkg.com/react@18/umd/react.production.min.js' in content:
        content = content.replace(
            '<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>\n<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>',
            local_react_tags
        )
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1
    elif 'assets/js/react.production.min.js' not in content:
        if 'support.js' in content:
            content = re.sub(
                r'(<script[^>]*src=["\']\./?support\.js[^>]*></script>)',
                local_react_tags + '\n' + r'\1',
                content,
                count=1
            )
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

print(f"Updated local React script tags in {count} HTML files!")
