import re

def main():
    filepath = 'blog.html'
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Extract all blog post cards
    cards = re.findall(r'<a href="[^"]+".*?class="wf-why-card blog-post-card".*?</a>', html, re.DOTALL)
    
    if not cards:
        print("No cards found.")
        return
        
    # Group cards by category
    categories = {}
    for card in cards:
        match = re.search(r'data-category="([^"]+)"', card)
        if match:
            cat = match.group(1)
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(card)
            
    # Build new HTML sections
    sections_html = ""
    # Ensure a specific order or just iterate
    order = ["Wall Panels", "Wallpapers", "Flooring", "Curtains", "Blinds", "Ceiling", "Wall Moulding"]
    for cat in order:
        if cat in categories:
            sections_html += f"""
            <div class="blog-category-section" data-section-category="{cat}" style="margin-bottom: 5rem;">
                <h2 style="font-family: var(--font-display); font-size: 2.2rem; color: var(--accent-gold); margin-bottom: 2rem; padding-bottom: 0.5rem; border-bottom: 1px solid rgba(212,163,74,0.3);">{cat}</h2>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">
                    {''.join(categories[cat])}
                </div>
            </div>
            """

    # Replace the old grid.
    # The old grid starts right after the filter buttons div.
    # We can match everything from <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">
    # down to the end of the section (</div> </div> </section>)
    
    grid_start = html.find('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">')
    section_end = html.find('</section>', grid_start)
    
    if grid_start != -1 and section_end != -1:
        # We need to preserve the ending </div> </div> which closes the container.
        # Actually the structure was:
        # <div style="max-width: var(--max-w); margin: 0 auto; width: 100%; padding: 0 1rem; position:relative; z-index:2;">
        #   ... filters ...
        #   <div style="display: grid...
        #       ... cards ...
        #   </div>
        # </div>
        # </section>
        
        # So we replace from grid_start to just before the closing </div> of the container.
        # A safer way:
        old_grid_pattern = re.compile(r'<div style="display: grid; grid-template-columns: repeat\(auto-fit, minmax\(320px, 1fr\)\); gap: 2\.5rem;">.*?</div>(?=\s*</div>\s*</section>)', re.DOTALL)
        
        new_html = old_grid_pattern.sub(sections_html.replace('\\', '\\\\'), html, count=1)
        
        # Update the JS
        old_js = """const posts = document.querySelectorAll('.blog-post-card');"""
        new_js = """const sections = document.querySelectorAll('.blog-category-section');"""
        
        old_js2 = """posts.forEach(post => {
          if (filterValue === 'all' || post.getAttribute('data-category') === filterValue) {
            post.style.display = 'block';
          } else {
            post.style.display = 'none';
          }
        });"""
        
        new_js2 = """sections.forEach(sec => {
          if (filterValue === 'all' || sec.getAttribute('data-section-category') === filterValue) {
            sec.style.display = 'block';
          } else {
            sec.style.display = 'none';
          }
        });"""
        
        new_html = new_html.replace(old_js, new_js)
        new_html = new_html.replace(old_js2, new_js2)
        
        if new_html != html:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_html)
            print("Successfully grouped blog posts by category!")
        else:
            print("No changes made. Pattern might not have matched.")
    else:
        print("Could not find grid start or section end.")

if __name__ == '__main__':
    main()
