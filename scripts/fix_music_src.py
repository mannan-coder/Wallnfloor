import glob

old_src = 'src="assets/music.ogg"'
new_src = 'src="assets/the_mountain-design-171609.mp3"'
old_type = 'type="audio/ogg"'
new_type = 'type="audio/mpeg"'

count = 0
for file in glob.glob('*.html'):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if old_src in content:
        content = content.replace(old_src, new_src).replace(old_type, new_type)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f"Updated music source in {count} files.")
