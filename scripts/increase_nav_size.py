import os

directory = r"f:\Wallnfloor\project"
old_nav_style = 'font-size:0.7rem; letter-spacing:0.05em; text-transform:uppercase;'
new_nav_style = 'font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500;'

count = 0
for filename in os.listdir(directory):
    if filename.endswith(".dc.html"):
        filepath = os.path.join(directory, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        updated = content.replace(old_nav_style, new_nav_style)
        
        if updated != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(updated)
            count += 1
            print(f"Updated {filename}")

print(f"Total updated: {count}")
