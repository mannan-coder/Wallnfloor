import glob
import re

files = glob.glob('*.html')
count = 0

for f in files:
    with open(f, 'r', encoding='utf8') as file:
        content = file.read()
    
    pattern = r'<p style="margin-bottom:2rem;">(Contact our design experts today to view our full catalog of .*? and get a free consultation\.)</p>'
    
    if re.search(pattern, content):
        new_content = re.sub(
            pattern,
            r'<p style="max-width:60ch; margin:0 auto 2rem; line-height:1.6;">\1</p>',
            content
        )
        with open(f, 'w', encoding='utf8') as file:
            file.write(new_content)
        count += 1

print(f"Updated {count} files.")
