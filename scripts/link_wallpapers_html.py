import re, os

# 1. Update index.html
with open('f:/Wallnfloor/project/index.html', 'r', encoding='utf-8') as f:
    index_content = f.read()

# Replace any blogUrl reference with wallpapers.html
index_content = index_content.replace('blog-wallpapers-islamabad.html', 'wallpapers.html')

# Update title template in index.html for category heading
old_title_tpl = '''<h2 class="wf-cat-title">
            <sc-if value="{{ cat.hasBlogUrl }}" hint-placeholder-val="{{ false }}">
              <a href="{{ cat.blogUrl }}" style="color:inherit; text-decoration:none;">{{ cat.title }}</a>
              <a href="{{ cat.blogUrl }}" class="wf-title-guide-link" style="font-size:0.6rem; font-weight:700; text-transform:uppercase; letter-spacing:0.1em; color:var(--accent-gold); background:rgba(212,163,74,0.18); border:1px solid rgba(212,163,74,0.4); padding:0.25rem 0.65rem; border-radius:4px; margin-left:0.6rem; vertical-align:middle; text-decoration:none; display:inline-flex; align-items:center; gap:0.2rem;" title="Wallpapers Guide & Prices Islamabad">Guide &amp; Prices &#x2192;</a>
            </sc-if>
            <sc-if value="{{ !cat.hasBlogUrl }}" hint-placeholder-val="{{ true }}">
              {{ cat.title }}
            </sc-if>
          </h2>'''

new_title_tpl = '''<h2 class="wf-cat-title">
            <sc-if value="{{ cat.hasBlogUrl }}" hint-placeholder-val="{{ false }}">
              <a href="{{ cat.blogUrl }}" style="color:inherit; text-decoration:none;">{{ cat.title }}</a>
            </sc-if>
            <sc-if value="{{ !cat.hasBlogUrl }}" hint-placeholder-val="{{ true }}">
              {{ cat.title }}
            </sc-if>
          </h2>'''

index_content = index_content.replace(old_title_tpl, new_title_tpl)

with open('f:/Wallnfloor/project/index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)

print("Updated index.html links to wallpapers.html!")

# 2. Delete blog-wallpapers-islamabad.html if exists
blog_temp_path = 'f:/Wallnfloor/project/blog-wallpapers-islamabad.html'
if os.path.exists(blog_temp_path):
    # Overwrite blog-wallpapers-islamabad.html with a simple redirect or page
    with open(blog_temp_path, 'w', encoding='utf-8') as f:
        f.write('<!DOCTYPE html><html><head><meta http-equiv="refresh" content="0; url=wallpapers.html" /><title>Redirecting...</title></head><body><script>window.location.href="wallpapers.html";</script></body></html>')
    print("Redirected blog-wallpapers-islamabad.html to wallpapers.html!")

