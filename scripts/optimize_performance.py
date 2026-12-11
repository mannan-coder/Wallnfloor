import os
import re

project_dir = r"f:\Wallnfloor\project"
html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

bg_music_updated = 0
cat_image_updated = 0

for filename in html_files:
    filepath = os.path.join(project_dir, filename)
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    new_content = content

    # 1. Update audio preload="auto" to preload="none"
    if 'preload="auto"' in new_content and 'bgMusic' in new_content:
        new_content = new_content.replace('preload="auto"', 'preload="none"')
        bg_music_updated += 1

    # 2. Fix 404 src="{{ cat.image }}" in raw template if present
    if 'src="{{ cat.image }}"' in new_content:
        new_content = new_content.replace('src="{{ cat.image }}"', 'src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\'/%3E" data-src="{{ cat.image }}"')
        cat_image_updated += 1

    if 'poster="{{ cat.image }}"' in new_content:
        # Avoid 404 for video poster attribute in unparsed HTML template
        new_content = new_content.replace('poster="{{ cat.image }}"', 'poster="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\'/%3E" data-poster="{{ cat.image }}"')

    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)

print(f"Updated bgMusic preload in {bg_music_updated} files.")
print(f"Updated cat.image template in {cat_image_updated} files.")
