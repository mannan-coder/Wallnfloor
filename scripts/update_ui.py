import glob

# Task 1: Fix heading size in index.html
with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('font-size:clamp(1.1rem, 0.5rem + 3.5vw, 3rem);', 'font-size:clamp(1.1rem, 0.5rem + 2.5vw, 2.3rem);')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

# Task 2: Add favicon to all HTML files
favicon_tag = '\n<link rel="icon" type="image/png" href="assets/mark-dark.png">'
count = 0
for file in glob.glob('*.html'):
    with open(file, 'r', encoding='utf-8') as f:
        html = f.read()
        
    if 'rel="icon"' not in html:
        html = html.replace('</title>', f'</title>{favicon_tag}')
        with open(file, 'w', encoding='utf-8') as f:
            f.write(html)
        count += 1

print(f"Added favicon to {count} files.")
