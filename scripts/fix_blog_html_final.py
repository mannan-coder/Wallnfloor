import os
import re

def get_template():
    with open('contact-us.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    s_idx = html.find('<section')
    f_idx = html.find('<!-- FOOTER -->')
    head = html[:s_idx]
    footer = html[f_idx:]
    
    # Fix active state in header
    head = re.sub(r'color:var\(--accent-gold\);', 'color:var(--text-dim);', head)
    def ensure_hover(m):
        a_tag = m.group(0)
        if 'style-hover' not in a_tag:
            return a_tag.replace('>', ' style-hover="color:var(--accent-gold);">', 1)
        return a_tag
    head = re.sub(r'<a[^>]+>', ensure_hover, head)
    
    def make_active(m):
        a_tag = m.group(0)
        a_tag = a_tag.replace('color:var(--text-dim);', 'color:var(--accent-gold);')
        a_tag = re.sub(r'\s*style-hover="[^"]+"', '', a_tag)
        return a_tag
    head = re.sub(r'<a href="blog.html"[^>]*>', make_active, head)
    
    # Inject custom CSS
    custom_css = """
<style>
.blog-nav-container {
    display: flex;
    gap: 0.8rem;
    margin-top: 2rem;
    overflow-x: auto;
    scrollbar-width: none;
    -ms-overflow-style: none;
    -webkit-overflow-scrolling: touch;
    padding: 0.5rem 1rem;
    justify-content: center;
}
.blog-nav-container::-webkit-scrollbar { display: none; }
@media (max-width: 768px) {
    .blog-nav-container {
        justify-content: flex-start;
    }
}

.blog-nav-pill {
    padding: 0.6rem 1.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    white-space: nowrap;
    border-radius: 50px;
    border: 1px solid rgba(212,163,74,0.3);
    color: var(--text-dim);
    background: transparent;
    cursor: pointer;
    transition: all 0.3s ease;
    outline: none;
}
.blog-nav-pill:hover {
    border-color: var(--accent-gold);
    color: var(--text-strong);
}
.blog-nav-pill.active {
    background: var(--accent-gold);
    color: #111;
    border-color: var(--accent-gold);
    font-weight: 700;
}
</style>
</head>"""
    head = head.replace('</head>', custom_css)
    
    return head, footer

ARTICLES = [
    {"filename": "blog-wooden-ps-charcoal-panels.html", "title": "The Ultimate Guide to Wooden, PS Solid, and Charcoal Wall Panels", "category": "Wall Panels", "img": "cat_panels.png", "subtopics": ["Wooden Wall Panels", "PS Solid Panel", "Charcoal Panels", "Bamboo Charcoal Sheets"]},
    {"filename": "blog-tv-fluted-pu-panels.html", "title": "Modern TV Wall Panels, Fluted Designs, and PU Panels", "category": "Wall Panels", "img": "cat_panels.png", "subtopics": ["TV Wall Panels", "Fluted Wall Panels", "PU Panel", "3D Wall Panel"]},
    {"filename": "blog-waterproof-pvc-wpc-marble.html", "title": "Innovative Waterproof, PVC, WPC, and Marble Sheet Panels", "category": "Wall Panels", "img": "cat_panels.png", "subtopics": ["Waterproof Panels", "PVC Panel", "WPC Panel", "Marble Sheet"]},
    {"filename": "blog-floral-office-geometric.html", "title": "Enhancing Spaces with Floral, Office, and Geometric Wallpapers", "category": "Wallpapers", "img": "cat_wallpapers.png", "subtopics": ["Floral Wallpapers", "Office Wallpapers", "Geometric Wallpapers", "Fabric Wallpaper", "Wall Murals"]},
    {"filename": "blog-kids-suede-vinyl.html", "title": "Versatile Options: Kids Wallpapers, Suede Paper, and Vinyl", "category": "Wallpapers", "img": "cat_wallpapers.png", "subtopics": ["Kids Wallpapers", "Suede Paper", "Vinyl Paper", "Grass Cloth Jute", "Premium Metallic"]},
    {"filename": "blog-brick-silk-customized.html", "title": "Luxurious Finishes: Brick & Stone Look, Silk Texture, and Customized Pictures", "category": "Wallpapers", "img": "cat_wallpapers.png", "subtopics": ["Brick & Stone Look", "Silk Texture", "Non-Woven", "Customized Pictures"]},
    {"filename": "blog-spc-herringbone-carpet.html", "title": "Premium Choices: SPC, Herringbone, Carpet, and Wooden Flooring", "category": "Flooring", "img": "cat_flooring.png", "subtopics": ["SPC Flooring", "Herringbone Flooring", "Carpet Flooring", "Wooden Flooring"]},
    {"filename": "blog-office-gym-laminate.html", "title": "Durable Solutions: Office, Gym Rubber, and Laminate Flooring", "category": "Flooring", "img": "cat_flooring.png", "subtopics": ["Office Flooring", "Gym Rubber Flooring", "Laminate Flooring", "Waterproof Flooring"]},
    {"filename": "blog-vinyl-pvc-outdoor.html", "title": "Versatile Surfaces: Vinyl, PVC, Outdoor, and Artificial Grass", "category": "Flooring", "img": "cat_flooring.png", "subtopics": ["Vinyl Flooring", "PVC Flooring", "Outdoor Flooring", "Artificial Grass"]},
    {"filename": "blog-remote-living-curtains.html", "title": "Elevating Homes with Remote Control and Living Room Curtains", "category": "Curtains", "img": "cat_curtains.png", "subtopics": ["Remote Control Curtains", "Living Room Curtains"]},
    {"filename": "blog-hotel-bedroom-curtains.html", "title": "Creating Ambiance: Hotel Curtains and Bedroom Curtains", "category": "Curtains", "img": "cat_curtains.png", "subtopics": ["Hotel Curtains", "Bedroom Curtains"]},
    {"filename": "blog-voice-app-curtains.html", "title": "Smart Living: Voice Controlled and App Controlled Curtains", "category": "Curtains", "img": "cat_curtains.png", "subtopics": ["Voice Controlled Curtains", "App Controlled Curtains"]},
    {"filename": "blog-motorized-vertical-zebra.html", "title": "Modern Window Coverings: Motorized, Vertical, Zebra, and Roller Blinds", "category": "Blinds", "img": "cat_blinds.png", "subtopics": ["Motorized Blinds", "Vertical Blinds", "Zebra Blinds", "Roller Blinds"]},
    {"filename": "blog-office-outdoor-wooden.html", "title": "Functional Elegance: Office, Outdoor, Wooden, and Blackout Blinds", "category": "Blinds", "img": "cat_blinds.png", "subtopics": ["Office Blinds", "Outdoor Blinds", "Wooden Blinds", "Blackout Blinds"]},
    {"filename": "blog-curtain-styles-sheer.html", "title": "A Guide to Curtain Styles, Sheer, Blackout, Pleated, and Roman Folds", "category": "Blinds", "img": "cat_blinds.png", "subtopics": ["Curtain Styles", "Sheer", "Blackout", "Pleated", "Roman", "Ripple Fold"]},
    {"filename": "blog-gypsum-false-pvc.html", "title": "Transforming Spaces: Gypsum, False Ceiling, and PVC Panels", "category": "Ceiling", "img": "cat_ceiling.png", "subtopics": ["Ceiling Borders", "Gypsum Ceiling", "False Ceiling", "Ceiling Panels", "PVC Ceiling Panels", "Wooden Ceiling"]},
    {"filename": "blog-3d-moulding-led.html", "title": "Modern Aesthetics: 3D Ceiling Designs, Ceiling Moulding, and LED", "category": "Ceiling", "img": "cat_ceiling.png", "subtopics": ["3D Ceiling Designs", "Ceiling Moulding", "LED Ceiling Designs", "Cove Lighting"]},
    {"filename": "blog-trims-classic-modern.html", "title": "Finishing Touches: Mouldings, Trims, Classic, and Modern Wall Frames", "category": "Ceiling", "img": "cat_ceiling.png", "subtopics": ["Mouldings & Trims", "Classic Wall Frames", "Modern Wall Frames", "Panel Moulding", "Corner Moulding", "Decorative Trims", "Gold Accent Trims"]},
    {"filename": "blog-border-skirting-interior.html", "title": "The Art of Detail: Border Strips, Skirting, and Living Room Interior", "category": "Wall Moulding", "img": "cat_moulding.png", "subtopics": ["Border Strips", "Skirting", "Interior Design", "Living Room Interior"]},
    {"filename": "blog-office-complete-commercial.html", "title": "Professional Spaces: Office, Commercial, and Complete Home Interior", "category": "Wall Moulding", "img": "cat_moulding.png", "subtopics": ["Office Interior", "Complete Home Interior", "Commercial Interior", "Apartment Interior"]},
    {"filename": "blog-bedroom-villa-tv.html", "title": "Luxury Living: Bedroom, Villa, TV Lounge Interior, and Kitchen Finishing", "category": "Wall Moulding", "img": "cat_moulding.png", "subtopics": ["Bedroom Interior", "Villa Interior", "TV Lounge Interior", "Kitchen Finishing", "Modern Concepts"]}
]

def main():
    head, footer = get_template()
    
    categories = {}
    for art in ARTICLES:
        cat = art['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(art)
        
    order = ["Wall Panels", "Wallpapers", "Flooring", "Curtains", "Blinds", "Ceiling", "Wall Moulding"]
    
    sections_html = ""
    for cat in order:
        if cat in categories:
            cat_id = "cat-" + cat.replace(' ', '-')
            sections_html += f"""
            <div class="blog-category-section" id="{cat_id}" data-section-category="{cat}" style="margin-bottom: 5rem; scroll-margin-top: 120px;">
                <h2 style="font-family: var(--font-display); font-size: 2.2rem; color: var(--accent-gold); margin-bottom: 2rem; padding-bottom: 0.5rem; border-bottom: 1px solid rgba(212,163,74,0.3);">{cat}</h2>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">
            """
            for art in categories[cat]:
                card = f"""
                    <a href="{art['filename']}" class="wf-why-card blog-post-card" data-category="{art['category']}" style="text-decoration: none; color: inherit; display: block; border: 1px solid var(--border); border-radius: 12px; overflow: hidden; background: var(--bg-card);">
                        <img src="assets/{art['img']}" style="width: 100%; height: 240px; object-fit: cover;" alt="{art['category']}">
                        <div style="padding: 2rem;">
                            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">{art['category']}</span>
                            <h2 style="font-family: var(--font-display); font-size: 1.4rem; color: var(--text-strong); margin: 0.8rem 0; line-height: 1.3;">{art['title']}</h2>
                            <p style="font-size: 0.95rem; color: var(--text-dim); line-height: 1.6;">Discover expert insights on {", ".join(art['subtopics'][:2])} and more for modern spaces.</p>
                        </div>
                    </a>
                """
                sections_html += card
            sections_html += "</div></div>"

    content = f"""
    <section class="wf-reveal wf-revealed" style="position:relative; min-height:80vh; padding-top:140px; padding-bottom:var(--section-y); display:flex; align-items:center; overflow:hidden;">
        <div style="max-width: var(--max-w); margin: 0 auto; width: 100%; padding: 0 1rem; position:relative; z-index:2;">
            <div style="text-align:center; max-width: 800px; margin: 0 auto 4rem;">
                <h1 style="font-family: var(--font-display); font-size: clamp(2.5rem, 5vw, 4rem); color: var(--text-strong); margin-bottom: 1rem; line-height: 1.1;">Our Blog</h1>
                <p style="font-size: 1.1rem; color: var(--text-dim); line-height: 1.6;">Expert tips on premium interior design, wallpapers, and flooring in Rawalpindi & Islamabad.</p>
            
                <!-- Blog Categories -->
                <div class="blog-nav-container" id="blogCategoryFilters">
                    <button class="blog-nav-pill active" onclick="scrollToCategory('all', this)">All Categories</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Wall Panels', this)">Wall Panels</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Wallpapers', this)">Wallpapers</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Flooring', this)">Flooring</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Curtains', this)">Curtains</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Blinds', this)">Blinds</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Ceiling', this)">Ceiling</button>
                    <button class="blog-nav-pill" onclick="scrollToCategory('Wall Moulding', this)">Wall Moulding</button>
                </div>
            </div>
            
            {sections_html}
            
        </div>
    </section>
    """
    
    js_logic = """
<script>
function scrollToCategory(cat, btn) {
    // update active styles
    const pills = document.querySelectorAll('.blog-nav-pill');
    pills.forEach(p => p.classList.remove('active'));
    btn.classList.add('active');

    if (cat === 'all') {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
        const targetId = 'cat-' + cat.replace(/ /g, '-');
        const targetEl = document.getElementById(targetId);
        if (targetEl) {
            const headerOffset = 100;
            const elementPosition = targetEl.getBoundingClientRect().top;
            const offsetPosition = elementPosition + window.pageYOffset - headerOffset;
            window.scrollTo({
                 top: offsetPosition,
                 behavior: "smooth"
            });
        }
    }
}
</script>
</body>"""

    footer = footer.replace('</body>', js_logic)
    
    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(head + content + footer)
    
    print("Fixed blog.html layout with inline onclick and sleek pill design.")

if __name__ == '__main__':
    main()
