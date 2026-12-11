import re

def main():
    filepath = 'blog.html'
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    original = content
        
    # 1. Change Our Insights to Our Blog
    content = content.replace('>Our Insights</h1>', '>Our Blog</h1>')
    
    # 2. Inject Category Filters
    p_text = '<p style="font-size: 1.1rem; color: var(--text-dim); line-height: 1.6;">Expert tips on premium interior design, wallpapers, and flooring in Rawalpindi &amp; Islamabad.</p>'
    # also try without amp
    p_text2 = '<p style="font-size: 1.1rem; color: var(--text-dim); line-height: 1.6;">Expert tips on premium interior design, wallpapers, and flooring in Rawalpindi & Islamabad.</p>'
    
    filters_html = """
            <!-- Blog Categories -->
            <div style="display: flex; justify-content: center; flex-wrap: wrap; gap: 1rem; margin-top: 2.5rem;" id="blogCategoryFilters">
                <button class="wf-btn wf-btn--gold" data-filter="all" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; cursor:pointer;">All Categories</button>
                <button class="wf-btn wf-btn--outline" data-filter="Wallpapers" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Wallpapers</button>
                <button class="wf-btn wf-btn--outline" data-filter="Flooring" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Flooring</button>
                <button class="wf-btn wf-btn--outline" data-filter="Interior Design" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Interior Design</button>
            </div>
"""

    if p_text in content:
        content = content.replace(p_text, p_text + filters_html)
    elif p_text2 in content:
        content = content.replace(p_text2, p_text2 + filters_html)
        
    # 3. Add data-category to cards
    content = content.replace('<a href="blog-wallpapers-islamabad.html" class="wf-why-card" style="', '<a href="blog-wallpapers-islamabad.html" class="wf-why-card blog-post-card" data-category="Wallpapers" style="')
    content = content.replace('<a href="blog-flooring-guide.html" class="wf-why-card" style="', '<a href="blog-flooring-guide.html" class="wf-why-card blog-post-card" data-category="Flooring" style="')
    content = content.replace('<a href="blog-interior-trends.html" class="wf-why-card" style="', '<a href="blog-interior-trends.html" class="wf-why-card blog-post-card" data-category="Interior Design" style="')
    
    # 4. Inject JS logic
    js_logic = """
<script>
  document.addEventListener('DOMContentLoaded', () => {
    const filters = document.querySelectorAll('#blogCategoryFilters button');
    const posts = document.querySelectorAll('.blog-post-card');

    filters.forEach(btn => {
      btn.addEventListener('click', () => {
        // Reset all buttons to outline
        filters.forEach(f => {
          f.className = 'wf-btn wf-btn--outline';
          f.style.color = 'var(--text-strong)';
          f.style.borderColor = 'var(--border-strong)';
        });
        // Set clicked button to gold
        btn.className = 'wf-btn wf-btn--gold';
        btn.style.color = '';
        btn.style.borderColor = '';

        const filterValue = btn.getAttribute('data-filter');

        posts.forEach(post => {
          if (filterValue === 'all' || post.getAttribute('data-category') === filterValue) {
            post.style.display = 'block';
          } else {
            post.style.display = 'none';
          }
        });
      });
    });
  });
</script>
</body>"""
    
    content = content.replace('</body>', js_logic)
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Successfully updated blog.html")
    else:
        print("No changes made. Check replacement strings.")

if __name__ == '__main__':
    main()
