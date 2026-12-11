import glob
import re

def fix_back_buttons():
    html_files = glob.glob("*.html")
    count_index = 0
    count_blog = 0

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'wf-global-back-btn' not in content:
            continue

        # Determine target page:
        # If it's a blog post page (filename starts with blog- and isn't blog.html), back target is blog.html
        if filepath.startswith("blog-") and filepath != "blog.html":
            target = "blog.html"
            aria = "Go Back to All Blogs"
            count_blog += 1
        else:
            target = "index.html"
            aria = "Go Back to Main Page"
            count_index += 1

        # Replace href, onclick, aria-label, and style in ALL <a ... class="wf-global-back-btn" ...> tags
        pattern = r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>'
        new_style = 'style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;"'
        
        def replace_tag(match):
            tag = match.group(0)
            # Set target href
            if 'href="' in tag:
                tag = re.sub(r'href="[^"]*"', f'href="{target}"', tag)
            else:
                tag = tag.replace('class="wf-global-back-btn"', f'href="{target}" class="wf-global-back-btn"')
            
            # Remove onclick if present
            tag = re.sub(r'\s*onclick="[^"]*"', '', tag)
            
            # Update aria-label
            if 'aria-label=' in tag:
                tag = re.sub(r'aria-label="[^"]*"', f'aria-label="{aria}"', tag)
            else:
                tag = tag.replace('class="wf-global-back-btn"', f'aria-label="{aria}" class="wf-global-back-btn"')

            # Update style
            if 'style=' in tag:
                tag = re.sub(r'style="[^"]*"', new_style, tag)
            else:
                tag = tag.replace('class="wf-global-back-btn"', f'{new_style} class="wf-global-back-btn"')

            return tag

        new_content = re.sub(pattern, replace_tag, content)

        # Check for duplicate back buttons in the same file and keep only one
        matches = list(re.finditer(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', new_content, re.DOTALL))
        if len(matches) > 1:
            # Keep the first back button match, remove subsequent ones
            # Iterate backwards to remove duplicates without altering earlier string indices
            for m in reversed(matches[1:]):
                start, end = m.span()
                # Also remove leading/trailing blank lines if any
                new_content = new_content[:start].rstrip() + "\n" + new_content[end:].lstrip()

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)

    print(f"Updated back buttons: {count_blog} blog posts pointing to blog.html, and {count_index} pages pointing to index.html.")

if __name__ == '__main__':
    fix_back_buttons()

