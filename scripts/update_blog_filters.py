import re

def main():
    filepath = 'blog.html'
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    original = content
    
    # We need to replace the blogCategoryFilters div
    new_filters = """<div style="display: flex; justify-content: center; flex-wrap: wrap; gap: 1rem; margin-top: 2.5rem;" id="blogCategoryFilters">
                <button class="wf-btn wf-btn--gold" data-filter="all" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; cursor:pointer;">All Categories</button>
                <button class="wf-btn wf-btn--outline" data-filter="Wall Panels" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Wall Panels</button>
                <button class="wf-btn wf-btn--outline" data-filter="Wallpapers" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Wallpapers</button>
                <button class="wf-btn wf-btn--outline" data-filter="Flooring" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Flooring</button>
                <button class="wf-btn wf-btn--outline" data-filter="Curtains" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Curtains</button>
                <button class="wf-btn wf-btn--outline" data-filter="Blinds" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Blinds</button>
                <button class="wf-btn wf-btn--outline" data-filter="Ceiling" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Ceiling</button>
                <button class="wf-btn wf-btn--outline" data-filter="Wall Moulding" style="padding: 0.6rem 1.2rem; font-size: 0.8rem; color: var(--text-strong); border-color: var(--border-strong); cursor:pointer;">Wall Moulding</button>
            </div>"""
            
    content = re.sub(r'<div[^>]*id="blogCategoryFilters"[^>]*>.*?</div>', new_filters, content, flags=re.DOTALL)
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Updated blog.html filters.")
    else:
        print("Failed to find blogCategoryFilters block.")

if __name__ == '__main__':
    main()
