import os

project_dir = 'f:/Wallnfloor/project'

replacements = {
    'blog-best-interior-designer-islamabad-rawalpindi.html': [('turnkey-interior.html', 'turnkey-interior-works.html')],
    'blog-commercial-office-interior-fitouts.html': [('curtains.html', 'motorized-curtains.html')],
    'blog-hotel-bedroom-curtains.html': [('curtains.html', 'motorized-curtains.html')],
    'blog-smart-motorized-curtains-home-automation.html': [('curtains.html', 'motorized-curtains.html')],
    'blog-voice-app-curtains.html': [('curtains.html', 'motorized-curtains.html')]
}

for filename, link_pairs in replacements.items():
    filepath = os.path.join(project_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        for old_link, new_link in link_pairs:
            content = content.replace(f'"{old_link}"', f'"{new_link}"')
            content = content.replace(f"'{old_link}'", f"'{new_link}'")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

print("Fixed all 5 broken links!")
