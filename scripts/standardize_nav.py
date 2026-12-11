import os

directory = r"f:\Wallnfloor\project"

nav_without_class = '<nav style="display:flex; align-items:center; gap:1.4rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;">'
nav_with_class = '<nav style="display:flex; align-items:center; gap:1.4rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">'

old_css = 'a:hover { color: var(--text-strong); }'
new_css = 'a:hover { color: var(--text-strong); }\n    .header-nav-desktop a:hover { text-decoration: underline; text-decoration-color: #ff3b3b; text-underline-offset: 6px; text-decoration-thickness: 2px; }'

old_size = 'font-size:0.7rem; letter-spacing:0.05em; text-transform:uppercase;'
new_size = 'font-size:0.85rem; letter-spacing:0.08em; text-transform:uppercase; font-weight:500;'

# Special case for Contact Us link in mobile menu, just in case
old_mobile_contact = '<a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--accent-gold);">Contact Us</a>'
new_mobile_contact = '<a href="Contact Us.dc.html" onClick="{{ closeMenu }}" style="font-family:var(--font-display); text-transform:uppercase; letter-spacing:0.08em; font-size:1.6rem; color:var(--text-strong);">Contact Us</a>'


count = 0
for filename in os.listdir(directory):
    if filename.endswith(".dc.html"):
        filepath = os.path.join(directory, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # 1. Add class to nav
        content = content.replace(nav_without_class, nav_with_class)
        
        # 2. Add CSS if missing
        if '.header-nav-desktop a:hover' not in content:
            content = content.replace(old_css, new_css)
            
        # 3. Update text sizes
        content = content.replace(old_size, new_size)
        
        # 4. If this is NOT Contact Us, we ensure Contact Us is not gold in the mobile menu
        if filename != "Contact Us.dc.html":
            content = content.replace(old_mobile_contact, new_mobile_contact)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f"Updated {filename}")

print(f"Total updated: {count}")
