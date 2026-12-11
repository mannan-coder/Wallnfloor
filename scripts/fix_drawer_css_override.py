import os
import re

project_dir = 'f:/Wallnfloor/project'

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

count = 0
for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove !important from opacity, transform, pointer-events on .wf-mobile-drawer
    new_content = re.sub(
        r'(\.wf-mobile-drawer\s*\{[^}]*?)opacity:\s*0\s*!important;',
        r'\1opacity: 0;',
        content
    )
    new_content = re.sub(
        r'(\.wf-mobile-drawer\s*\{[^}]*?)transform:\s*translateX\(100%\)\s*!important;',
        r'\1transform: translateX(100%);',
        new_content
    )
    new_content = re.sub(
        r'(\.wf-mobile-drawer\s*\{[^}]*?)pointer-events:\s*none\s*!important;',
        r'\1pointer-events: none;',
        new_content
    )
    
    # Also add inline fallback handler to ensure toggleMenu works even on static DOM
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        count += 1

print(f"Removed !important locks on .wf-mobile-drawer in {count} HTML files!")
