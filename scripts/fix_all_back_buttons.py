import glob
import re
import os

category_mapping = {
    # Wallpapers
    'premium-metallic.html': 'index.html#wallpapers',
    'non-woven.html': 'index.html#wallpapers',
    'vinyl-paper.html': 'index.html#wallpapers',
    'suede-paper.html': 'index.html#wallpapers',
    'silk-texture.html': 'index.html#wallpapers',
    'grass-cloth-jute.html': 'index.html#wallpapers',
    'wall-murals.html': 'index.html#wallpapers',
    'fabric-wallpaper.html': 'index.html#wallpapers',
    'customized-pictures.html': 'index.html#wallpapers',
    'kids-wallpapers.html': 'index.html#wallpapers',
    'floral-wallpapers.html': 'index.html#wallpapers',
    'geometric-wallpapers.html': 'index.html#wallpapers',
    'brick-stone-look.html': 'index.html#wallpapers',
    'office-wallpapers.html': 'index.html#wallpapers',

    # Wall Panels
    'pvc-panel.html': 'index.html#wall-panels',
    'wpc-panel.html': 'index.html#wall-panels',
    'ps-solid-panel.html': 'index.html#wall-panels',
    '3d-wall-panel.html': 'index.html#wall-panels',
    'pu-panel.html': 'index.html#wall-panels',
    'marble-sheet.html': 'index.html#wall-panels',
    'bamboo-charcoal-sheets.html': 'index.html#wall-panels',
    'composite-cladding.html': 'index.html#wall-panels',
    'fluted-wall-panels.html': 'index.html#wall-panels',
    'wooden-wall-panels.html': 'index.html#wall-panels',
    'charcoal-panels.html': 'index.html#wall-panels',
    'tv-wall-panels.html': 'index.html#wall-panels',
    'waterproof-panels.html': 'index.html#wall-panels',

    # Blinds
    'roller-blinds.html': 'index.html#wall-blinds',
    'zebra-blinds.html': 'index.html#wall-blinds',
    'wooden-blinds.html': 'index.html#wall-blinds',
    'vertical-blinds.html': 'index.html#wall-blinds',
    'roman.html': 'index.html#wall-blinds',
    'blackout-blinds.html': 'index.html#wall-blinds',
    'office-blinds.html': 'index.html#wall-blinds',
    'printed-blinds.html': 'index.html#wall-blinds',
    'motorized-blinds.html': 'index.html#wall-blinds',
    'outdoor-blinds.html': 'index.html#wall-blinds',

    # Ceiling
    'pvc-ceiling-panels.html': 'index.html#ceiling',
    'false-ceiling.html': 'index.html#ceiling',
    'wooden-ceiling.html': 'index.html#ceiling',
    'gypsum-ceiling.html': 'index.html#ceiling',
    '3d-ceiling-designs.html': 'index.html#ceiling',
    'led-ceiling-designs.html': 'index.html#ceiling',
    'ceiling-borders.html': 'index.html#ceiling',
    'ceiling-panels.html': 'index.html#ceiling',
    'cove-lighting.html': 'index.html#ceiling',
    'modern-concepts.html': 'index.html#ceiling',

    # Moulding
    'wall-moulding.html': 'index.html#moulding',
    'ceiling-moulding.html': 'index.html#moulding',
    'decorative-trims.html': 'index.html#moulding',
    'panel-moulding.html': 'index.html#moulding',
    'classic-wall-frames.html': 'index.html#moulding',
    'modern-wall-frames.html': 'index.html#moulding',
    'corner-moulding.html': 'index.html#moulding',
    'skirting.html': 'index.html#moulding',
    'border-strips.html': 'index.html#moulding',
    'gold-accent-trims.html': 'index.html#moulding',

    # Flooring
    'wooden-flooring.html': 'index.html#flooring',
    'vinyl-flooring.html': 'index.html#flooring',
    'spc-flooring.html': 'index.html#flooring',
    'laminate-flooring.html': 'index.html#flooring',
    'pvc-flooring.html': 'index.html#flooring',
    'herringbone-flooring.html': 'index.html#flooring',
    'carpet-flooring.html': 'index.html#flooring',
    'artificial-grass.html': 'index.html#flooring',
    'gym-rubber-flooring.html': 'index.html#flooring',
    'outdoor-flooring.html': 'index.html#flooring',
    'waterproof-flooring.html': 'index.html#flooring',
    'office-flooring.html': 'index.html#flooring',

    # Curtains
    'sheer.html': 'index.html#curtains',
    'blackout.html': 'index.html#curtains',
    'ripple-fold.html': 'index.html#curtains',
    'pleated.html': 'index.html#curtains',
    'smart-tracks.html': 'index.html#curtains',
    'remote-control-curtains.html': 'index.html#curtains',
    'app-controlled-curtains.html': 'index.html#curtains',
    'voice-controlled-curtains.html': 'index.html#curtains',
    'hotel-curtains.html': 'index.html#curtains',
    'bedroom-curtains.html': 'index.html#curtains',
    'living-room-curtains.html': 'index.html#curtains',

    # Turnkey
    'complete-home-interior.html': 'index.html#turnkey',
    'apartment-interior.html': 'index.html#turnkey',
    'villa-interior.html': 'index.html#turnkey',
    'office-interior.html': 'index.html#turnkey',
    'commercial-interior.html': 'index.html#turnkey',
    'bedroom-interior.html': 'index.html#turnkey',
    'living-room-interior.html': 'index.html#turnkey',
    'tv-lounge-interior.html': 'index.html#turnkey',
    'kitchen-finishing.html': 'index.html#turnkey',
    'full-renovation.html': 'index.html#turnkey',
    'interior-consultation.html': 'index.html#turnkey',
    'installation-services.html': 'index.html#turnkey'
}

def update_back_buttons():
    html_files = glob.glob("*.html")
    updated_files = 0

    back_style = 'style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;"'
    hover_handlers = 'onmouseover="this.style.transform=\'scale(1.08)\'; this.style.background=\'#fff\';" onmouseout="this.style.transform=\'scale(1)\'; this.style.background=\'var(--accent-gold)\';"'

    for filepath in html_files:
        filename = os.path.basename(filepath)
        
        # Skip blog post pages (blog-*.html) which should continue going back to blog.html
        if filename.startswith("blog-") or filename == "index.html" or filename == "blog.html":
            continue

        target_url = category_mapping.get(filename, "index.html")
        aria_label = "Go Back to Main Section"
        onclick_js = "if(window.history.length > 1 && document.referrer.indexOf('blog') === -1) { window.history.back(); return false; }"

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'wf-global-back-btn' not in content:
            continue

        # Regex to match the back button <a> tag
        new_tag = f'<a href="{target_url}" onclick="{onclick_js}" aria-label="{aria_label}" class="wf-global-back-btn" {back_style} {hover_handlers}>'
        
        pattern = r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>'
        new_content = re.sub(pattern, new_tag, content)

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            updated_files += 1
            print(f"Updated back button in {filename} -> {target_url}")

    print(f"\nDone! Updated back buttons in {updated_files} subcategory HTML files.")

if __name__ == '__main__':
    update_back_buttons()
