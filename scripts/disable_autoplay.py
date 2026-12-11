import glob

old_audio = '<audio id="bgMusic" autoplay loop preload="auto">'
new_audio = '<audio id="bgMusic" loop preload="auto">'

count = 0
for file in glob.glob('*.html'):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if old_audio in content:
        content = content.replace(old_audio, new_audio)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f"Removed autoplay in {count} files to fix background videos.")
