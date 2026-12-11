import glob
import re
import os

def nuke_red_card_hovers():
    html_files = glob.glob("**/*.html", recursive=True) + glob.glob("**/*.css", recursive=True) + glob.glob("**/*.py", recursive=True)
    count = 0

    for filepath in html_files:
        if not os.path.isfile(filepath):
            continue
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            new_content = content
            
            # Replace red card box shadow & border color with gold/black
            new_content = re.sub(
                r'rgba\(\s*196\s*,\s*20\s*,\s*27\s*,\s*0?\.[0-9]+\s*\)\s*!important',
                lambda m: 'rgba(0, 0, 0, 0.4) !important' if 'box-shadow' in new_content[max(0, m.start()-40):m.start()] else 'rgba(212, 163, 74, 0.4) !important',
                new_content
            )

            # Direct string replacement for exact patterns
            new_content = new_content.replace(
                'box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4) !important;',
                'box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4) !important;'
            )
            new_content = new_content.replace(
                'border-color: rgba(212, 163, 74, 0.4) !important;',
                'border-color: rgba(212, 163, 74, 0.4) !important;'
            )
            new_content = new_content.replace(
                'box-shadow: 0 16px 32px rgba(0, 0, 0, 0.4) !important;',
                'box-shadow: 0 16px 32px rgba(0, 0, 0, 0.4) !important;'
            )
            new_content = new_content.replace(
                'border-color: rgba(212, 163, 74, 0.4) !important;',
                'border-color: rgba(212, 163, 74, 0.4) !important;'
            )
            new_content = new_content.replace(
                'border-color: rgba(212, 163, 74, 0.4) !important;',
                'border-color: rgba(212, 163, 74, 0.4) !important;'
            )
            new_content = new_content.replace(
                'border-color: rgba(212, 163, 74, 0.4) !important;',
                'border-color: rgba(212, 163, 74, 0.4) !important;'
            )

            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                count += 1

        except Exception as e:
            pass

    print(f"Permanently nuked red card hover borders & shadows across {count} files.")

if __name__ == '__main__':
    nuke_red_card_hovers()
