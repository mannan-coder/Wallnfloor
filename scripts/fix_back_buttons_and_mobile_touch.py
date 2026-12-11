import glob
import re
import os

mobile_touch_script_and_css = '''  /* Universal Mobile Touch Animation System */
  .blog-post-card:hover .blog-card-content h2 span,
  .blog-post-card:active .blog-card-content h2 span,
  .blog-post-card.touch-active .blog-card-content h2 span {
    background-size: 100% 2px !important;
  }

  .blog-post-card:hover .blog-card-img-wrapper img,
  .blog-post-card:active .blog-card-img-wrapper img,
  .blog-post-card.touch-active .blog-card-img-wrapper img {
    transform: scale(1.08) !important;
  }

  .blog-post-card:hover,
  .blog-post-card:active,
  .blog-post-card.touch-active {
    transform: translateY(-4px) !important;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4) !important;
    border-color: rgba(212, 163, 74, 0.4) !important;
  }

  @media (hover: none) {
    .blog-post-card:active .blog-card-content h2 span,
    .blog-post-card.touch-active .blog-card-content h2 span {
      background-size: 100% 2px !important;
    }
    .blog-post-card:active .blog-card-img-wrapper img,
    .blog-post-card.touch-active .blog-card-img-wrapper img {
      transform: scale(1.08) !important;
    }
  }'''

js_touch_listener = '''<script>
  (function() {
    if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {
      document.addEventListener('touchstart', function(e) {
        var card = e.target.closest('.blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn');
        if (card) { card.classList.add('touch-active'); }
      }, { passive: true });
      document.addEventListener('touchend', function(e) {
        var card = e.target.closest('.blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn');
        if (card) { setTimeout(function() { card.classList.remove('touch-active'); }, 400); }
      }, { passive: true });
    }
  })();
</script>'''

def main():
    html_files = glob.glob("*.html")
    count_back = 0
    count_touch = 0

    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content

        # 1. FIX BACK BUTTONS
        # Is this a blog post page? (Starts with 'blog-' or contains <article> or is a blog post template)
        is_blog_post = (filepath.startswith("blog-") and filepath != "blog.html") or ("blog-post" in content and filepath != "blog.html")
        
        target_url = "blog.html" if is_blog_post else "index.html"
        target_aria = "Go Back to All Blogs" if is_blog_post else "Go Back to Main Page"

        # Replace any back button link (class="wf-global-back-btn")
        def replace_back(match):
            block = match.group(0)
            block = re.sub(r'href="[^"]*"', f'href="{target_url}"', block)
            block = re.sub(r'aria-label="[^"]*"', f'aria-label="{target_aria}"', block)
            return block

        content = re.sub(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', replace_back, content, flags=re.DOTALL)

        # 2. INJECT TOUCH CSS & JS
        if 'Universal Mobile Touch Animation System' not in content:
            if '</style>' in content:
                content = content.replace('</style>', f'\n{mobile_touch_script_and_css}\n</style>', 1)
        
        if 'touch-active' not in content and '</body>' in content:
            content = content.replace('</body>', f'{js_touch_listener}\n</body>')

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            if is_blog_post:
                count_back += 1
            count_touch += 1

    print(f"Fixed back buttons for {count_back} blog post pages to link to blog.html.")
    print(f"Injected touch animation listener into {count_touch} HTML files.")

if __name__ == '__main__':
    main()
