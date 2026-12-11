import glob
import re
import os

def fix_positions():
    html_files = glob.glob("*.html")
    updated_files = 0

    # New style for music toggle: Bottom Left floating (symmetric with WhatsApp on bottom right)
    music_style = 'style="position:fixed; bottom:1.6rem; left:1.6rem; z-index:45; display:inline-flex; align-items:center; justify-content:center; width:3.4rem; height:3.4rem; border-radius:50%; border:1px solid rgba(212,163,74,0.5); background:rgba(16,13,11,0.75); color:var(--accent-gold); cursor:pointer; backdrop-filter:blur(8px); box-shadow:0 4px 16px rgba(0,0,0,0.4);"'
    
    # New style for back button: Clean Top Left (left: 20px) under header, avoiding overlap
    back_style = 'style="position:fixed; top:84px; left:20px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;"'

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        new_content = content

        # 1. Update bgMusicToggle style
        if 'id="bgMusicToggle"' in new_content:
            pattern_music = r'<button\s+[^>]*id="bgMusicToggle"[^>]*>'
            def replace_music(match):
                tag = match.group(0)
                if 'style=' in tag:
                    tag = re.sub(r'style="[^"]*"', music_style, tag)
                else:
                    tag = tag.replace('id="bgMusicToggle"', f'id="bgMusicToggle" {music_style}')
                return tag
            new_content = re.sub(pattern_music, replace_music, new_content)

        # 2. Update wf-global-back-btn style
        if 'class="wf-global-back-btn"' in new_content:
            pattern_back = r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>'
            def replace_back(match):
                tag = match.group(0)
                if 'style=' in tag:
                    tag = re.sub(r'style="[^"]*"', back_style, tag)
                else:
                    tag = tag.replace('class="wf-global-back-btn"', f'class="wf-global-back-btn" {back_style}')
                return tag
            new_content = re.sub(pattern_back, replace_back, new_content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated_files += 1

    print(f"Done! Updated positions in {updated_files} HTML files.")

if __name__ == '__main__':
    fix_positions()
