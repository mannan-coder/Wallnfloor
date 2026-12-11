import re

def reorder_all():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update Menu Chips HTML: ALL CATEGORIES -> WALLPAPERS -> ... -> TURNKEY INTERIOR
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

    # 2. Extract all 8 category sections from blog.html
    section_ids = [
        "cat-Wallpapers",
        "cat-Wall-Panels",
        "cat-Flooring",
        "cat-Curtains",
        "cat-Blinds",
        "cat-Ceiling",
        "cat-Wall-Moulding",
        "cat-Turnkey-Interior"
    ]

    sections_dict = {}
    for sid in section_ids:
        pattern = rf'(<div class="blog-category-section" id="{sid}"[^>]*>.*?</div>\s*</div>)'
        match = re.search(pattern, content, flags=re.DOTALL)
        if match:
            sections_dict[sid] = match.group(1)
            content = content.replace(match.group(1), '')

    # 3. Clean up duplicates inside each section
    for sid, sec_html in sections_dict.items():
        # Remove duplicate post card links if any
        cards = re.findall(r'<a href="[^"]+" class="[^"]*blog-post-card[^"]*".*?</a>', sec_html, flags=re.DOTALL)
        seen = set()
        unique_cards = []
        for card in cards:
            # Get href
            href_m = re.search(r'href="([^"]+)"', card)
            if href_m:
                href = href_m.group(1)
                if href not in seen:
                    seen.add(href)
                    unique_cards.append(card)

        # Replace grid content with unique cards
        grid_pattern = r'(<div class="blog-cards-grid">).*?(</div>\s*</div>)'
        new_grid_content = r'\1\n' + "\n".join(unique_cards) + r'\n\2'
        sections_dict[sid] = re.sub(grid_pattern, new_grid_content, sec_html, flags=re.DOTALL)

    # 4. Assemble sections in requested order: Wallpapers FIRST -> ... -> Turnkey Interior LAST
    ordered_sections_html = "\n\n".join([sections_dict[sid] for sid in section_ids if sid in sections_dict])

    # 5. Insert ordered_sections_html inside <div class="blog-main-content-wrapper" style="padding: 3.5rem 0 0;">
    wrapper_pattern = r'(<div class="blog-main-content-wrapper" style="padding: 3\.5rem 0 0;">).*?(</div>\s*</div>\s*</section>\s*<!-- FOOTER -->)'
    content = re.sub(
        wrapper_pattern,
        r'\1\n' + ordered_sections_html + r'\n\2',
        content,
        flags=re.DOTALL
    )

    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully reordered menu and page sections: Wallpapers FIRST, Turnkey Interior LAST.")

if __name__ == '__main__':
    reorder_all()
