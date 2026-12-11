import os
import re

project_dir = 'f:/Wallnfloor/project'

react_scripts = '''<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>'''

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

count = 0
for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if react is already injected
    if 'react.production.min.js' not in content:
        # Inject before support.js
        if 'support.js' in content:
            content = re.sub(
                r'(<script[^>]*src=["\']\./?support\.js[^>]*></script>)',
                react_scripts + '\n' + r'\1',
                content,
                count=1
            )
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

print(f"Successfully injected React & ReactDOM scripts into {count} HTML files!")
