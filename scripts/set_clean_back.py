import glob
import re

def set_clean_back_button():
    html_files = glob.glob("*.html")
    updated = 0

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'class="wf-global-back-btn"' not in content:
            continue

        # Replace left: 74px; or left:74px; with left: 20px;
        new_content = re.sub(r'left:\s*74px;', 'left: 20px;', content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1

    print(f"Updated back button left position in {updated} files.")

if __name__ == '__main__':
    set_clean_back_button()
