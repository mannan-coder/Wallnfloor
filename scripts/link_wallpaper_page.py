import re

# 1. Update index.html
with open('f:/Wallnfloor/project/index.html', 'r', encoding='utf-8') as f:
    index_content = f.read()

# Add blogUrl property to categories mapping
old_categories_map = "heroLabel: HERO_LABELS[cat.id] || cat.title,"
new_categories_map = "heroLabel: HERO_LABELS[cat.id] || cat.title,\n      blogUrl: cat.id === 'wallpapers' ? 'blog-wallpapers-islamabad.html' : null,\n      hasBlogUrl: cat.id === 'wallpapers',"

if old_categories_map in index_content and "blogUrl:" not in index_content:
    index_content = index_content.replace(old_categories_map, new_categories_map)

# Replace title rendering in template
old_title_template = '<h2 class="wf-cat-title">{{ cat.title }}</h2>'
new_title_template = '''<h2 class="wf-cat-title">
            <sc-if value="{{ cat.hasBlogUrl }}" hint-placeholder-val="{{ false }}">
              <a href="{{ cat.blogUrl }}" style="color:inherit; text-decoration:none;">{{ cat.title }}</a>
              <a href="{{ cat.blogUrl }}" class="wf-title-guide-link" style="font-size:0.6rem; font-weight:700; text-transform:uppercase; letter-spacing:0.1em; color:var(--accent-gold); background:rgba(212,163,74,0.18); border:1px solid rgba(212,163,74,0.4); padding:0.25rem 0.65rem; border-radius:4px; margin-left:0.6rem; vertical-align:middle; text-decoration:none; display:inline-flex; align-items:center; gap:0.2rem;" title="Wallpapers Guide & Prices Islamabad">Guide &amp; Prices &#x2192;</a>
            </sc-if>
            <sc-if value="{{ !cat.hasBlogUrl }}" hint-placeholder-val="{{ true }}">
              {{ cat.title }}
            </sc-if>
          </h2>'''

index_content = index_content.replace(old_title_template, new_title_template)

with open('f:/Wallnfloor/project/index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)
print("index.html updated successfully!")


# 2. Update blog.html to include blog-wallpapers-islamabad.html card under cat-Wallpapers
with open('f:/Wallnfloor/project/blog.html', 'r', encoding='utf-8') as f:
    blog_content = f.read()

wallpaper_card_html = '''<a href="blog-wallpapers-islamabad.html" class="blog-post-card" data-category="Wallpapers">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/wallpaper_blog.webp" alt="Best Wallpapers in Islamabad & Rawalpindi 2026" width="1024" height="1024">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Wallpapers</span>
            <h2><span>Best Wallpapers in Islamabad &amp; Rawalpindi: 2026 Buying Guide, Types &amp; Prices</span></h2>
            <p>Explore 14 wallpaper types, PKR prices per roll, climate moisture protection &amp; expert installation.</p>
          </div>
        </a>\n'''

if 'blog-wallpapers-islamabad.html' not in blog_content:
    old_grid_start = '<div class="blog-category-section" id="cat-Wallpapers" data-section-category="Wallpapers">\n                <h2>Wallpapers</h2>\n                <div class="blog-cards-grid">'
    new_grid_start = old_grid_start + '\n' + wallpaper_card_html
    blog_content = blog_content.replace(old_grid_start, new_grid_start)

    with open('f:/Wallnfloor/project/blog.html', 'w', encoding='utf-8') as f:
        f.write(blog_content)
    print("blog.html updated successfully!")

