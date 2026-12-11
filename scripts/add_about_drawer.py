import os
import glob

directory = r"f:\Wallnfloor\project"
files = glob.glob(os.path.join(directory, "*.dc.html"))

target_str = '<a href="#top" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--text-strong);">Home</a>'
replacement_str = target_str + '\n    <a href="About Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--text-strong);">About</a>'

count = 0
for filepath in files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if target_str in content and 'href="About Us.dc.html" onClick="{{ closeMenu }}"' not in content:
        new_content = content.replace(target_str, replacement_str)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        count += 1

print(f"Updated {count} files with 'About' link in mobile drawer.")
