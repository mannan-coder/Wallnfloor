import os
import re

project_dir = 'f:/Wallnfloor/project'

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

updated_count = 0

for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    orig_content = content

    # Fix 1: Restore static class on drawer div (revert dynamic {{ drawerClass }})
    content = content.replace(
        'class="{{ drawerClass }}" style="{{ drawerStyle }}"',
        'class="wf-mobile-drawer" style="{{ drawerStyle }}"'
    )

    # Fix 2: Make sure hamburger button has onclick fallback for direct DOM toggle
    # Add onclick="wfToggleMenu(event)" to hamburger buttons that don't have it
    if 'aria-label="Open menu"' in content and 'onclick="wfToggleMenu(event)"' not in content:
        content = content.replace(
            'aria-label="Open menu"',
            'aria-label="Open menu" onclick="wfToggleMenu(event)"'
        )

    # Fix 3: Add onclick="wfCloseMenu(event)" to close buttons that don't have it
    if 'aria-label="Close menu"' in content and 'onclick="wfCloseMenu(event)"' not in content:
        content = content.replace(
            'aria-label="Close menu"',
            'aria-label="Close menu" onclick="wfCloseMenu(event)"'
        )

    if content != orig_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        updated_count += 1

print(f"Fixed drawer in {updated_count} HTML files!")
