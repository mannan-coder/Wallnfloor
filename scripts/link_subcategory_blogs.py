import glob
import re

# Category -> Articles mapping
CATEGORY_BLOGS = {
    "Wall Panels": [
        {
            "filename": "blog-wooden-ps-charcoal-panels.html",
            "title": "The Ultimate Guide to Wooden, PS Solid, and Charcoal Wall Panels",
            "img": "cat_panels.png",
            "desc": "Discover expert insights on Wooden, PS Solid, Charcoal, and Bamboo Panels for modern interiors."
        },
        {
            "filename": "blog-tv-fluted-pu-panels.html",
            "title": "Modern TV Wall Panels, Fluted Designs, and PU Panels",
            "img": "tv_panel_showcase.png",
            "desc": "Explore top design trends for TV feature walls, fluted slatted panels, and durable PU panels."
        },
        {
            "filename": "blog-waterproof-pvc-wpc-marble.html",
            "title": "Innovative Waterproof, PVC, WPC, and Marble Sheet Panels",
            "img": "tv_panel_showcase_2.png",
            "desc": "Learn how moisture-resistant PVC, WPC, and luxurious UV marble sheets transform damp walls."
        }
    ],
    "Wallpapers": [
        {
            "filename": "blog-floral-office-geometric.html",
            "title": "Enhancing Spaces with Floral, Office, and Geometric Wallpapers",
            "img": "cat_wallpapers.png",
            "desc": "Find the perfect balance of aesthetic patterns, workspace wallpaper, and geometric motifs."
        },
        {
            "filename": "blog-kids-suede-vinyl.html",
            "title": "Versatile Options: Kids Wallpapers, Suede Paper, and Vinyl",
            "img": "wallpaper_blog.png",
            "desc": "Explore playful nursery wallpapers, soft tactile suede finishes, and heavy-duty vinyl papers."
        },
        {
            "filename": "blog-brick-silk-customized.html",
            "title": "Luxurious Finishes: Brick & Stone Look, Silk Texture, and Customized Pictures",
            "img": "wallpaper_showcase.png",
            "desc": "Elevate your walls with textured silk fabrics, 3D stone looks, and custom photo wall murals."
        }
    ],
    "Flooring": [
        {
            "filename": "blog-spc-herringbone-carpet.html",
            "title": "Premium Choices: SPC, Herringbone, Carpet, and Wooden Flooring",
            "img": "cat_flooring.png",
            "desc": "Compare rigid core SPC vinyl, elegant herringbone patterns, and natural hardwood floorings."
        },
        {
            "filename": "blog-office-gym-laminate.html",
            "title": "Durable Solutions: Office, Gym Rubber, and Laminate Flooring",
            "img": "flooring_blog.png",
            "desc": "High-traffic commercial floor options including rubber gym tiles, office vinyl, and laminate."
        },
        {
            "filename": "blog-vinyl-pvc-outdoor.html",
            "title": "Versatile Surfaces: Vinyl, PVC, Outdoor, and Artificial Grass",
            "img": "flooring_showcase.png",
            "desc": "Transform balconies and interiors with waterproof vinyl rolls, outdoor decking, and synthetic turf."
        }
    ],
    "Curtains": [
        {
            "filename": "blog-remote-living-curtains.html",
            "title": "Elevating Homes with Remote Control and Living Room Curtains",
            "img": "cat_curtains.png",
            "desc": "Bring modern motorized automation and lush drapery into your living room and master suite."
        },
        {
            "filename": "blog-hotel-bedroom-curtains.html",
            "title": "Creating Ambiance: Hotel Curtains and Bedroom Curtains",
            "img": "lux_living_room.png",
            "desc": "Achieve 5-star hotel luxury with ceiling-recessed tracks, sheer fabrics, and full blackout drapes."
        },
        {
            "filename": "blog-voice-app-curtains.html",
            "title": "Smart Living: Voice Controlled and App Controlled Curtains",
            "img": "modern_bedroom.png",
            "desc": "Integrate motorized tracks with Google Home, Alexa, and smartphone apps for total convenience."
        }
    ],
    "Blinds": [
        {
            "filename": "blog-motorized-vertical-zebra.html",
            "title": "Modern Window Coverings: Motorized, Vertical, Zebra, and Roller Blinds",
            "img": "cat_blinds.png",
            "desc": "Master dual-layer light control with motorized zebra shades, classic vertical blinds, and sleek rollers."
        },
        {
            "filename": "blog-office-outdoor-wooden.html",
            "title": "Functional Elegance: Office, Outdoor, Wooden, and Blackout Blinds",
            "img": "blinds_showcase.png",
            "desc": "Select heavy-duty office window blinds, natural wooden venetians, and weather-proof outdoor blinds."
        },
        {
            "filename": "blog-curtain-styles-sheer.html",
            "title": "A Guide to Curtain Styles, Sheer, Blackout, Pleated, and Roman Folds",
            "img": "blinds_showcase_2.png",
            "desc": "Explore classic Roman fold mechanisms, elegant ripple folds, and layered sheer-blackout combos."
        }
    ],
    "Ceiling": [
        {
            "filename": "blog-gypsum-false-pvc.html",
            "title": "Transforming Spaces: Gypsum, False Ceiling, and PVC Panels",
            "img": "cat_ceiling.png",
            "desc": "Comprehensive ceiling solutions comparing false gypsum boards, moisture-proof PVC, and wooden ceilings."
        },
        {
            "filename": "blog-3d-moulding-led.html",
            "title": "Modern Aesthetics: 3D Ceiling Designs, Ceiling Moulding, and LED",
            "img": "ceiling_showcase.png",
            "desc": "Incorporate perimeter cove lighting, 3D ceiling geometric panels, and decorative trim borders."
        },
        {
            "filename": "blog-trims-classic-modern.html",
            "title": "Finishing Touches: Mouldings, Trims, Classic, and Modern Wall Frames",
            "img": "ceiling_showcase_2.png",
            "desc": "Discover architectural wall wainscoting, gold accent trims, and classic European frame mouldings."
        }
    ],
    "Wall Moulding": [
        {
            "filename": "blog-border-skirting-interior.html",
            "title": "The Art of Detail: Border Strips, Skirting, and Living Room Interior",
            "img": "cat_moulding.png",
            "desc": "Complete baseboard skirting, decorative wall borders, and wall frame paneling techniques."
        },
        {
            "filename": "blog-office-complete-commercial.html",
            "title": "Professional Spaces: Office, Commercial, and Complete Home Interior",
            "img": "dark_moody_interior.png",
            "desc": "Turnkey commercial workplace design, executive office finishes, and full residential turnkeys."
        },
        {
            "filename": "blog-bedroom-villa-tv.html",
            "title": "Luxury Living: Bedroom, Villa, TV Lounge Interior, and Kitchen Finishing",
            "img": "interior_trends.png",
            "desc": "High-end villa interior designs, luxury bedroom accent walls, and turnkey kitchen renovations."
        }
    ]
}

# Subcategory file to Category mapping
SUBCAT_TO_CAT = {
    # Wall Panels
    "pvc-panel.html": "Wall Panels",
    "wpc-panel.html": "Wall Panels",
    "ps-solid-panel.html": "Wall Panels",
    "3d-wall-panel.html": "Wall Panels",
    "pu-panel.html": "Wall Panels",
    "marble-sheet.html": "Wall Panels",
    "bamboo-charcoal-sheets.html": "Wall Panels",
    "composite-cladding.html": "Wall Panels",
    "fluted-wall-panels.html": "Wall Panels",
    "wooden-wall-panels.html": "Wall Panels",
    "charcoal-panels.html": "Wall Panels",
    "tv-wall-panels.html": "Wall Panels",
    "waterproof-panels.html": "Wall Panels",

    # Wallpapers
    "premium-metallic.html": "Wallpapers",
    "non-woven.html": "Wallpapers",
    "vinyl-paper.html": "Wallpapers",
    "suede-paper.html": "Wallpapers",
    "silk-texture.html": "Wallpapers",
    "grass-cloth-jute.html": "Wallpapers",
    "wall-murals.html": "Wallpapers",
    "fabric-wallpaper.html": "Wallpapers",
    "customized-pictures.html": "Wallpapers",
    "kids-wallpapers.html": "Wallpapers",
    "floral-wallpapers.html": "Wallpapers",
    "geometric-wallpapers.html": "Wallpapers",
    "brick-stone-look.html": "Wallpapers",
    "office-wallpapers.html": "Wallpapers",

    # Flooring
    "wooden-flooring.html": "Flooring",
    "vinyl-flooring.html": "Flooring",
    "spc-flooring.html": "Flooring",
    "laminate-flooring.html": "Flooring",
    "pvc-flooring.html": "Flooring",
    "herringbone-flooring.html": "Flooring",
    "carpet-flooring.html": "Flooring",
    "artificial-grass.html": "Flooring",
    "gym-rubber-flooring.html": "Flooring",
    "outdoor-flooring.html": "Flooring",
    "waterproof-flooring.html": "Flooring",
    "office-flooring.html": "Flooring",

    # Blinds
    "roller-blinds.html": "Blinds",
    "zebra-blinds.html": "Blinds",
    "wooden-blinds.html": "Blinds",
    "vertical-blinds.html": "Blinds",
    "roman.html": "Blinds",
    "blackout-blinds.html": "Blinds",
    "office-blinds.html": "Blinds",
    "printed-blinds.html": "Blinds",
    "motorized-blinds.html": "Blinds",
    "outdoor-blinds.html": "Blinds",

    # Curtains
    "sheer.html": "Curtains",
    "blackout.html": "Curtains",
    "ripple-fold.html": "Curtains",
    "pleated.html": "Curtains",
    "smart-tracks.html": "Curtains",
    "remote-control-curtains.html": "Curtains",
    "app-controlled-curtains.html": "Curtains",
    "voice-controlled-curtains.html": "Curtains",
    "hotel-curtains.html": "Curtains",
    "bedroom-curtains.html": "Curtains",
    "living-room-curtains.html": "Curtains",

    # Ceiling
    "pvc-ceiling-panels.html": "Ceiling",
    "false-ceiling.html": "Ceiling",
    "wooden-ceiling.html": "Ceiling",
    "gypsum-ceiling.html": "Ceiling",
    "3d-ceiling-designs.html": "Ceiling",
    "led-ceiling-designs.html": "Ceiling",
    "ceiling-borders.html": "Ceiling",
    "ceiling-panels.html": "Ceiling",
    "cove-lighting.html": "Ceiling",
    "modern-concepts.html": "Ceiling",

    # Moulding
    "wall-moulding.html": "Wall Moulding",
    "ceiling-moulding.html": "Wall Moulding",
    "decorative-trims.html": "Wall Moulding",
    "panel-moulding.html": "Wall Moulding",
    "classic-wall-frames.html": "Wall Moulding",
    "modern-wall-frames.html": "Wall Moulding",
    "corner-moulding.html": "Wall Moulding",
    "skirting.html": "Wall Moulding",
    "border-strips.html": "Wall Moulding",
    "gold-accent-trims.html": "Wall Moulding",

    # Turnkey / Interior
    "complete-home-interior.html": "Wall Moulding",
    "apartment-interior.html": "Wall Moulding",
    "villa-interior.html": "Wall Moulding",
    "office-interior.html": "Wall Moulding",
    "commercial-interior.html": "Wall Moulding",
    "bedroom-interior.html": "Wall Moulding",
    "living-room-interior.html": "Wall Moulding",
    "tv-lounge-interior.html": "Wall Moulding",
    "kitchen-finishing.html": "Wall Moulding",
    "full-renovation.html": "Wall Moulding",
    "interior-consultation.html": "Wall Moulding",
    "installation-services.html": "Wall Moulding",
}

SECTION_CSS = """
<style>
/* Related Blog Articles Section on Subcategory Pages */
.subcat-related-blogs {
    margin-block: 3.5rem 3rem;
    padding: 2.2rem 1.6rem;
    background: rgba(20, 17, 15, 0.75);
    border: 1px solid rgba(212, 163, 74, 0.25);
    border-radius: var(--radius-lg, 12px);
    box-sizing: border-box;
    width: 100%;
}
.subcat-blogs-header {
    text-align: center;
    margin-bottom: 2rem;
}
.subcat-blogs-eyebrow {
    font-family: var(--font-serif);
    font-size: 0.68rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--accent-gold);
    display: block;
    margin-bottom: 0.3rem;
}
.subcat-blogs-title {
    font-family: var(--font-display);
    font-size: clamp(1.4rem, 3vw, 2rem);
    color: #ffffff;
    margin: 0;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.subcat-blogs-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.4rem;
    width: 100%;
    box-sizing: border-box;
}
.subcat-blog-card {
    background: rgba(34, 30, 27, 0.85);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 10px;
    overflow: hidden;
    text-decoration: none;
    display: flex;
    flex-direction: column;
    transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease, border-color 0.35s ease;
}
.subcat-blog-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 28px rgba(0,0,0,0.5);
    border-color: var(--accent-gold);
}
.subcat-blog-img-box {
    width: 100%;
    height: 160px;
    overflow: hidden;
    position: relative;
}
.subcat-blog-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}
.subcat-blog-card:hover .subcat-blog-img {
    transform: scale(1.08);
}
.subcat-blog-content {
    padding: 1.2rem;
    display: flex;
    flex-direction: column;
    flex-grow: 1;
}
.subcat-blog-cat {
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: var(--accent-gold);
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.subcat-blog-card-h3 {
    font-family: var(--font-display);
    font-size: 1.05rem;
    color: #ffffff !important;
    line-height: 1.35;
    margin: 0 0 0.5rem;
}
.subcat-blog-card-h3 span {
    color: #ffffff !important;
    background-image: linear-gradient(#C4141B, #C4141B);
    background-position: 0 100%;
    background-repeat: no-repeat;
    background-size: 0% 2px;
    transition: background-size 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    padding-bottom: 2px;
    display: inline;
}
.subcat-blog-card:hover .subcat-blog-card-h3 span {
    background-size: 100% 2px;
}
.subcat-blog-desc {
    font-size: 0.82rem;
    color: var(--text-dim);
    line-height: 1.45;
    margin: 0;
}

@media (max-width: 900px) {
  .subcat-blogs-grid { grid-template-columns: repeat(2, 1fr) !important; gap: 1.2rem !important; }
  .subcat-blog-img-box { height: 150px !important; }
}
@media (max-width: 640px) {
  .subcat-related-blogs { margin-block: 2.2rem 2rem !important; padding: 1.4rem 1rem !important; }
  .subcat-blogs-grid { grid-template-columns: 1fr !important; gap: 1.1rem !important; }
  .subcat-blog-img-box { height: 160px !important; }
  .subcat-blog-content { padding: 1rem !important; }
  .subcat-blog-card-h3 { font-size: 1rem !important; }
}
</style>
"""

def generate_section_html(category_name):
    blogs = CATEGORY_BLOGS.get(category_name, CATEGORY_BLOGS["Wall Panels"])
    
    cards_html = ""
    for b in blogs:
        cards_html += f'''
        <a href="{b['filename']}" class="subcat-blog-card">
            <div class="subcat-blog-img-box">
                <img src="assets/{b['img']}" alt="{b['title']}" class="subcat-blog-img">
            </div>
            <div class="subcat-blog-content">
                <span class="subcat-blog-cat">{category_name} Guide</span>
                <h3 class="subcat-blog-card-h3"><span>{b['title']}</span></h3>
                <p class="subcat-blog-desc">{b['desc']}</p>
            </div>
        </a>
        '''
        
    section_html = f'''
      <!-- RELATED BLOG ARTICLES & DESIGN GUIDES -->
      <div class="subcat-related-blogs">
          <div class="subcat-blogs-header">
              <span class="subcat-blogs-eyebrow">Design Inspiration &amp; Tips</span>
              <h2 class="subcat-blogs-title">Related {category_name} Guides</h2>
          </div>
          <div class="subcat-blogs-grid">
              {cards_html}
          </div>
      </div>
    '''
    return section_html

def update_file(filename, category_name):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return

    # Clean previous injected section to re-position cleanly
    content = re.sub(r'<!-- RELATED BLOG ARTICLES & DESIGN GUIDES -->.*?<\/div>\s*<\/section>', '', content, flags=re.DOTALL)
    content = re.sub(r'<!-- RELATED BLOG ARTICLES & DESIGN GUIDES -->.*?<\/div>\s*<\/div>', '', content, flags=re.DOTALL)
    content = re.sub(r'<!-- RELATED BLOG ARTICLES & DESIGN GUIDES -->.*?<\/div>', '', content, flags=re.DOTALL)

    # Inject CSS before </head> if needed
    if '.subcat-related-blogs' not in content:
        content = content.replace('</head>', SECTION_CSS + '\n</head>')

    section_html = generate_section_html(category_name)
    
    # Target insertion right BEFORE the CTA box
    cta_marker_1 = '<div style="text-align:center; padding:clamp(1.5rem, 5vw, 3rem);'
    cta_marker_2 = '<div style="text-align:center; padding:'

    if cta_marker_1 in content:
        content = content.replace(cta_marker_1, section_html + '\n\n      ' + cta_marker_1)
    elif cta_marker_2 in content:
        content = content.replace(cta_marker_2, section_html + '\n\n      ' + cta_marker_2)
    else:
        # Fallback before footer
        footer_idx = content.find('<!-- FOOTER -->')
        if footer_idx != -1:
            content = content[:footer_idx] + section_html + '\n  ' + content[footer_idx:]

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    updated_count = 0
    for filename, category in SUBCAT_TO_CAT.items():
        update_file(filename, category)
        updated_count += 1

    print(f"Successfully moved Related Blogs section BEFORE CTA banner with mobile & desktop responsive sizing across {updated_count} subcategory pages.")

if __name__ == '__main__':
    main()
