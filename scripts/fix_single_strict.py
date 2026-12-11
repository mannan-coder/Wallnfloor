import glob
import os

def fix_single_back_per_file():
    html_files = glob.glob("*.html")
    fixed_count = 0

    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename in ["index.html", "blog.html"]:
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        new_lines = []
        in_back_btn = False
        back_btn_found = False

        for line in lines:
            if 'class="wf-global-back-btn"' in line or '<!-- Global Back Button -->' in line:
                if not back_btn_found:
                    back_btn_found = True
                    # Target link
                    target = "blog.html" if filename.startswith("blog-") else "index.html"
                    aria = "Go Back to All Blogs" if filename.startswith("blog-") else "Go Back to Main Page"
                    btn_code = f'''<!-- Global Back Button -->
<a href="{target}" aria-label="{aria}" class="wf-global-back-btn" style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;" onmouseover="this.style.transform='scale(1.08)'; this.style.background='#fff';" onmouseout="this.style.transform='scale(1)'; this.style.background='var(--accent-gold)';">
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <line x1="19" y1="12" x2="5" y2="12"></line>
    <polyline points="12 19 5 12 12 5"></polyline>
  </svg>
</a>
'''
                    new_lines.append(btn_code)
                in_back_btn = True
                if '</a>' in line:
                    in_back_btn = False
                continue

            if in_back_btn:
                if '</a>' in line:
                    in_back_btn = False
                continue

            new_lines.append(line)

        new_content = "".join(new_lines)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        fixed_count += 1

    print(f"Fixed single back button strictly across {fixed_count} files.")

if __name__ == '__main__':
    fix_single_back_per_file()
