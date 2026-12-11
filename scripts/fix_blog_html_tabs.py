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
html {
    scroll-behavior: smooth;
}

/* Tabs Navigation Layout */
.blog-nav-wrapper {
    display: flex;
    justify-content: center;
    width: 100%;
    margin-top: 2rem;
    padding: 0 1rem;
}
.blog-nav-container {
    display: inline-flex;
    overflow-x: auto;
    scrollbar-width: none;
    -ms-overflow-style: none;
    -webkit-overflow-scrolling: touch;
    border: 1px solid rgba(212,163,74,0.3);
    background: transparent;
    max-width: 100%;
}
.blog-nav-container::-webkit-scrollbar { display: none; }

.blog-nav-tab {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0.8rem 1.6rem;
    font-family: var(--font-display);
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    text-decoration: none;
    white-space: nowrap;
    border: none;
    border-right: 1px solid rgba(212,163,74,0.3);
    color: var(--text-dim);
    background: transparent;
    cursor: pointer;
    transition: all 0.3s ease;
    outline: none;
}
.blog-nav-tab:last-child {
    border-right: none;
}
.blog-nav-tab:hover {
    color: var(--text-strong);
    background: rgba(212,163,74,0.05);
}
.blog-nav-tab.active {
    color: var(--accent-gold);
    background: rgba(212,163,74,0.1);
    font-weight: 700;
}

@media (max-width: 768px) {
    .blog-nav-wrapper {
        justify-content: flex-start;
        padding: 0;
    }
    .blog-nav-container {
        border-left: none;
        border-right: none;
    }
}

/* Card Hover Effects */
.blog-post-card {
    text-decoration: none;
    color: inherit;
    display: block;
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    background: var(--bg-card);
    transition: transform 0.4s cubic-bezier(0.25, 1, 0.5, 1), box-shadow 0.4s ease, border-color 0.4s ease;
}
.blog-post-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 20px 40px rgba(0,0,0,0.4);
    border-color: rgba(212,163,74,0.5);
}

.blog-card-img-wrapper {
    width: 100%;
    height: 240px;
    overflow: hidden;
}
.blog-card-img-wrapper img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
.blog-post-card:hover .blog-card-img-wrapper img {
    transform: scale(1.08);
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
            <div class="blog-category-section" id="{cat_id}" data-section-category="{cat}" style="margin-bottom: 5rem; scroll-margin-top: 140px;">
                <h2 style="font-family: var(--font-display); font-size: 2.2rem; color: var(--accent-gold); margin-bottom: 2rem; padding-bottom: 0.5rem; border-bottom: 1px solid rgba(212,163,74,0.3);">{cat}</h2>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">
            """
            for art in categories[cat]:
                card = f"""
                    <a href="{art['filename']}" class="wf-why-card blog-post-card" data-category="{art['category']}">
                        <div class="blog-card-img-wrapper">
                            <img src="assets/{art['img']}" alt="{art['category']}">
                        </div>
                        <div style="padding: 2rem;">
                            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">{art['category']}</span>
                            <h2 style="font-family: var(--font-display); font-size: 1.4rem; color: var(--text-strong); margin: 0.8rem 0; line-height: 1.3;">{art['title']}</h2>
                            <p style="font-size: 0.95rem; color: var(--text-dim); line-height: 1.6;">Discover expert insights on {", ".join(art['subtopics'][:2])} and more for modern spaces.</p>
                        </div>
                    </a>
                """
                sections_html += card
            sections_html += "</div></div>"

    js_click = "document.querySelectorAll('.blog-nav-tab').forEach(p=>p.classList.remove('active')); this.classList.add('active');"

    content = f"""
    <section class="wf-reveal wf-revealed" style="position:relative; min-height:80vh; padding-top:140px; padding-bottom:var(--section-y); display:flex; align-items:center; overflow:hidden;" id="top-of-blog">
        <div style="max-width: var(--max-w); margin: 0 auto; width: 100%; padding: 0; position:relative; z-index:2;">
            <div style="text-align:center; max-width: 800px; margin: 0 auto 4rem; padding: 0 1rem;">
                <h1 style="font-family: var(--font-display); font-size: clamp(2.5rem, 5vw, 4rem); color: var(--text-strong); margin-bottom: 1rem; line-height: 1.1;">Our Blog</h1>
                <p style="font-size: 1.1rem; color: var(--text-dim); line-height: 1.6;">Expert tips on premium interior design, wallpapers, and flooring in Rawalpindi & Islamabad.</p>
            </div>
            
            <!-- Blog Categories Tabs -->
            <div class="blog-nav-wrapper">
                <div class="blog-nav-container" id="blogCategoryFilters">
                    <a href="#top-of-blog" class="blog-nav-tab active" onclick="{js_click}">All Categories</a>
                    <a href="#cat-Wall-Panels" class="blog-nav-tab" onclick="{js_click}">Wall Panels</a>
                    <a href="#cat-Wallpapers" class="blog-nav-tab" onclick="{js_click}">Wallpapers</a>
                    <a href="#cat-Flooring" class="blog-nav-tab" onclick="{js_click}">Flooring</a>
                    <a href="#cat-Curtains" class="blog-nav-tab" onclick="{js_click}">Curtains</a>
                    <a href="#cat-Blinds" class="blog-nav-tab" onclick="{js_click}">Blinds</a>
                    <a href="#cat-Ceiling" class="blog-nav-tab" onclick="{js_click}">Ceiling</a>
                    <a href="#cat-Wall-Moulding" class="blog-nav-tab" onclick="{js_click}">Wall Moulding</a>
                </div>
            </div>
            
            <div style="padding: 4rem 1rem 0;">
                {sections_html}
            </div>
            
        </div>
    </section>
    """
    
    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(head + content + footer)
    
    print("Fixed blog.html layout with rectangular segmented tab style.")

if __name__ == '__main__':
    main()
