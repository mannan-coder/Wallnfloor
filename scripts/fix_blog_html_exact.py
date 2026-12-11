import os
import re

def get_template():
    with open('index.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    ds_links_match = re.search(r'(<link rel="stylesheet" href="_ds/.*?styles\.css\?v=9">)', html, re.DOTALL)
    ds_links = ds_links_match.group(1) if ds_links_match else ""

    with open('contact-us.html', 'r', encoding='utf-8') as f:
        contact_html = f.read()

    s_idx = contact_html.find('<section')
    f_idx = contact_html.find('<!-- FOOTER -->')
    head = contact_html[:s_idx]
    footer = contact_html[f_idx:]
    
    # Inject DS links
    if '_ds/wall-floor-design-system' not in head:
        head = head.replace('</head>', ds_links + '\n</head>')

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

    og_meta = """
<!-- OpenGraph Social SEO -->
<meta property="og:type" content="website" />
<meta property="og:title" content="Interior Design & Wallpaper Blog | Wall & Floor Rawalpindi & Islamabad" />
<meta property="og:description" content="Explore expert interior design tips, wallpaper guides, wall panels, and flooring trends in Rawalpindi & Islamabad." />
<meta property="og:image" content="https://www.wallnfloor.com/assets/mark-dark.png" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="Interior Design & Wallpaper Blog | Wall & Floor" />
<meta name="twitter:description" content="Explore expert interior design tips in Rawalpindi & Islamabad." />
<meta name="twitter:image" content="https://www.wallnfloor.com/assets/mark-dark.png" />
</head>"""
    head = head.replace('</head>', og_meta)
    
    # Custom CSS: Red background & white text for Active menu item
    custom_css = """
<style>
html { scroll-behavior: smooth; }

/* FORCE EXACT COMPACT HERO GRID & CHIP SIZING FROM INDEX.HTML */
.wf-hero-grid {
  display: grid !important;
  grid-template-columns: repeat(8, 1fr) !important;
  gap: 0.5rem !important;
  background: rgba(13,11,10,0.55) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  border: 1px solid var(--hairline) !important;
  border-radius: 0 !important;
  padding: 0.65rem !important;
  width: 100% !important;
  box-sizing: border-box !important;
}

.wf-hero-grid .wf-hero-chip {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  font-size: 0.6rem !important;
  padding: 0.4rem 0.65rem !important;
  height: auto !important;
  min-height: 0 !important;
  line-height: 1.2 !important;
  border-radius: 0 !important;
  text-decoration: none !important;
  font-family: var(--font-body) !important;
  font-weight: 700 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
}

/* Active chip highlight: RED background, WHITE text (like Explore Types / Primary Red button) */
.wf-hero-grid .wf-hero-chip.active {
  background: #C4141B !important;
  color: #ffffff !important;
  border-color: rgba(212, 163, 74, 0.4) !important;
  font-weight: 700 !important;
}

/* Main Category Heading (White) */
.blog-category-section {
    margin-bottom: 4rem;
    scroll-margin-top: 140px;
}
.blog-category-section h2 {
    font-family: var(--font-display);
    font-size: 1.8rem;
    color: #ffffff !important;
    margin-bottom: 1.5rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(212,163,74,0.3);
}

/* Card Hover Effects - Neutral Gold Border, No Red Box Border */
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
    transform: translateY(-6px);
    box-shadow: 0 16px 32px rgba(0,0,0,0.4);
    border-color: rgba(212, 163, 74, 0.4);
}

.blog-card-img-wrapper {
    width: 100%;
    height: 200px;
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

.blog-card-content {
    padding: 1.5rem;
}

/* Blog Post Title: White color + Text-only Red Underline Animation */
.blog-card-content h2 {
    font-family: var(--font-display);
    font-size: 1.25rem;
    color: #ffffff !important;
    margin: 0.6rem 0;
    line-height: 1.35;
}

.blog-card-content h2 span {
    color: #ffffff !important;
    background-image: linear-gradient(#C4141B, #C4141B);
    background-position: 0 100%;
    background-repeat: no-repeat;
    background-size: 0% 2px;
    transition: background-size 0.35s cubic-bezier(0.25, 1, 0.5, 1);
    padding-bottom: 2px;
    display: inline;
}

.blog-post-card:hover .blog-card-content h2 span {
    background-size: 100% 2px;
}

.blog-card-content p {
    font-size: 0.88rem;
    color: var(--text-dim);
    line-height: 1.5;
}

.blog-cards-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.8rem;
}

/* ─── TABLET / SMALL DESKTOP (≤ 992px) ─── */
@media (max-width: 992px) {
  .wf-hero-grid { grid-template-columns: repeat(4, 1fr) !important; }
  .blog-cards-grid { grid-template-columns: repeat(2, 1fr) !important; }
}

/* ─── MOBILE RESPONSIVE (≤ 640px) ─── */
@media (max-width: 640px) {
  #top-of-blog {
    padding-top: 95px !important;
  }
  
  .blog-header-box {
    margin-bottom: 1.8rem !important;
  }
  .blog-header-box h1 {
    font-size: 2.2rem !important;
    color: #ffffff !important;
  }
  .blog-header-box p {
    font-size: 0.9rem !important;
  }

  .wf-hero-grid {
    grid-template-columns: repeat(4, 1fr) !important;
    padding: 0.4rem !important;
    gap: 0.3rem !important;
  }
  .wf-hero-grid .wf-hero-chip {
    font-size: 0.48rem !important;
    padding: 0.4rem 0.15rem !important;
    letter-spacing: 0.02em !important;
    white-space: normal !important;
    line-height: 1.15 !important;
    word-break: break-word !important;
  }

  .blog-category-section {
    margin-bottom: 3rem !important;
    scroll-margin-top: 90px !important;
  }
  .blog-category-section h2 {
    font-size: 1.5rem !important;
    margin-bottom: 1.2rem !important;
    color: #ffffff !important;
  }

  .blog-cards-grid {
    grid-template-columns: 1fr !important;
    gap: 1.25rem !important;
  }

  .blog-post-card {
    border-radius: 8px !important;
  }
  .blog-card-img-wrapper {
    height: 180px !important;
  }
  .blog-card-content {
    padding: 1.2rem !important;
  }
  .blog-card-content h2 {
    font-size: 1.15rem !important;
    margin: 0.5rem 0 !important;
  }
  .blog-card-content p {
    font-size: 0.85rem !important;
    line-height: 1.5 !important;
  }
  
  .blog-main-content-wrapper {
    padding: 2rem 0.75rem 0 !important;
  }
}
</style>
</head>"""
    head = head.replace('</head>', custom_css)
    
    return head, footer

ARTICLES = [
    # Wall Panels (3)
    {"filename": "blog-wooden-ps-charcoal-panels.html", "title": "The Ultimate Guide to Wooden, PS Solid, and Charcoal Wall Panels", "category": "Wall Panels", "img": "cat_panels.png", "subtopics": ["Wooden Wall Panels", "PS Solid Panel", "Charcoal Panels", "Bamboo Charcoal Sheets"]},
    {"filename": "blog-tv-fluted-pu-panels.html", "title": "Modern TV Wall Panels, Fluted Designs, and PU Panels", "category": "Wall Panels", "img": "tv_panel_showcase.png", "subtopics": ["TV Wall Panels", "Fluted Wall Panels", "PU Panel", "3D Wall Panel"]},
    {"filename": "blog-waterproof-pvc-wpc-marble.html", "title": "Innovative Waterproof, PVC, WPC, and Marble Sheet Panels", "category": "Wall Panels", "img": "tv_panel_showcase_2.png", "subtopics": ["Waterproof Panels", "PVC Panel", "WPC Panel", "Marble Sheet"]},
    # Wallpapers (3)
    {"filename": "blog-floral-office-geometric.html", "title": "Enhancing Spaces with Floral, Office, and Geometric Wallpapers", "category": "Wallpapers", "img": "cat_wallpapers.png", "subtopics": ["Floral Wallpapers", "Office Wallpapers", "Geometric Wallpapers", "Fabric Wallpaper", "Wall Murals"]},
    {"filename": "blog-kids-suede-vinyl.html", "title": "Versatile Options: Kids Wallpapers, Suede Paper, and Vinyl", "category": "Wallpapers", "img": "wallpaper_blog.png", "subtopics": ["Kids Wallpapers", "Suede Paper", "Vinyl Paper", "Grass Cloth Jute", "Premium Metallic"]},
    {"filename": "blog-brick-silk-customized.html", "title": "Luxurious Finishes: Brick & Stone Look, Silk Texture, and Customized Pictures", "category": "Wallpapers", "img": "wallpaper_showcase.png", "subtopics": ["Brick & Stone Look", "Silk Texture", "Non-Woven", "Customized Pictures"]},
    # Flooring (3)
    {"filename": "blog-spc-herringbone-carpet.html", "title": "Premium Choices: SPC, Herringbone, Carpet, and Wooden Flooring", "category": "Flooring", "img": "cat_flooring.png", "subtopics": ["SPC Flooring", "Herringbone Flooring", "Carpet Flooring", "Wooden Flooring"]},
    {"filename": "blog-office-gym-laminate.html", "title": "Durable Solutions: Office, Gym Rubber, and Laminate Flooring", "category": "Flooring", "img": "flooring_blog.png", "subtopics": ["Office Flooring", "Gym Rubber Flooring", "Laminate Flooring", "Waterproof Flooring"]},
    {"filename": "blog-vinyl-pvc-outdoor.html", "title": "Versatile Surfaces: Vinyl, PVC, Outdoor, and Artificial Grass", "category": "Flooring", "img": "flooring_showcase.png", "subtopics": ["Vinyl Flooring", "PVC Flooring", "Outdoor Flooring", "Artificial Grass"]},
    # Curtains (3)
    {"filename": "blog-remote-living-curtains.html", "title": "Elevating Homes with Remote Control and Living Room Curtains", "category": "Curtains", "img": "cat_curtains.png", "subtopics": ["Remote Control Curtains", "Living Room Curtains"]},
    {"filename": "blog-hotel-bedroom-curtains.html", "title": "Creating Ambiance: Hotel Curtains and Bedroom Curtains", "category": "Curtains", "img": "lux_living_room.png", "subtopics": ["Hotel Curtains", "Bedroom Curtains"]},
    {"filename": "blog-voice-app-curtains.html", "title": "Smart Living: Voice Controlled and App Controlled Curtains", "category": "Curtains", "img": "modern_bedroom.png", "subtopics": ["Voice Controlled Curtains", "App Controlled Curtains"]},
    # Blinds (3)
    {"filename": "blog-motorized-vertical-zebra.html", "title": "Modern Window Coverings: Motorized, Vertical, Zebra, and Roller Blinds", "category": "Blinds", "img": "cat_blinds.png", "subtopics": ["Motorized Blinds", "Vertical Blinds", "Zebra Blinds", "Roller Blinds"]},
    {"filename": "blog-office-outdoor-wooden.html", "title": "Functional Elegance: Office, Outdoor, Wooden, and Blackout Blinds", "category": "Blinds", "img": "blinds_showcase.png", "subtopics": ["Office Blinds", "Outdoor Blinds", "Wooden Blinds", "Blackout Blinds"]},
    {"filename": "blog-curtain-styles-sheer.html", "title": "A Guide to Curtain Styles, Sheer, Blackout, Pleated, and Roman Folds", "category": "Blinds", "img": "blinds_showcase_2.png", "subtopics": ["Curtain Styles", "Sheer", "Blackout", "Pleated", "Roman", "Ripple Fold"]},
    # Ceiling (3)
    {"filename": "blog-gypsum-false-pvc.html", "title": "Transforming Spaces: Gypsum, False Ceiling, and PVC Panels", "category": "Ceiling", "img": "cat_ceiling.png", "subtopics": ["Ceiling Borders", "Gypsum Ceiling", "False Ceiling", "Ceiling Panels", "PVC Ceiling Panels", "Wooden Ceiling"]},
    {"filename": "blog-3d-moulding-led.html", "title": "Modern Aesthetics: 3D Ceiling Designs, Ceiling Moulding, and LED", "category": "Ceiling", "img": "ceiling_showcase.png", "subtopics": ["3D Ceiling Designs", "Ceiling Moulding", "LED Ceiling Designs", "Cove Lighting"]},
    {"filename": "blog-trims-classic-modern.html", "title": "Finishing Touches: Mouldings, Trims, Classic, and Modern Wall Frames", "category": "Ceiling", "img": "ceiling_showcase_2.png", "subtopics": ["Mouldings & Trims", "Classic Wall Frames", "Modern Wall Frames", "Panel Moulding", "Corner Moulding", "Decorative Trims", "Gold Accent Trims"]},
    # Wall Moulding (3)
    {"filename": "blog-border-skirting-interior.html", "title": "The Art of Detail: Border Strips, Skirting, and Living Room Interior", "category": "Wall Moulding", "img": "cat_moulding.png", "subtopics": ["Border Strips", "Skirting", "Interior Design", "Living Room Interior"]},
    {"filename": "blog-office-complete-commercial.html", "title": "Professional Spaces: Office, Commercial, and Complete Home Interior", "category": "Wall Moulding", "img": "dark_moody_interior.png", "subtopics": ["Office Interior", "Complete Home Interior", "Commercial Interior", "Apartment Interior"]},
    {"filename": "blog-bedroom-villa-tv.html", "title": "Luxury Living: Bedroom, Villa, TV Lounge Interior, and Kitchen Finishing", "category": "Wall Moulding", "img": "interior_trends.png", "subtopics": ["Bedroom Interior", "Villa Interior", "TV Lounge Interior", "Kitchen Finishing", "Modern Concepts"]}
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
            <div class="blog-category-section" id="{cat_id}" data-section-category="{cat}">
                <h2>{cat}</h2>
                <div class="blog-cards-grid">
            """
            for art in categories[cat]:
                card = f"""
                    <a href="{art['filename']}" class="wf-why-card blog-post-card" data-category="{art['category']}">
                        <div class="blog-card-img-wrapper">
                            <img src="assets/{art['img']}" alt="{art['title']}">
                        </div>
                        <div class="blog-card-content">
                            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">{art['category']}</span>
                            <h2><span>{art['title']}</span></h2>
                            <p>Discover expert insights on {", ".join(art['subtopics'][:2])} and more for modern spaces.</p>
                        </div>
                    </a>
                """
                sections_html += card
            sections_html += "</div></div>"

    js_click = "document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');"

    content = f"""
    <section class="wf-reveal wf-revealed" style="position:relative; min-height:80vh; padding-top:140px; padding-bottom:var(--section-y); display:flex; align-items:center; overflow:hidden;" id="top-of-blog">
        <!-- CONSTRAINED 1080px CENTERED CONTAINER FOR DESKTOP -->
        <div style="max-width: 1080px; margin: 0 auto; width: 100%; padding: 0 1.5rem; position:relative; z-index:2;">
            <div class="blog-header-box" style="text-align:center; max-width: 750px; margin: 0 auto 2.5rem;">
                <h1 style="font-family: var(--font-display); font-size: clamp(2.5rem, 5vw, 3.5rem); color: #ffffff; margin-bottom: 1rem; line-height: 1.1;">Our Blog</h1>
                <p style="font-size: 1.05rem; color: var(--text-dim); line-height: 1.6;">Expert tips on premium interior design, wallpapers, and flooring in Rawalpindi & Islamabad.</p>
            </div>
            
            <!-- COMPACT HERO MENU CONTAINER -->
            <div style="width: 100%; margin-inline:auto;">
                <div class="wf-hero-grid">
                    <a href="#top-of-blog" class="wf-btn wf-btn--gold wf-hero-chip active" onclick="{js_click}">ALL CATEGORIES</a>
                    <a href="#cat-Wall-Panels" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">WALL PANELS</a>
                    <a href="#cat-Wallpapers" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">WALLPAPERS</a>
                    <a href="#cat-Flooring" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">FLOORING</a>
                    <a href="#cat-Curtains" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">CURTAINS</a>
                    <a href="#cat-Blinds" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">BLINDS</a>
                    <a href="#cat-Ceiling" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">CEILING</a>
                    <a href="#cat-Wall-Moulding" class="wf-btn wf-btn--gold wf-hero-chip" onclick="{js_click}">MOULDING</a>
                </div>
            </div>
            
            <div class="blog-main-content-wrapper" style="padding: 3.5rem 0 0;">
                {sections_html}
            </div>
            
        </div>
    </section>
    """
    
    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(head + content + footer)
    
    print("Successfully updated blog.html with OpenGraph Social tags.")

if __name__ == '__main__':
    main()
