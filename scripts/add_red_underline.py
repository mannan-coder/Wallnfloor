import os

directory = r"f:\Wallnfloor\project"
old_css = 'a:hover { color: var(--text-strong); }'
new_css = 'a:hover { color: var(--text-strong); }\n    .header-nav-desktop a:hover { text-decoration: underline; text-decoration-color: #ff3b3b; text-underline-offset: 6px; text-decoration-thickness: 2px; }'

count = 0
for filename in os.listdir(directory):
    if filename.endswith(".dc.html"):
        filepath = os.path.join(directory, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        updated = content.replace(old_css, new_css)
        
        if updated != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(updated)
            count += 1
            print(f"Updated {filename}")

print(f"Total updated: {count}")
