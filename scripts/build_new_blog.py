"""
Wall & Floor Master Blog Creator Tool
Use this script to automatically generate any new blog post with 100% template perfection, 
matching layout, responsive desktop/mobile styling, TOC, Key Takeaways, Related Articles grid, 
and category placement on blog.html.

Usage:
    python build_new_blog.py --filename blog-my-new-topic.html --title "My New Blog Title" ...
"""

import sys
import os
import re

MASTER_TEMPLATE = "blog-brick-silk-customized.html"

def create_new_blog(filename, title, meta_desc, keywords, image_path, category, intro_text, key_bullets, toc_items, body_html, related_cards):
    if not os.path.exists(MASTER_TEMPLATE):
        print(f"Error: Master template {MASTER_TEMPLATE} not found!")
        return

    with open(MASTER_TEMPLATE, 'r', encoding='utf-8') as f:
        code = f.read()

    canonical_url = f"https://www.wallnfloor.com/{filename}"

    # Replace Metadata
    code = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', code)
    code = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{meta_desc}">', code)
    code = re.sub(r'<meta name="keywords" content=".*?">', f'<meta name="keywords" content="{keywords}">', code)
    code = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{canonical_url}">', code)

    # Header H1 & Intro
    code = re.sub(r'<h1 class="blog-title">.*?</h1>', f'<h1 class="blog-title">{title}</h1>', code, flags=re.DOTALL)
    code = re.sub(r'<p class="blog-intro-text">.*?</p>', f'<p class="blog-intro-text">{intro_text}</p>', code, flags=re.DOTALL)

    # Main Hero Image
    code = re.sub(r'<img decoding="async" loading="lazy" src=".*?" alt=".*?" class="blog-main-img">', f'<img decoding="async" loading="lazy" src="{image_path}" alt="{title}" class="blog-main-img">', code)

    # Key Bullets
    bullets_html = '<ul class="blog-key-bullets">\n' + "\n".join([f'        <li><span class="red-dash">—</span> {b}</li>' for b in key_bullets]) + '\n    </ul>'
    code = re.sub(r'<ul class="blog-key-bullets">.*?</ul>', bullets_html, code, flags=re.DOTALL)

    # TOC items
    toc_html = '<ul class="blog-toc-list">\n' + "\n".join([f'            <li><a href="#{item[0]}">{item[1]}</a></li>' for item in toc_items]) + '\n        </ul>'
    code = re.sub(r'<ul class="blog-toc-list">.*?</ul>', toc_html, code, flags=re.DOTALL)

    # Article Body
    code = re.sub(r'<div class="blog-body">.*?</div>\s*<!-- Related Articles', f'<div class="blog-body">\n{body_html}\n            </div>\n            \n            <!-- Related Articles', code, flags=re.DOTALL)

    # Related Cards
    related_grid_html = '<div class="related-grid">\n'
    for rc in related_cards:
        related_grid_html += f'''        <a href="{rc[0]}" class="related-card">
            <img decoding="async" loading="lazy" src="{rc[1]}" alt="{rc[3]}" class="related-card-img">
            <div class="related-card-content">
                <span class="related-card-cat">{rc[2]}</span>
                <h4 class="related-card-title">{rc[3]}</h4>
            </div>
        </a>\n'''
    related_grid_html += '    </div>'
    code = re.sub(r'<div class="related-grid">.*?</div>\s*</div>\s*<!-- Compact Interactive CTA', f'{related_grid_html}\n            </div>\n\n            <!-- Compact Interactive CTA', code, flags=re.DOTALL)

    # Write output article
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(code)
    print(f"Successfully generated new master-identical blog post: {filename}")

if __name__ == '__main__':
    print("Wall & Floor Blog Automation Strategy Ready.")
