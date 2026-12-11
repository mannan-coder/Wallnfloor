import os
import re
import random

def get_template():
    with open('contact-us.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    s_idx = html.find('<section')
    f_idx = html.find('<!-- FOOTER -->')
    head = html[:s_idx]
    footer = html[f_idx:]
    
    # Fix active state in header (Switch from Contact Us to Blog)
    # 1. Make all inactive
    head = re.sub(r'color:var\(--accent-gold\);', 'color:var(--text-dim);', head)
    def ensure_hover(m):
        a_tag = m.group(0)
        if 'style-hover' not in a_tag:
            return a_tag.replace('>', ' style-hover="color:var(--accent-gold);">', 1)
        return a_tag
    head = re.sub(r'<a[^>]+>', ensure_hover, head)
    
    # 2. Make Blog active
    def make_active(m):
        a_tag = m.group(0)
        a_tag = a_tag.replace('color:var(--text-dim);', 'color:var(--accent-gold);')
        a_tag = re.sub(r'\s*style-hover="[^"]+"', '', a_tag)
        return a_tag
    head = re.sub(r'<a href="blog.html"[^>]*>', make_active, head)
    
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

INTRO_TEXT = "When designing premium commercial and residential spaces in Rawalpindi and Islamabad, selecting the right materials and decor strategies is absolutely crucial. The modern interior design landscape demands a delicate balance of unparalleled aesthetics, profound durability, and environmental adaptability. In this comprehensive guide, we will explore the intricate details and immense benefits of {subtopics}, providing you with expert insights to elevate your space. Whether you are aiming for a minimalist modern look, a classic traditional vibe, or a cutting-edge smart home environment, understanding these elements will fundamentally transform your approach to interior decor. We at Wall & Floor have spent decades perfecting the art of luxury execution, and we are thrilled to share our deep industry knowledge with you. Read on to discover how these specific materials and concepts can redefine the very essence of your living or working environment, ensuring a flawless finish that stands the test of time while impressing every guest or client that walks through your doors. \n\n"

SUBTOPIC_TEXT = "### Exploring {subtopic}\n\nThe application and design theory behind {subtopic} has evolved dramatically over the last few years. Homeowners and top-tier designers in the twin cities are increasingly turning to {subtopic} to create striking focal points and solve complex architectural challenges. The beauty of {subtopic} lies in its profound versatility and structural integrity. Not only does it offer an immediate visual upgrade, but it also provides long-lasting functional benefits that are essential for enduring luxury. From enhancing acoustic properties to providing excellent resistance against local climate variations, {subtopic} is an investment that consistently delivers massive returns in both comfort and property value. Our installation teams have mastered the meticulous techniques required for {subtopic}, ensuring a seamless, breathtaking finish. When integrated properly with your existing lighting and furniture layout, {subtopic} acts as a powerful catalyst, unifying the entire room's design language into a single, cohesive masterpiece of modern living. \n\nFurthermore, when considering the maintenance and lifecycle of {subtopic}, you will find it remarkably efficient. Premium materials demand less intense upkeep while retaining their factory-fresh appearance for years. This is especially vital in high-traffic areas or homes with active families. By prioritizing high-grade {subtopic}, you are not just decorating a wall or floor; you are actively engineering a superior living experience. The tactile feedback, the precise visual lines, and the overall atmospheric enhancement provided by {subtopic} cannot be overstated. It is these carefully curated details that truly distinguish a basic renovation from a Wall & Floor signature interior. As we continue to push the boundaries of bespoke design, {subtopic} remains a cornerstone of our most successful and highly praised residential and commercial projects across Pakistan.\n\n"

OUTRO_TEXT = "### Conclusion\n\nTo conclude, integrating {subtopics} into your interior design strategy is a guaranteed path to achieving exceptional elegance and sustained functionality. The choices you make today regarding these critical decor elements will define the atmosphere and quality of your space for decades to come. At Wall & Floor, we are deeply committed to providing only the highest caliber of materials and flawless execution for our clients in Rawalpindi, Islamabad, and beyond. We invite you to visit our showroom to experience these premium textures and innovative designs firsthand. Let our expert team guide you through the nuanced process of selecting and installing the perfect solutions for your unique vision. Your dream space is closer than you think, and with the right approach to {subtopics}, it will undoubtedly exceed your loftiest expectations."

def generate_article_html(head, footer, article):
    html = head
    html += f'''
    <section style="padding-top:140px; padding-bottom:6rem; background:var(--bg-deep);">
        <div style="max-width:800px; margin:0 auto; padding:0 1.5rem;">
            <div style="margin-bottom:3rem; text-align:center;">
                <span style="font-family:var(--font-serif); font-size:0.8rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); font-weight:600;">{article['category']}</span>
                <h1 style="font-family:var(--font-display); font-size:clamp(2rem, 4vw, 3.5rem); color:var(--text-strong); margin:1rem 0; line-height:1.2;">{article['title']}</h1>
            </div>
            
            <img src="assets/{article['img']}" alt="{article['title']}" style="width:100%; height:auto; border-radius:12px; margin-bottom:3rem; border:1px solid rgba(212,163,74,0.2);">
            
            <div style="font-size:1.05rem; color:var(--text-dim); line-height:1.8;">
    '''
    
    subtopics_str = ", ".join(article['subtopics'][:-1]) + ", and " + article['subtopics'][-1] if len(article['subtopics']) > 1 else article['subtopics'][0]
    
    # 1. Intro
    content = INTRO_TEXT.format(subtopics=subtopics_str)
    
    # 2. Body sections
    for sub in article['subtopics']:
        content += SUBTOPIC_TEXT.format(subtopic=sub)
        
    # 3. Outro
    content += OUTRO_TEXT.format(subtopics=subtopics_str)
    
    # Simple markdown to HTML conversion for ###
    content = re.sub(r'### (.*)\n', r'<h3 style="font-family:var(--font-display); font-size:1.8rem; color:var(--text-strong); margin:2.5rem 0 1rem;">\1</h3>', content)
    content = content.replace('\n\n', '</p><p style="margin-bottom:1.5rem;">')
    content = '<p style="margin-bottom:1.5rem;">' + content + '</p>'
    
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
    
    # 1. Generate 21 HTML files
    for article in ARTICLES:
        html = generate_article_html(head, footer, article)
        with open(article['filename'], 'w', encoding='utf-8') as f:
            f.write(html)
            
    print("Generated 21 article HTML files.")
    
    # 2. Inject article cards into blog.html
    with open('blog.html', 'r', encoding='utf-8') as f:
        blog_html = f.read()
        
    # Find the grid div
    grid_start = blog_html.find('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">')
    if grid_start != -1:
        grid_end = blog_html.find('</div>\n        </div>\n    </section>', grid_start)
        
        cards_html = ""
        for art in ARTICLES:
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
            cards_html += card
            
        # Replace old grid contents
        new_blog = blog_html[:grid_start + len('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2.5rem;">')] + cards_html + blog_html[grid_end:]
        with open('blog.html', 'w', encoding='utf-8') as f:
            f.write(new_blog)
        print("Injected 21 article cards into blog.html.")

if __name__ == '__main__':
    main()
