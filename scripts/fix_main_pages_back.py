import glob
import re
import os

# Pages that should NOT have a back button at all (main navigation pages)
NO_BACK_PAGES = {
    'index.html',
    'blog.html', 
    'about-us.html',
    'about-us-print-1dprefs.html',
    'contact-us.html',
    'terms-conditions.html',
    'privacy-policy.html',
}

def fix_back_buttons():
    html_files = glob.glob("*.html")
    removed = 0
    fixed = 0

    for filepath in html_files:
        filename = os.path.basename(filepath)

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'wf-global-back-btn' not in content:
            continue

        new_content = content

        if filename in NO_BACK_PAGES:
            # REMOVE back button entirely from main pages
            new_content = re.sub(
                r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>\s*',
                '',
                new_content,
                flags=re.DOTALL
            )
            # Also remove any orphaned back buttons without the comment
            new_content = re.sub(
                r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>\s*',
                '',
                new_content,
                flags=re.DOTALL
            )
            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                removed += 1
                print(f"REMOVED back button from: {filename}")
        else:
            # For subcategory & blog-post pages: keep the back button but hide on mobile via CSS
            # The CSS hide rule was already added. Nothing else to change here.
            fixed += 1

    print(f"\nDone! Removed back buttons from {removed} main pages. {fixed} subcategory/blog pages unchanged (mobile hide CSS already applied).")

if __name__ == '__main__':
    fix_back_buttons()
