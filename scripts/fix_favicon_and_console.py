import glob
import re
import shutil
import os

def fix_favicon():
    # Copy assets/mark-dark.png to favicon.ico if favicon.ico doesn't exist
    src = "assets/mark-dark.png"
    dst = "favicon.ico"
    if os.path.exists(src):
        shutil.copy(src, dst)
        print("Copied favicon.ico to root.")

    html_files = glob.glob("*.html")
    count = 0
    favicon_tag = '<link rel="icon" type="image/png" href="assets/mark-dark.png">\n<link rel="shortcut icon" href="favicon.ico">'
    
    tap_css = '''  /* Native Mobile Tap Highlight */
  .blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn {
    -webkit-tap-highlight-color: rgba(212, 163, 74, 0.4) !important;
  }'''

    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Inject favicon link if missing
        if 'rel="icon"' not in content and 'rel="shortcut icon"' not in content:
            if '<head>' in content:
                content = content.replace('<head>', f'<head>\n{favicon_tag}')
        
        # Inject tap_css if missing
        if '-webkit-tap-highlight-color' not in content:
            if '</style>' in content:
                content = content.replace('</style>', f'\n{tap_css}\n</style>', 1)

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Added favicon tags and tap highlight CSS to {count} HTML files.")

if __name__ == '__main__':
    fix_favicon()
