import glob

def fix_mobile_back_zindex():
    html_files = glob.glob("*.html")
    updated = 0

    old_rule = "z-index: 9998 !important;"
    new_rule = "z-index: 10001 !important;\n    top: 95px !important;\n    left: 16px !important;"

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if old_rule in content:
            new_content = content.replace(old_rule, new_rule)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1

    print(f"Updated mobile back button z-index and top position in {updated} HTML files.")

if __name__ == '__main__':
    fix_mobile_back_zindex()
