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

def remove_back_from_blog_index():
    # 1. Remove back button from blog.html
    if os.path.exists("blog.html"):
        with open("blog.html", 'r', encoding='utf-8') as f:
            content = f.read()
        # Remove floating back button tag from blog.html
        new_content = re.sub(r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', content, flags=re.DOTALL)
        new_content = re.sub(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', new_content, flags=re.DOTALL)
        
        # Also ensure container on blog.html is 100% full-width for mobile chips bar
        if new_content != content:
            with open("blog.html", 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Removed floating back button from blog.html!")

def update_inline_back_buttons():
    html_files = glob.glob("*.html")
    count_blog_posts = 0
    count_subcats = 0

    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename in ["index.html", "blog.html"]:
            continue

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Remove existing fixed position back buttons
        new_content = re.sub(r'<!-- Global Back Button -->\s*<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', content, flags=re.DOTALL)
        new_content = re.sub(r'<a\s+[^>]*class="wf-global-back-btn"[^>]*>.*?</a>', '', new_content, flags=re.DOTALL)

        if filename.startswith("blog-"):
            # Blog Post Page: Wrap breadcrumb with inline back button
            target = "blog.html"
            onclick_js = "if(window.history.length > 1){ window.history.back(); return false; }"
            
            inline_back_html = f'''<div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:1.2rem; flex-wrap:nowrap;">
  <a href="{target}" onclick="{onclick_js}" aria-label="Go Back to All Blogs" style="display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:50%; background:var(--accent-gold, #D4A34A); color:#100D0B; text-decoration:none; flex-shrink:0; box-shadow:0 2px 8px rgba(0,0,0,0.3); transition:transform 0.2s ease;">
    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
  </a>
  <nav aria-label="Breadcrumb" style="margin-bottom:0;">'''

            if '<nav aria-label="Breadcrumb"' in new_content and '<div style="display:flex; align-items:center; gap:0.75rem;' not in new_content:
                new_content = re.sub(r'<nav aria-label="Breadcrumb"[^>]*>', inline_back_html, new_content, count=1)
                # Close the wrapping div after </nav>
                new_content = re.sub(r'</nav>', '</nav>\n</div>', new_content, count=1)
                count_blog_posts += 1

        else:
            # Subcategory Page: Embed inline back button before eyebrow or top of content
            target = category_mapping.get(filename, "index.html")
            onclick_js = "if(window.history.length > 1 && document.referrer.indexOf('blog') === -1){ window.history.back(); return false; }"

            inline_back_subcat = f'''<div style="display:inline-flex; align-items:center; justify-content:center; gap:0.7rem; margin-bottom:0.8rem;">
        <a href="{target}" onclick="{onclick_js}" aria-label="Go Back to Main Section" style="display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:50%; background:var(--accent-gold, #D4A34A); color:#100D0B; text-decoration:none; flex-shrink:0; box-shadow:0 2px 8px rgba(0,0,0,0.3); transition:transform 0.2s ease;">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
        </a>
        <span class="wf-eyebrow'''

            if '<span class="wf-eyebrow' in new_content and 'display:inline-flex; align-items:center; justify-content:center; gap:0.7rem;' not in new_content:
                new_content = re.sub(r'<span class="wf-eyebrow', inline_back_subcat, new_content, count=1)
                # Close the wrapping div after </span>
                new_content = re.sub(r'</span>', '</span>\n      </div>', new_content, count=1)
                count_subcats += 1

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)

    print(f"Inline back button conversion completed: {count_blog_posts} blog posts and {count_subcats} subcategory pages.")

if __name__ == '__main__':
    remove_back_from_blog_index()
    update_inline_back_buttons()
