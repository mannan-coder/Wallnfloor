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

    # Fix active state in header (Switch from Contact Us to Blog)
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
    
    # Inject responsive blog post custom CSS
    post_css = """
<style>
html { scroll-behavior: smooth; }

.blog-article-section {
    padding-top: 140px;
    padding-bottom: 6rem;
    background: var(--bg-deep);
}

.blog-article-container {
    max-width: 850px;
    margin: 0 auto;
    padding: 0 1.5rem;
    box-sizing: border-box;
}

.blog-article-header {
    margin-bottom: 2.5rem;
    text-align: center;
}

.blog-article-cat {
    font-family: var(--font-serif);
    font-size: 0.85rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--accent-gold);
    font-weight: 600;
    display: inline-block;
    margin-bottom: 0.5rem;
}

.blog-article-title {
    font-family: var(--font-display);
    font-size: clamp(1.8rem, 4.5vw, 3.2rem);
    color: #ffffff;
    margin: 0.5rem 0 1rem;
    line-height: 1.25;
    text-align: center;
}

.blog-article-img-wrapper {
    width: 100%;
    margin-bottom: 3rem;
    text-align: center;
}

.blog-article-img {
    width: 100%;
    max-width: 100%;
    height: auto;
    max-height: 480px;
    object-fit: cover;
    border-radius: 12px;
    border: 1px solid rgba(212,163,74,0.2);
    display: block;
    margin: 0 auto;
}

.blog-article-body {
    font-size: 1.05rem;
    color: var(--text-dim);
    line-height: 1.85;
    text-align: justify;
    text-justify: inter-word;
}

.blog-article-body p {
    margin-bottom: 1.6rem;
    text-align: justify;
    text-justify: inter-word;
}

.blog-article-body h3 {
    font-family: var(--font-display);
    font-size: 1.75rem;
    color: #ffffff;
    margin: 2.8rem 0 1.2rem;
    text-align: left;
    border-bottom: 1px solid rgba(212,163,74,0.25);
    padding-bottom: 0.4rem;
}

/* ─── MOBILE RESPONSIVE (≤ 640px) ─── */
@media (max-width: 640px) {
  .blog-article-section {
    padding-top: 95px !important;
    padding-bottom: 3.5rem !important;
  }
  .blog-article-container {
    padding: 0 1rem !important;
  }
  .blog-article-header {
    margin-bottom: 1.5rem !important;
  }
  .blog-article-title {
    font-size: 1.6rem !important;
    line-height: 1.3 !important;
  }
  .blog-article-img-wrapper {
    margin-bottom: 2rem !important;
  }
  .blog-article-img {
    border-radius: 8px !important;
    max-height: 260px !important;
  }
  .blog-article-body {
    font-size: 0.95rem !important;
    line-height: 1.75 !important;
  }
  .blog-article-body h3 {
    font-size: 1.35rem !important;
    margin: 2rem 0 1rem !important;
  }
}
</style>
</head>"""
    head = head.replace('</head>', post_css)
    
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
        "img": "cat_panels.png",
        "subtopics": ["TV Wall Panels", "Fluted Wall Panels", "PU Panel", "3D Wall Panel"]
    },
    {
        "filename": "blog-waterproof-pvc-wpc-marble.html",
        "title": "Innovative Waterproof, PVC, WPC, and Marble Sheet Panels",
        "category": "Wall Panels",
        "img": "cat_panels.png",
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
        "img": "cat_wallpapers.png",
        "subtopics": ["Kids Wallpapers", "Suede Paper", "Vinyl Paper", "Grass Cloth Jute", "Premium Metallic"]
    },
    {
        "filename": "blog-brick-silk-customized.html",
        "title": "Luxurious Finishes: Brick & Stone Look, Silk Texture, and Customized Pictures",
        "category": "Wallpapers",
        "img": "cat_wallpapers.png",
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
        "img": "cat_flooring.png",
        "subtopics": ["Office Flooring", "Gym Rubber Flooring", "Laminate Flooring", "Waterproof Flooring"]
    },
    {
        "filename": "blog-vinyl-pvc-outdoor.html",
        "title": "Versatile Surfaces: Vinyl, PVC, Outdoor, and Artificial Grass",
        "category": "Flooring",
        "img": "cat_flooring.png",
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
        "img": "cat_curtains.png",
        "subtopics": ["Hotel Curtains", "Bedroom Curtains"]
    },
    {
        "filename": "blog-voice-app-curtains.html",
        "title": "Smart Living: Voice Controlled and App Controlled Curtains",
        "category": "Curtains",
        "img": "cat_curtains.png",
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
        "img": "cat_blinds.png",
        "subtopics": ["Office Blinds", "Outdoor Blinds", "Wooden Blinds", "Blackout Blinds"]
    },
    {
        "filename": "blog-curtain-styles-sheer.html",
        "title": "A Guide to Curtain Styles, Sheer, Blackout, Pleated, and Roman Folds",
        "category": "Blinds",
        "img": "cat_blinds.png",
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
        "img": "cat_ceiling.png",
        "subtopics": ["3D Ceiling Designs", "Ceiling Moulding", "LED Ceiling Designs", "Cove Lighting"]
    },
    {
        "filename": "blog-trims-classic-modern.html",
        "title": "Finishing Touches: Mouldings, Trims, Classic, and Modern Wall Frames",
        "category": "Ceiling",
        "img": "cat_ceiling.png",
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
        "img": "cat_moulding.png",
        "subtopics": ["Office Interior", "Complete Home Interior", "Commercial Interior", "Apartment Interior"]
    },
    {
        "filename": "blog-bedroom-villa-tv.html",
        "title": "Luxury Living: Bedroom, Villa, TV Lounge Interior, and Kitchen Finishing",
        "category": "Wall Moulding",
        "img": "cat_moulding.png",
        "subtopics": ["Bedroom Interior", "Villa Interior", "TV Lounge Interior", "Kitchen Finishing", "Modern Concepts"]
    }
]

INTRO_TEXT = "When designing premium commercial and residential spaces in Rawalpindi and Islamabad, selecting the right materials and decor strategies is absolutely crucial. The modern interior design landscape demands a delicate balance of unparalleled aesthetics, profound durability, and environmental adaptability. In this comprehensive guide, we will explore the intricate details and immense benefits of {subtopics}, providing you with expert insights to elevate your space. Whether you are aiming for a minimalist modern look, a classic traditional vibe, or a cutting-edge smart home environment, understanding these elements will fundamentally transform your approach to interior decor. We at Wall & Floor have spent decades perfecting the art of luxury execution, and we are thrilled to share our deep industry knowledge with you. Read on to discover how these specific materials and concepts can redefine the very essence of your living or working environment, ensuring a flawless finish that stands the test of time while impressing every guest or client that walks through your doors.\n\n"

SUBTOPIC_TEXT = "### Exploring {subtopic}\n\nThe application and design theory behind {subtopic} has evolved dramatically over the last few years. Homeowners and top-tier designers in the twin cities are increasingly turning to {subtopic} to create striking focal points and solve complex architectural challenges. The beauty of {subtopic} lies in its profound versatility and structural integrity. Not only does it offer an immediate visual upgrade, but it also provides long-lasting functional benefits that are essential for enduring luxury. From enhancing acoustic properties to providing excellent resistance against local climate variations, {subtopic} is an investment that consistently delivers massive returns in both comfort and property value. Our installation teams have mastered the meticulous techniques required for {subtopic}, ensuring a seamless, breathtaking finish. When integrated properly with your existing lighting and furniture layout, {subtopic} acts as a powerful catalyst, unifying the entire room's design language into a single, cohesive masterpiece of modern living.\n\nFurthermore, when considering the maintenance and lifecycle of {subtopic}, you will find it remarkably efficient. Premium materials demand less intense upkeep while retaining their factory-fresh appearance for years. This is especially vital in high-traffic areas or homes with active families. By prioritizing high-grade {subtopic}, you are not just decorating a wall or floor; you are actively engineering a superior living experience. The tactile feedback, the precise visual lines, and the overall atmospheric enhancement provided by {subtopic} cannot be overstated. It is these carefully curated details that truly distinguish a basic renovation from a Wall & Floor signature interior. As we continue to push the boundaries of bespoke design, {subtopic} remains a cornerstone of our most successful and highly praised residential and commercial projects across Pakistan.\n\n"

OUTRO_TEXT = "### Conclusion\n\nTo conclude, integrating {subtopics} into your interior design strategy is a guaranteed path to achieving exceptional elegance and sustained functionality. The choices you make today regarding these critical decor elements will define the atmosphere and quality of your space for decades to come. At Wall & Floor, we are deeply committed to providing only the highest caliber of materials and flawless execution for our clients in Rawalpindi, Islamabad, and beyond. We invite you to visit our showroom to experience these premium textures and innovative designs firsthand. Let our expert team guide you through the nuanced process of selecting and installing the perfect solutions for your unique vision. Your dream space is closer than you think, and with the right approach to {subtopics}, it will undoubtedly exceed your loftiest expectations."

def generate_article_html(head, footer, article):
    html = head
    html += f'''
    <section class="blog-article-section">
        <div class="blog-article-container">
            <div class="blog-article-header">
                <span class="blog-article-cat">{article['category']}</span>
                <h1 class="blog-article-title">{article['title']}</h1>
            </div>
            
            <div class="blog-article-img-wrapper">
                <img src="assets/{article['img']}" alt="{article['title']}" class="blog-article-img">
            </div>
            
            <div class="blog-article-body">
    '''
    
    subtopics_str = ", ".join(article['subtopics'][:-1]) + ", and " + article['subtopics'][-1] if len(article['subtopics']) > 1 else article['subtopics'][0]
    
    # 1. Intro
    content = INTRO_TEXT.format(subtopics=subtopics_str)
    
    # 2. Body sections
    for sub in article['subtopics']:
        content += SUBTOPIC_TEXT.format(subtopic=sub)
        
    # 3. Outro
    content += OUTRO_TEXT.format(subtopics=subtopics_str)
    
    # Markdown conversion
    content = re.sub(r'### (.*)\n', r'<h3>\1</h3>', content)
    content = content.replace('\n\n', '</p><p>')
    content = '<p>' + content + '</p>'
    
    html += content
    html += '''
            </div>
        </div>
    </section>
    '''
    html += footer
    return html

def main():
    head, footer = get_template()
    
    for article in ARTICLES:
        html = generate_article_html(head, footer, article)
        with open(article['filename'], 'w', encoding='utf-8') as f:
            f.write(html)
            
    print("Updated all 21 blog post HTML files with fully responsive & justified layout.")

if __name__ == '__main__':
    main()
