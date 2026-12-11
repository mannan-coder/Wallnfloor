import glob
import re

new_facebook = "https://www.facebook.com/wallnfloor16/"
new_instagram = "https://www.instagram.com/wallnfloor_lnterior/"

def update_footers():
    html_files = glob.glob("*.html")
    updated_count = 0

    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content
        
        # 1. Add Blog link to footer if not already in company links
        # Search for company footer links section
        if '<a href="blog.html"' not in content:
            content = content.replace(
                '<a href="privacy-policy.html"',
                '<a href="blog.html" style="color:var(--text-dim); font-size:0.82rem;">Blog</a>\n            <a href="privacy-policy.html"'
            )

        # 2. Add or update social links section in footer
        social_block = f'''        <div>
          <h4 style="font-family:var(--font-serif); font-size:0.66rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); margin:0 0 0.7rem;">Follow Us</h4>
          <div style="display:flex; gap:0.8rem; align-items:center;">
            <a href="{new_facebook}" target="_blank" rel="noopener" aria-label="Facebook" style="color:var(--text-dim); font-size:0.82rem; display:inline-flex; align-items:center; gap:0.4rem; text-decoration:none;">
              <svg width="15" height="15" fill="currentColor" viewBox="0 0 24 24"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg> Facebook
            </a>
            <a href="{new_instagram}" target="_blank" rel="noopener" aria-label="Instagram" style="color:var(--text-dim); font-size:0.82rem; display:inline-flex; align-items:center; gap:0.4rem; text-decoration:none;">
              <svg width="15" height="15" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/></svg> Instagram
            </a>
          </div>
        </div>'''

        # Check if footer contains Follow Us section, if not add it inside footer grid
        if 'Follow Us' not in content and '<footer' in content:
            # Inject before closing </div> of footer row
            content = content.replace('</div>\n      </div>\n      <div style="padding-top:1rem; border-top:1px solid var(--border);', f'{social_block}\n      </div>\n      </div>\n      <div style="padding-top:1rem; border-top:1px solid var(--border);')
        elif 'Follow Us' in content:
            # Replace existing social links if any
            content = re.sub(
                r'href="https://www\.facebook\.com/[^"]*"',
                f'href="{new_facebook}"',
                content
            )
            content = re.sub(
                r'href="https://www\.instagram\.com/[^"]*"',
                f'href="{new_instagram}"',
                content
            )

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            updated_count += 1

    print(f"Updated footer in {updated_count} files.")

if __name__ == "__main__":
    update_footers()
