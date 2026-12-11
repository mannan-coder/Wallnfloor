import os

directory = r"f:\Wallnfloor\project"
old_nav = '<a href="Contact Us.dc.html" style="font-size:0.7rem; letter-spacing:0.05em; text-transform:uppercase; color:var(--accent-gold); white-space:nowrap; flex:none;">Contact Us</a>'
new_nav = '<a href="Contact Us.dc.html" style="font-size:0.7rem; letter-spacing:0.05em; text-transform:uppercase; color:var(--text-dim); white-space:nowrap; flex:none;" style-hover="color:var(--accent-gold);">Contact Us</a>'

old_mobile = '<a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--accent-gold);">Contact Us</a>'
new_mobile = '<a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--text-strong);">Contact Us</a>'

count = 0
for filename in os.listdir(directory):
    if filename.endswith(".dc.html") and filename not in ["Contact Us.dc.html", "About Us.dc.html", "Wall & Floor Website.dc.html", "Privacy Policy.dc.html", "Terms & Conditions.dc.html"]:
        filepath = os.path.join(directory, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        updated = content.replace(old_nav, new_nav).replace(old_mobile, new_mobile)
        
        if updated != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(updated)
            count += 1
            print(f"Updated {filename}")

print(f"Total updated: {count}")
