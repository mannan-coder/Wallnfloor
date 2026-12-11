import re

CATEGORY_IMAGES = {
    "Wall Panels": {
        "hero": "assets/tv_panel_showcase.png",
        "gallery": [
            {"src": "assets/tv_panel_showcase.png", "alt": "Modern TV Wall Panels"},
            {"src": "assets/cat_panels.png", "alt": "Aesthetic Wooden & PS Wall Panels"},
            {"src": "assets/tv_panel_showcase_2.png", "alt": "Marble Sheet & Waterproof Fluted Panels"}
        ]
    },
    "Wallpapers": {
        "hero": "assets/wallpaper_showcase.png",
        "gallery": [
            {"src": "assets/wallpaper_showcase.png", "alt": "Luxury Textured Wallpapers"},
            {"src": "assets/wallpaper_showcase_2.png", "alt": "Floral & Geometric Patterns"},
            {"src": "assets/wallpaper_blog.png", "alt": "Customized Mural Wallpapers"}
        ]
    },
    "Flooring": {
        "hero": "assets/flooring_showcase.png",
        "gallery": [
            {"src": "assets/flooring_showcase.png", "alt": "Premium SPC Vinyl Flooring"},
            {"src": "assets/flooring_blog.png", "alt": "Herringbone & Hardwood Flooring"},
            {"src": "assets/cat_flooring.png", "alt": "Waterproof Decking & Office Flooring"}
        ]
    },
    "Curtains": {
        "hero": "assets/cat_curtains.png",
        "gallery": [
            {"src": "assets/lux_living_room.png", "alt": "Motorized Sheer & Blackout Curtains"},
            {"src": "assets/modern_bedroom.png", "alt": "Ripple Fold & Smart Track Curtains"},
            {"src": "assets/cat_curtains.png", "alt": "Hotel Luxury Drapes"}
        ]
    },
    "Blinds": {
        "hero": "assets/blinds_showcase.png",
        "gallery": [
            {"src": "assets/blinds_showcase.png", "alt": "Motorized Zebra Blinds"},
            {"src": "assets/blinds_showcase_2.png", "alt": "Wooden Venetians & Roller Blinds"},
            {"src": "assets/cat_blinds.png", "alt": "Blackout & Office Window Blinds"}
        ]
    },
    "Ceiling": {
        "hero": "assets/ceiling_showcase.png",
        "gallery": [
            {"src": "assets/ceiling_showcase.png", "alt": "Modern False Ceiling Designs"},
            {"src": "assets/ceiling_showcase_2.png", "alt": "LED Cove Lighting & Gypsum Panels"},
            {"src": "assets/cat_ceiling.png", "alt": "PVC & Wooden Ceiling Panels"}
        ]
    },
    "Wall Moulding": {
        "hero": "assets/cat_moulding.png",
        "gallery": [
            {"src": "assets/cat_moulding.png", "alt": "Classic Wall Moulding & Frames"},
            {"src": "assets/dark_moody_interior.png", "alt": "Gold Accent Trims & Skirting"},
            {"src": "assets/interior_trends.png", "alt": "Modern Wainscoting Panel Trims"}
        ]
    }
}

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

    # Moulding & Turnkey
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

def update_subcategory_images(filename, category_name):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return

    cat_data = CATEGORY_IMAGES.get(category_name, CATEGORY_IMAGES["Wall Panels"])

    # 1. Fix Hero Image
    hero_src = cat_data["hero"]
    # Regex to find hero section img tag
    hero_pattern = r'(<!-- FULL PAGE HERO SECTION -->.*?<img src=")[^"]+(")'
    if re.search(hero_pattern, content, flags=re.DOTALL):
        content = re.sub(hero_pattern, f'\\1{hero_src}\\2', content, flags=re.DOTALL)

    # 2. Fix Gallery Images Grid
    gallery_imgs = cat_data["gallery"]
    gallery_html = '<!-- IMAGE GALLERY -->\n      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1.5rem; margin-bottom:4rem;">\n'
    for g in gallery_imgs:
        gallery_html += f'        <img src="{g["src"]}" alt="{g["alt"]}" style="width:100%; height:220px; object-fit:cover; border-radius:var(--radius-md); box-shadow:0 8px 24px rgba(0,0,0,0.3);" />\n'
    gallery_html += '      </div>'

    # Replace old IMAGE GALLERY div
    old_gallery_pattern = r'<!-- IMAGE GALLERY -->.*?<\/div>'
    if re.search(old_gallery_pattern, content, flags=re.DOTALL):
        content = re.sub(old_gallery_pattern, gallery_html, content, flags=re.DOTALL)

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    count = 0
    for filename, category in SUBCAT_TO_CAT.items():
        update_subcategory_images(filename, category)
        count += 1

    print(f"Successfully updated hero and equalized 220px height gallery images across {count} subcategory product pages.")

if __name__ == '__main__':
    main()
