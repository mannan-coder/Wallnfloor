import glob
import re

def make_back_btn_visible_on_mobile():
    html_files = glob.glob("*.html")
    updated = 0

    old_rule = ".wf-global-back-btn { display: none !important; }"
    
    new_rule = """  .wf-global-back-btn {
    display: flex !important;
    top: 76px !important;
    left: 14px !important;
    width: 36px !important;
    height: 36px !important;
    background: rgba(16, 13, 11, 0.8) !important;
    border: 1px solid rgba(212, 163, 74, 0.5) !important;
    z-index: 9998 !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.4) !important;
  }"""

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if old_rule in content:
            new_content = content.replace(old_rule, new_rule)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1

    print(f"Updated back button mobile CSS rule in {updated} HTML files.")

if __name__ == '__main__':
    make_back_btn_visible_on_mobile()
