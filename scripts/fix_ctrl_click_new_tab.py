import re
import os

def fix_ctrl_click():
    pattern = r'(link\.addEventListener\(\s*[\'"]click[\'"]\s*,\s*\(\s*e\s*\)\s*=>\s*\{)'
    replacement = r'\1\n        if (e.ctrlKey || e.metaKey || e.shiftKey || e.button === 1) return;'

    count = 0
    for root, dirs, files in os.walk('.'):
        for fname in files:
            if fname.endswith('.html'):
                fpath = os.path.join(root, fname)
                with open(fpath, 'r', encoding='utf-8') as f:
                    content = f.read()

                if 'link.addEventListener(\'click\'' in content or 'link.addEventListener("click"' in content:
                    # Check if fix already applied
                    if 'if (e.ctrlKey || e.metaKey || e.shiftKey || e.button === 1) return;' not in content:
                        new_content = re.sub(pattern, replacement, content)
                        with open(fpath, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        count += 1
                        print(f"Fixed Ctrl+Click new tab logic in {fpath}")

    print(f"Total HTML files fixed: {count}")

if __name__ == '__main__':
    fix_ctrl_click()
