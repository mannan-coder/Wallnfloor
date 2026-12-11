import glob
import re
import os

def fix_turnkey_cta():
    html_files = glob.glob("*.html")
    updated = 0

    old_pattern = r'<div style="text-align:center;\s*padding:clamp\(1\.5rem,\s*5vw,\s*3rem\);\s*background:rgba\(212,163,74,0\.05\);\s*border:1px solid rgba\(212,163,74,0\.15\);\s*border-radius:var\(--radius-lg\);">'
    new_box = '<div style="text-align:center; padding:clamp(1.2rem, 4vw, 2.5rem); background:rgba(212,163,74,0.05); border:1px solid rgba(212,163,74,0.15); border-radius:var(--radius-lg); overflow:hidden; position:relative; box-sizing:border-box;">'

    old_btn_pattern = r'<a href="\{\{ waLinkSpecific \}\}" target="_blank" rel="noopener" class="wf-btn wf-btn--primary"[^>]*>Request a Consultation</a>'
    new_btn = '<a href="{{ waLinkSpecific }}" target="_blank" rel="noopener" class="wf-btn wf-btn--primary" style="padding:0.85rem 1.4rem; font-size:clamp(0.82rem, 3vw, 1.05rem); display:inline-flex; align-items:center; justify-content:center; max-width:100%; box-sizing:border-box; border-radius:6px; text-transform:uppercase; letter-spacing:0.05em; margin-top:0.5rem; white-space:normal; line-height:1.2; text-align:center;">Request a Consultation</a>'

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        new_content = re.sub(old_pattern, new_box, content)
        new_content = re.sub(old_btn_pattern, new_btn, new_content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated += 1
            print(f"Updated CTA box and button in {os.path.basename(filepath)}")

    print(f"\nDone! Fixed CTA box responsiveness in {updated} HTML files.")

if __name__ == '__main__':
    fix_turnkey_cta()
