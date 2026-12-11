import re

def reorder_categories():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update Menu Chips Order: ALL CATEGORIES -> WALLPAPERS -> WALL PANELS -> FLOORING -> CURTAINS -> BLINDS -> CEILING -> MOULDING -> TURNKEY INTERIOR
    new_chips_html = '''                <div class="wf-hero-grid">
                    <a href="#top-of-blog" class="wf-btn wf-btn--gold wf-hero-chip active" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">ALL CATEGORIES</a>
                    <a href="#cat-Wallpapers" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">WALLPAPERS</a>
                    <a href="#cat-Wall-Panels" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">WALL PANELS</a>
                    <a href="#cat-Flooring" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">FLOORING</a>
                    <a href="#cat-Curtains" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">CURTAINS</a>
                    <a href="#cat-Blinds" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">BLINDS</a>
                    <a href="#cat-Ceiling" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">CEILING</a>
                    <a href="#cat-Wall-Moulding" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">MOULDING</a>
                    <a href="#cat-Turnkey-Interior" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">TURNKEY INTERIOR</a>
                </div>'''

    content = re.sub(
        r'<div class="wf-hero-grid">.*?</div>',
        new_chips_html,
        content,
        flags=re.DOTALL
    )

    # 2. Extract Turnkey Interior category section HTML block and move it to the end of blog-main-content-wrapper
    turnkey_pattern = r'(<div class="blog-category-section" id="cat-Turnkey-Interior"[^>]*>.*?</div>\s*</div>)'
    turnkey_match = re.search(turnkey_pattern, content, flags=re.DOTALL)

    if turnkey_match:
        turnkey_block = turnkey_match.group(1)
        # Remove turnkey block from its current position (top)
        content = content.replace(turnkey_block, '')
        
        # Append turnkey block at the bottom of the main content wrapper (before </div></div></div></section>)
        # Find the last category section end or before the end of blog-main-content-wrapper
        content = re.sub(
            r'(</div>\s*</div>\s*</section>\s*<!-- FOOTER -->)',
            f'\n{turnkey_block}\n\\1',
            content
        )

    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Reordered categories menu and sections: Wallpapers first, Turnkey Interior last.")

if __name__ == '__main__':
    reorder_categories()
