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
    
    # Inject Refined Article CSS
    article_css = """
<style>
html { scroll-behavior: smooth; }

.blog-post-wrapper {
    padding-top: 130px;
    padding-bottom: 5rem;
    background: var(--bg);
}

.blog-post-container {
    max-width: 780px;
    margin: 0 auto;
    padding: 0 1.5rem;
    box-sizing: border-box;
    width: 100%;
}

/* Header Area */
.blog-header {
    text-align: center;
    margin-bottom: 2.2rem;
    width: 100%;
}

.blog-title {
    font-family: var(--font-display);
    font-size: clamp(1.8rem, 4vw, 2.8rem);
    color: #ffffff;
    line-height: 1.25;
    margin-bottom: 1rem;
}

.blog-intro-text {
    font-size: 1.05rem;
    color: rgba(255, 255, 255, 0.8);
    line-height: 1.6;
    width: 100%;
    margin: 0 auto;
}

/* Main Image */
.blog-main-img-box {
    width: 100%;
    border-radius: 12px;
    overflow: hidden;
    margin-bottom: 2.5rem;
    border: 1px solid rgba(212, 163, 74, 0.25);
    box-shadow: 0 12px 32px rgba(0,0,0,0.5);
    box-sizing: border-box;
}
.blog-main-img {
    width: 100%;
    max-height: 420px;
    object-fit: cover;
    display: block;
}

/* Table of Contents (TOC) Box */
.blog-toc-box {
    background: rgba(20, 17, 15, 0.9);
    border: 1px solid rgba(212, 163, 74, 0.35);
    border-left: 4px solid var(--accent-gold);
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin: 2rem 0;
}
.blog-toc-heading {
    font-family: var(--font-display);
    font-size: 1.05rem;
    color: var(--accent-gold);
    margin: 0 0 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.blog-toc-list {
    list-style: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
}
.blog-toc-list li a {
    color: #dedede;
    text-decoration: none;
    font-size: 0.92rem;
    transition: color 0.2s ease, padding-left 0.2s ease;
    display: inline-block;
}
.blog-toc-list li a:hover {
    color: var(--accent-gold);
    padding-left: 4px;
}

/* Key Takeaways Box */
.blog-highlight-box {
    background: rgba(34, 30, 27, 0.85);
    border: 1px solid rgba(212, 163, 74, 0.3);
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin: 2.2rem 0;
    width: 100%;
    box-sizing: border-box;
}
.blog-highlight-box h4 {
    font-family: var(--font-display);
    color: var(--accent-gold);
    margin-top: 0;
    margin-bottom: 0.8rem;
    font-size: 1.05rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    border-bottom: 1px solid rgba(212, 163, 74, 0.2);
    padding-bottom: 0.4rem;
}
.blog-key-bullets {
    list-style: none;
    padding: 0;
    margin: 0;
}
.blog-key-bullets li {
    font-size: 0.95rem;
    color: #e5e5e5;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: flex-start;
    gap: 0.6rem;
    line-height: 1.5;
}
.blog-key-bullets li:last-child {
    margin-bottom: 0;
}
.red-dash {
    color: #C4141B;
    font-weight: 800;
    flex-shrink: 0;
    font-size: 1.1rem;
    line-height: 1;
}

/* Body Content */
.blog-body {
    font-size: 1.02rem;
    color: #dedede;
    line-height: 1.85;
    text-align: justify;
    text-justify: inter-word;
    width: 100%;
    padding: 0 1.6rem;
    box-sizing: border-box;
}
.blog-body p {
    margin-bottom: 1.6rem;
    width: 100%;
    text-align: justify;
    text-justify: inter-word;
}
.blog-body h3 {
    font-family: var(--font-display);
    font-size: 1.55rem;
    color: #ffffff;
    margin: 2.5rem 0 1rem;
    padding-left: 0.8rem;
    border-left: 3px solid #C4141B;
    line-height: 1.3;
    width: 100%;
    box-sizing: border-box;
    text-align: left;
    scroll-margin-top: 100px;
}
.blog-body a {
    color: var(--accent-gold);
    text-decoration: underline;
    text-underline-offset: 3px;
    font-weight: 600;
    transition: color 0.2s ease;
}
.blog-body a:hover {
    color: #ffffff;
}

/* Related Articles Section */
.related-articles-section {
    margin-top: 3.5rem;
    padding-top: 2rem;
    border-top: 1px solid rgba(212, 163, 74, 0.25);
}
.related-articles-heading {
    font-family: var(--font-display);
    font-size: 1.35rem;
    color: #ffffff;
    margin-bottom: 1.5rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.related-articles-heading::before {
    content: '';
    display: inline-block;
    width: 14px;
    height: 14px;
    background: var(--accent-gold);
    border-radius: 2px;
}
.related-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1.2rem;
}
.related-card {
    background: rgba(34, 30, 27, 0.7);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 8px;
    overflow: hidden;
    transition: transform 0.3s ease, border-color 0.3s ease;
    text-decoration: none;
    display: flex;
    flex-direction: column;
}
.related-card:hover {
    transform: translateY(-4px);
    border-color: var(--accent-gold);
}
.related-card-img {
    width: 100%;
    height: 130px;
    object-fit: cover;
}
.related-card-content {
    padding: 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    flex-grow: 1;
}
.related-card-cat {
    font-size: 0.68rem;
    color: var(--accent-gold);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 700;
}
.related-card-title {
    font-family: var(--font-display);
    font-size: 0.92rem;
    color: #ffffff;
    line-height: 1.35;
    margin: 0;
}

/* Compact CTA Box & Small Responsive Button */
.blog-cta-box {
    background: linear-gradient(135deg, rgba(34, 30, 27, 0.95), rgba(16, 13, 11, 0.95));
    border: 1px solid rgba(212, 163, 74, 0.35);
    border-radius: 12px;
    padding: 1.8rem 1.4rem;
    text-align: center;
    margin-top: 3rem;
    width: 100%;
    box-shadow: 0 10px 30px rgba(0,0,0,0.4);
    box-sizing: border-box;
}
.blog-cta-box h3 {
    font-family: var(--font-display);
    color: #ffffff;
    font-size: 1.35rem;
    margin-top: 0;
    margin-bottom: 0.5rem;
    border-left: none;
    padding-left: 0;
}
.blog-cta-box p {
    color: var(--text-dim);
    font-size: 0.9rem;
    margin-bottom: 1.2rem;
    line-height: 1.5;
}
.blog-cta-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    background: #C4141B;
    color: #ffffff;
    font-weight: 700;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 0.6rem 1.3rem;
    border-radius: 4px;
    text-decoration: none;
    transition: transform 0.25s ease, background 0.25s ease;
    box-sizing: border-box;
}
.blog-cta-btn:hover {
    background: #e01b23;
    transform: translateY(-2px);
    color: #ffffff;
}

/* ─── MOBILE RESPONSIVE (≤ 640px) ─── */
@media (max-width: 640px) {
  .blog-post-wrapper {
    padding-top: 100px !important;
    padding-bottom: 3rem !important;
  }
  .blog-post-container {
    padding: 0 1rem !important;
  }

  .blog-title {
    font-size: 1.45rem !important;
    line-height: 1.3 !important;
  }
  .blog-intro-text {
    font-size: 0.88rem !important;
    text-align: center !important;
  }
  .blog-main-img-box {
    margin-bottom: 1.6rem !important;
    border-radius: 8px !important;
  }
  .blog-main-img {
    max-height: 220px !important;
  }
  
  .blog-body {
    padding: 0 0.9rem !important;
  }
  .blog-body, .blog-body p {
    font-size: 0.92rem !important;
    line-height: 1.75 !important;
    text-align: justify !important;
    text-justify: inter-word !important;
  }
  .blog-body h3 {
    font-size: 1.2rem !important;
    margin: 1.8rem 0 0.8rem !important;
    text-align: left !important;
  }
  .blog-highlight-box {
    padding: 1rem 0.9rem !important;
    margin: 1.5rem 0 !important;
  }
  .blog-key-bullets li {
    font-size: 0.85rem !important;
    text-align: left !important;
  }
  .related-grid {
    grid-template-columns: 1fr !important;
  }
  .blog-cta-box {
    padding: 1.2rem 0.8rem !important;
    margin-top: 2.2rem !important;
  }
  .blog-cta-box h3 {
    font-size: 1.15rem !important;
  }
  .blog-cta-box p {
    font-size: 0.82rem !important;
    margin-bottom: 1rem !important;
    text-align: center !important;
  }
  
  .blog-cta-btn {
    font-size: 0.65rem !important;
    padding: 0.5rem 0.9rem !important;
    width: auto !important;
    max-width: 90% !important;
    display: inline-flex !important;
  }
}
</style>
</head>"""
    head = head.replace('</head>', article_css)
    
    return head, footer

ARTICLES = [
    # Wall Panels (3)
    {
        "filename": "blog-wooden-ps-charcoal-panels.html",
        "title": "The Ultimate Guide to Wooden, PS Solid, and Charcoal Wall Panels",
        "category": "Wall Panels",
        "img": "cat_panels.png",
        "subtopics": ["Wooden Wall Panels", "PS Solid Panel", "Charcoal Panels", "Bamboo Charcoal Sheets"]
    },
    {
        "filename": "blog-tv-fluted-pu-panels.html",
        "title": "Modern TV Wall Panels, Fluted Designs, and PU Panels",
        "category": "Wall Panels",
        "img": "tv_panel_showcase.png",
        "subtopics": ["TV Wall Panels", "Fluted Wall Panels", "PU Panel", "3D Wall Panel"]
    },
    {
        "filename": "blog-waterproof-pvc-wpc-marble.html",
        "title": "Innovative Waterproof, PVC, WPC, and Marble Sheet Panels",
        "category": "Wall Panels",
        "img": "tv_panel_showcase_2.png",
        "subtopics": ["Waterproof Panels", "PVC Panel", "WPC Panel", "Marble Sheet"]
    },
    # Wallpapers (3)
    {
        "filename": "blog-floral-office-geometric.html",
        "title": "Enhancing Spaces with Floral, Office, and Geometric Wallpapers",
        "category": "Wallpapers",
        "img": "cat_wallpapers.png",
        "subtopics": ["Floral Wallpapers", "Office Wallpapers", "Geometric Wallpapers", "Fabric Wallpaper", "Wall Murals"]
    },
    {
        "filename": "blog-kids-suede-vinyl.html",
        "title": "Versatile Options: Kids Wallpapers, Suede Paper, and Vinyl",
        "category": "Wallpapers",
        "img": "wallpaper_blog.png",
        "subtopics": ["Kids Wallpapers", "Suede Paper", "Vinyl Paper", "Grass Cloth Jute", "Premium Metallic"]
    },
    {
        "filename": "blog-brick-silk-customized.html",
        "title": "Luxurious Finishes: Brick & Stone Look, Silk Texture, and Customized Pictures",
        "category": "Wallpapers",
        "img": "wallpaper_showcase.png",
        "subtopics": ["Brick & Stone Look", "Silk Texture", "Non-Woven", "Customized Pictures"]
    },
    # Flooring (3)
    {
        "filename": "blog-spc-herringbone-carpet.html",
        "title": "Premium Choices: SPC, Herringbone, Carpet, and Wooden Flooring",
        "category": "Flooring",
        "img": "cat_flooring.png",
        "subtopics": ["SPC Flooring", "Herringbone Flooring", "Carpet Flooring", "Wooden Flooring"]
    },
    {
        "filename": "blog-office-gym-laminate.html",
        "title": "Durable Solutions: Office, Gym Rubber, and Laminate Flooring",
        "category": "Flooring",
        "img": "flooring_blog.png",
        "subtopics": ["Office Flooring", "Gym Rubber Flooring", "Laminate Flooring", "Waterproof Flooring"]
    },
    {
        "filename": "blog-vinyl-pvc-outdoor.html",
        "title": "Versatile Surfaces: Vinyl, PVC, Outdoor, and Artificial Grass",
        "category": "Flooring",
        "img": "flooring_showcase.png",
        "subtopics": ["Vinyl Flooring", "PVC Flooring", "Outdoor Flooring", "Artificial Grass"]
    },
    # Curtains (3)
    {
        "filename": "blog-remote-living-curtains.html",
        "title": "Elevating Homes with Remote Control and Living Room Curtains",
        "category": "Curtains",
        "img": "cat_curtains.png",
        "subtopics": ["Remote Control Curtains", "Living Room Curtains"]
    },
    {
        "filename": "blog-hotel-bedroom-curtains.html",
        "title": "Creating Ambiance: Hotel Curtains and Bedroom Curtains",
        "category": "Curtains",
        "img": "lux_living_room.png",
        "subtopics": ["Hotel Curtains", "Bedroom Curtains"]
    },
    {
        "filename": "blog-voice-app-curtains.html",
        "title": "Smart Living: Voice Controlled and App Controlled Curtains",
        "category": "Curtains",
        "img": "modern_bedroom.png",
        "subtopics": ["Voice Controlled Curtains", "App Controlled Curtains"]
    },
    # Blinds (3)
    {
        "filename": "blog-motorized-vertical-zebra.html",
        "title": "Modern Window Coverings: Motorized, Vertical, Zebra, and Roller Blinds",
        "category": "Blinds",
        "img": "cat_blinds.png",
        "subtopics": ["Motorized Blinds", "Vertical Blinds", "Zebra Blinds", "Roller Blinds"]
    },
    {
        "filename": "blog-office-outdoor-wooden.html",
        "title": "Functional Elegance: Office, Outdoor, Wooden, and Blackout Blinds",
        "category": "Blinds",
        "img": "blinds_showcase.png",
        "subtopics": ["Office Blinds", "Outdoor Blinds", "Wooden Blinds", "Blackout Blinds"]
    },
    {
        "filename": "blog-curtain-styles-sheer.html",
        "title": "A Guide to Curtain Styles, Sheer, Blackout, Pleated, and Roman Folds",
        "category": "Blinds",
        "img": "blinds_showcase_2.png",
        "subtopics": ["Curtain Styles", "Sheer", "Blackout", "Pleated", "Roman", "Ripple Fold"]
    },
    # Ceiling (3)
    {
        "filename": "blog-gypsum-false-pvc.html",
        "title": "Transforming Spaces: Gypsum, False Ceiling, and PVC Panels",
        "category": "Ceiling",
        "img": "cat_ceiling.png",
        "subtopics": ["Ceiling Borders", "Gypsum Ceiling", "False Ceiling", "Ceiling Panels", "PVC Ceiling Panels", "Wooden Ceiling"]
    },
    {
        "filename": "blog-3d-moulding-led.html",
        "title": "Modern Aesthetics: 3D Ceiling Designs, Ceiling Moulding, and LED",
        "category": "Ceiling",
        "img": "ceiling_showcase.png",
        "subtopics": ["3D Ceiling Designs", "Ceiling Moulding", "LED Ceiling Designs", "Cove Lighting"]
    },
    {
        "filename": "blog-trims-classic-modern.html",
        "title": "Finishing Touches: Mouldings, Trims, Classic, and Modern Wall Frames",
        "category": "Ceiling",
        "img": "ceiling_showcase_2.png",
        "subtopics": ["Mouldings & Trims", "Classic Wall Frames", "Modern Wall Frames", "Panel Moulding", "Corner Moulding", "Decorative Trims", "Gold Accent Trims"]
    },
    # Wall Moulding (3)
    {
        "filename": "blog-border-skirting-interior.html",
        "title": "The Art of Detail: Border Strips, Skirting, and Living Room Interior",
        "category": "Wall Moulding",
        "img": "cat_moulding.png",
        "subtopics": ["Border Strips", "Skirting", "Interior Design", "Living Room Interior"]
    },
    {
        "filename": "blog-office-complete-commercial.html",
        "title": "Professional Spaces: Office, Commercial, and Complete Home Interior",
        "category": "Wall Moulding",
        "img": "dark_moody_interior.png",
        "subtopics": ["Office Interior", "Complete Home Interior", "Commercial Interior", "Apartment Interior"]
    },
    {
        "filename": "blog-bedroom-villa-tv.html",
        "title": "Luxury Living: Bedroom, Villa, TV Lounge Interior, and Kitchen Finishing",
        "category": "Wall Moulding",
        "img": "interior_trends.png",
        "subtopics": ["Bedroom Interior", "Villa Interior", "TV Lounge Interior", "Kitchen Finishing", "Modern Concepts"]
    }
]

SUBTOPIC_ROUTES = {
    'Premium Metallic': 'premium-metallic.html',
    'Non Woven': 'non-woven.html',
    'Non-Woven': 'non-woven.html',
    'Vinyl Paper': 'vinyl-paper.html',
    'Vinyl': 'vinyl-paper.html',
    'Suede Paper': 'suede-paper.html',
    'Silk / Texture': 'silk-texture.html',
    'Silk Texture': 'silk-texture.html',
    'Grass Cloth / Jute': 'grass-cloth-jute.html',
    'Grass Cloth Jute': 'grass-cloth-jute.html',
    'Wall Murals': 'wall-murals.html',
    'Fabric Wallpaper': 'fabric-wallpaper.html',
    'Customized Pictures': 'customized-pictures.html',
    'Kids Wallpapers': 'kids-wallpapers.html',
    'Floral Wallpapers': 'floral-wallpapers.html',
    'Geometric Wallpapers': 'geometric-wallpapers.html',
    'Brick / Stone Look': 'brick-stone-look.html',
    'Brick & Stone Look': 'brick-stone-look.html',
    'Office Wallpapers': 'office-wallpapers.html',
    'PVC Panel': 'pvc-panel.html',
    'WPC Panel': 'wpc-panel.html',
    'PS Solid Panel': 'ps-solid-panel.html',
    '3D Wall Panel': '3d-wall-panel.html',
    'PU Panel': 'pu-panel.html',
    'Marble Sheet': 'marble-sheet.html',
    'Bamboo Charcoal Sheets': 'bamboo-charcoal-sheets.html',
    'Composite Cladding': 'composite-cladding.html',
    'Fluted Wall Panels': 'fluted-wall-panels.html',
    'Wooden Wall Panels': 'wooden-wall-panels.html',
    'Charcoal Panels': 'charcoal-panels.html',
    'TV Wall Panels': 'tv-wall-panels.html',
    'Waterproof Panels': 'waterproof-panels.html',
    'PVC Ceiling Panels': 'pvc-ceiling-panels.html',
    'False Ceiling': 'false-ceiling.html',
    'Wooden Ceiling': 'wooden-ceiling.html',
    'Gypsum Ceiling': 'gypsum-ceiling.html',
    '3D Ceiling Designs': '3d-ceiling-designs.html',
    'LED Ceiling Designs': 'led-ceiling-designs.html',
    'Ceiling Borders': 'ceiling-borders.html',
    'Ceiling Panels': 'ceiling-panels.html',
    'Cove Lighting': 'cove-lighting.html',
    'Modern Concepts': 'modern-concepts.html',
    'Roller Blinds': 'roller-blinds.html',
    'Zebra Blinds': 'zebra-blinds.html',
    'Wooden Blinds': 'wooden-blinds.html',
    'Vertical Blinds': 'vertical-blinds.html',
    'Roman Blinds': 'roman.html',
    'Roman': 'roman.html',
    'Blackout Blinds': 'blackout-blinds.html',
    'Office Blinds': 'office-blinds.html',
    'Printed Blinds': 'printed-blinds.html',
    'Motorized Blinds': 'motorized-blinds.html',
    'Outdoor Blinds': 'outdoor-blinds.html',
    'Wall Moulding': 'wall-moulding.html',
    'Mouldings & Trims': 'wall-moulding.html',
    'Ceiling Moulding': 'ceiling-moulding.html',
    'Decorative Trims': 'decorative-trims.html',
    'Panel Moulding': 'panel-moulding.html',
    'Classic Wall Frames': 'classic-wall-frames.html',
    'Modern Wall Frames': 'modern-wall-frames.html',
    'Corner Moulding': 'corner-moulding.html',
    'Skirting': 'skirting.html',
    'Border Strips': 'border-strips.html',
    'Gold Accent Trims': 'gold-accent-trims.html',
    'Wooden Flooring': 'wooden-flooring.html',
    'Vinyl Flooring': 'vinyl-flooring.html',
    'SPC Flooring': 'spc-flooring.html',
    'Laminate Flooring': 'laminate-flooring.html',
    'PVC Flooring': 'pvc-flooring.html',
    'Herringbone Flooring': 'herringbone-flooring.html',
    'Carpet Flooring': 'carpet-flooring.html',
    'Artificial Grass': 'artificial-grass.html',
    'Gym / Rubber Flooring': 'gym-rubber-flooring.html',
    'Gym Rubber Flooring': 'gym-rubber-flooring.html',
    'Outdoor Flooring': 'outdoor-flooring.html',
    'Waterproof Flooring': 'waterproof-flooring.html',
    'Office Flooring': 'office-flooring.html',
    'Sheer': 'sheer.html',
    'Blackout': 'blackout.html',
    'Ripple Fold': 'ripple-fold.html',
    'Pleated': 'pleated.html',
    'Smart Curtain Tracks': 'smart-tracks.html',
    'Remote Control Curtains': 'remote-control-curtains.html',
    'App Controlled Curtains': 'app-controlled-curtains.html',
    'Voice Controlled Curtains': 'voice-controlled-curtains.html',
    'Hotel Curtains': 'hotel-curtains.html',
    'Bedroom Curtains': 'bedroom-curtains.html',
    'Living Room Curtains': 'living-room-curtains.html',
    'Complete Home Interior': 'complete-home-interior.html',
    'Apartment Interior': 'apartment-interior.html',
    'Villa Interior': 'villa-interior.html',
    'Office Interior': 'office-interior.html',
    'Commercial Interior': 'commercial-interior.html',
    'Bedroom Interior': 'bedroom-interior.html',
    'Living Room Interior': 'living-room-interior.html',
    'TV Lounge Interior': 'tv-lounge-interior.html',
    'Kitchen Finishing': 'kitchen-finishing.html',
    'Full Renovation': 'full-renovation.html',
    'Interior Consultation': 'interior-consultation.html',
    'Installation Services': 'installation-services.html'
}

INTRO_TEXT = "When designing premium commercial and residential spaces in Rawalpindi and Islamabad, selecting the right materials and decor strategies is absolutely crucial. The modern interior design landscape demands a delicate balance of unparalleled aesthetics, profound durability, and environmental adaptability. In this comprehensive guide, we will explore the intricate details and immense benefits of {subtopics}, providing you with expert insights to elevate your space. Whether you are aiming for a minimalist modern look, a classic traditional vibe, or a cutting-edge smart home environment, understanding these elements will fundamentally transform your approach to interior decor.\n\n"

SUBTOPIC_TEXT = "### Exploring {subtopic_linked}\n\nThe application and design theory behind {subtopic_linked} has evolved dramatically over the last few years. Homeowners and top-tier designers in the twin cities are increasingly turning to {subtopic_linked} to create striking focal points and solve complex architectural challenges. The beauty of {subtopic_linked} lies in its profound versatility and structural integrity. Not only does it offer an immediate visual upgrade, but it also provides long-lasting functional benefits that are essential for enduring luxury.\n\nFurthermore, when considering the maintenance and lifecycle of {subtopic_linked}, you will find it remarkably efficient. Premium materials demand less intense upkeep while retaining their factory-fresh appearance for years. This is especially vital in high-traffic areas or homes with active families. By prioritizing high-grade {subtopic_linked}, you are not just decorating a wall or floor; you are actively engineering a superior living experience.\n\n"

OUTRO_TEXT = "### Conclusion\n\nTo conclude, integrating {subtopics} into your interior design strategy is a guaranteed path to achieving exceptional elegance and sustained functionality. The choices you make today regarding these critical decor elements will define the atmosphere and quality of your space for decades to come. At Wall & Floor, we are deeply committed to providing only the highest caliber of materials and flawless execution for our clients in Rawalpindi, Islamabad, and beyond."

def get_related_articles(current_filename, articles):
    current_art = next(a for a in articles if a['filename'] == current_filename)
    same_cat = [a for a in articles if a['category'] == current_art['category'] and a['filename'] != current_filename]
    other_cat = [a for a in articles if a['category'] != current_art['category']]
    
    related = same_cat + other_cat
    return related[:3]

def slugify(text):
    return re.sub(r'[^a-zA-Z0-9]+', '-', text.lower()).strip('-')

def generate_article_html(head, footer, article, all_articles):
    subtopics_plain = article['subtopics']
    subtopics_str_plain = ", ".join(subtopics_plain[:-1]) + ", and " + subtopics_plain[-1] if len(subtopics_plain) > 1 else subtopics_plain[0]

    # Inject OpenGraph Meta Tags & BlogPosting Schema
    og_meta = f'''
<!-- OpenGraph Social SEO & Schema -->
<meta property="og:type" content="article" />
<meta property="og:title" content="{article['title']}" />
<meta property="og:description" content="Discover professional design insights and expert implementation strategies for {subtopics_str_plain} in modern Pakistani homes." />
<meta property="og:image" content="https://www.wallnfloor.com/assets/{article['img']}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{article['title']}" />
<meta name="twitter:description" content="Discover professional design insights for {subtopics_str_plain}." />
<meta name="twitter:image" content="https://www.wallnfloor.com/assets/{article['img']}" />

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "{article['title']}",
  "image": "https://www.wallnfloor.com/assets/{article['img']}",
  "author": {{
    "@type": "Organization",
    "name": "Wall & Floor Home Interior"
  }},
  "publisher": {{
    "@type": "Organization",
    "name": "Wall & Floor",
    "logo": {{
      "@type": "ImageObject",
      "url": "https://www.wallnfloor.com/assets/mark-dark.png"
    }}
  }},
  "datePublished": "2026-01-15",
  "description": "Discover professional design insights and expert implementation strategies for {subtopics_str_plain} in modern Pakistani homes."
}}
</script>
</head>
'''
    html = head.replace('</head>', og_meta)
    
    global_back_btn = '''
    <a href="blog.html" aria-label="Go Back to All Blogs" class="wf-global-back-btn" style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="15 18 9 12 15 6"/></svg>
    </a>
    '''
    
    footer_with_back = global_back_btn + footer
    
    subtopics_linked_list = []
    for sub in article['subtopics']:
        route = SUBTOPIC_ROUTES.get(sub)
        if route:
            subtopics_linked_list.append(f'<a href="{route}">{sub}</a>')
        else:
            subtopics_linked_list.append(sub)
            
    if len(subtopics_linked_list) > 1:
        subtopics_str = ", ".join(subtopics_linked_list[:-1]) + ", and " + subtopics_linked_list[-1]
    else:
        subtopics_str = subtopics_linked_list[0]
        
    bullets_html = f'''
    <ul class="blog-key-bullets">
        <li><span class="red-dash">—</span> Elevate overall room aesthetics and property value with premium {article['category']}</li>
        <li><span class="red-dash">—</span> Ensure long-lasting durability, climate resistance, and effortless maintenance</li>
        <li><span class="red-dash">—</span> Professional installation solutions tailored for Rawalpindi & Islamabad</li>
    </ul>
    '''
    
    # Table of Contents (TOC) Links
    toc_links_html = ""
    for sub in article['subtopics']:
        slug = slugify(f"Exploring {sub}")
        toc_links_html += f'<li><a href="#{slug}">Exploring {sub}</a></li>\n'
    toc_links_html += '<li><a href="#conclusion">Conclusion</a></li>\n'

    toc_box_html = f'''
    <div class="blog-toc-box">
        <h4 class="blog-toc-heading">Table of Contents</h4>
        <ul class="blog-toc-list">
            {toc_links_html}
        </ul>
    </div>
    '''

    html += f'''
    <section class="blog-post-wrapper">
        <div class="blog-post-container">
            
            <!-- Header Section -->
            <div class="blog-header">
                <h1 class="blog-title">{article['title']}</h1>
                <p class="blog-intro-text">Discover professional design insights and expert implementation strategies for {subtopics_str} in modern Pakistani homes and commercial spaces.</p>
            </div>
            
            <!-- Main Hero Image -->
            <div class="blog-main-img-box">
                <img src="assets/{article['img']}" alt="{article['title']}" class="blog-main-img">
            </div>
            
            <!-- Key Takeaways Highlight Box -->
            <div class="blog-highlight-box">
                <h4>Key Takeaways</h4>
                {bullets_html}
            </div>

            <!-- Table of Contents -->
            {toc_box_html}
            
            <!-- Article Body -->
            <div class="blog-body">
    '''
    
    content = INTRO_TEXT.format(subtopics=subtopics_str)
    for sub in article['subtopics']:
        route = SUBTOPIC_ROUTES.get(sub)
        sub_linked = f'<a href="{route}">{sub}</a>' if route else sub
        slug = slugify(f"Exploring {sub}")
        content += f'<h3 id="{slug}">Exploring {sub_linked}</h3>\n\n'
        content += f"The application and design theory behind {sub_linked} has evolved dramatically over the last few years. Homeowners and top-tier designers in the twin cities are increasingly turning to {sub_linked} to create striking focal points and solve complex architectural challenges. The beauty of {sub_linked} lies in its profound versatility and structural integrity. Not only does it offer an immediate visual upgrade, but it also provides long-lasting functional benefits that are essential for enduring luxury.\n\nFurthermore, when considering the maintenance and lifecycle of {sub_linked}, you will find it remarkably efficient. Premium materials demand less intense upkeep while retaining their factory-fresh appearance for years. This is especially vital in high-traffic areas or homes with active families. By prioritizing high-grade {sub_linked}, you are not just decorating a wall or floor; you are actively engineering a superior living experience.\n\n"

    content += '<h3 id="conclusion">Conclusion</h3>\n\n'
    content += OUTRO_TEXT.format(subtopics=subtopics_str).replace('### Conclusion\n\n', '')
    
    content = content.replace('\n\n', '</p><p>')
    content = '<p>' + content + '</p>'
    
    html += content
    
    related_articles = get_related_articles(article['filename'], all_articles)
    related_cards_html = ""
    for rel in related_articles:
        related_cards_html += f'''
        <a href="{rel['filename']}" class="related-card">
            <img src="assets/{rel['img']}" alt="{rel['title']}" class="related-card-img">
            <div class="related-card-content">
                <span class="related-card-cat">{rel['category']}</span>
                <h4 class="related-card-title">{rel['title']}</h4>
            </div>
        </a>
        '''
        
    html += f'''
            </div>
            
            <!-- Related Articles Internal Links -->
            <div class="related-articles-section">
                <h3 class="related-articles-heading">Related Articles</h3>
                <div class="related-grid">
                    {related_cards_html}
                </div>
            </div>

            <!-- Compact Interactive CTA Banner -->
            <div class="blog-cta-box">
                <h3>Transform Your Space with Wall & Floor</h3>
                <p>Ready to upgrade your home or office with premium {article['category']}? Contact our expert interior design team for a free consultation today.</p>
                <a href="https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20read%20your%20article%20on%20{article['category']}%20and%20would%20like%20a%20free%20consultation." target="_blank" rel="noopener" class="blog-cta-btn">
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
                    Get Free WhatsApp Quote
                </a>
            </div>

        </div>
    </section>
    '''
    
    html += footer_with_back
    return html

def main():
    head, footer = get_template()
    
    for article in ARTICLES:
        html = generate_article_html(head, footer, article, ARTICLES)
        with open(article['filename'], 'w', encoding='utf-8') as f:
            f.write(html)
            
    print("Successfully upgraded all 21 blog posts with BlogPosting Schema, OpenGraph Social Meta Tags, Table of Contents (TOC), and anchor links!")

if __name__ == '__main__':
    main()
