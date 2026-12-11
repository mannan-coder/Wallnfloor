import re
import os

def update_portfolio():
    # Files to update
    files = ['about-us.html', 'index.html', 'index-print.html', 'about-us-print-1dprefs.html']
    
    new_gallery_defs = '''const GALLERY_DEFS = [
  { title: 'Wallpapers', image: 'assets/blog_custom_3d_wallpapers.png', key: 'wallpaper', category: 'Wallpapers' },
  { title: 'Wall Panels', image: 'assets/blog_pvc_wpc_wall_panels.png', key: 'tvPanel', category: 'Wall Panels' },
  { title: 'Window Blinds', image: 'assets/blog_zebra_roller_blinds.png', key: 'blinds', category: 'Window Blinds' },
  { title: 'False Ceilings', image: 'assets/blog_modern_false_ceiling.png', key: 'ceiling', category: 'False Ceilings' },
  { title: 'Luxury Flooring', image: 'assets/blog_spc_flooring_comparison.png', key: 'flooring', category: 'Luxury Flooring' },
  { title: 'Motorized Curtains', image: 'assets/blog_smart_motorized_curtains.png', key: 'curtains', category: 'Motorized Curtains' },
  { title: 'Wall Moulding', image: 'assets/blog_pu_moulding_wainscoting.png', key: 'moulding', category: 'Wall Moulding' },
  { title: 'Turnkey Interiors', image: 'assets/blog_best_interior_designer_islamabad.png', key: 'turnkey', category: 'Turnkey Interiors' }
];'''

    new_showcases = '''const SHOWCASES = {
  wallpaper: [
    'assets/blog_custom_3d_wallpapers.png',
    'assets/wallpaper_showcase.png',
    'assets/wallpaper_showcase_2.png',
    'assets/wallpaper_blog.png'
  ],
  tvPanel: [
    'assets/blog_pvc_wpc_wall_panels.png',
    'assets/tv_panel_showcase.png',
    'assets/tv_panel_showcase_2.png',
    'assets/cat_panels.png'
  ],
  blinds: [
    'assets/blog_zebra_roller_blinds.png',
    'assets/blinds_showcase.png',
    'assets/blinds_showcase_2.png',
    'assets/cat_blinds.png'
  ],
  ceiling: [
    'assets/blog_modern_false_ceiling.png',
    'assets/ceiling_showcase.png',
    'assets/ceiling_showcase_2.png',
    'assets/cat_ceiling.png'
  ],
  flooring: [
    'assets/blog_spc_flooring_comparison.png',
    'assets/flooring_showcase.png',
    'assets/flooring_blog.png',
    'assets/cat_flooring.png'
  ],
  curtains: [
    'assets/blog_smart_motorized_curtains.png',
    'assets/cat_curtains.png',
    'assets/lux_living_room.png',
    'assets/modern_bedroom.png'
  ],
  moulding: [
    'assets/blog_pu_moulding_wainscoting.png',
    'assets/cat_moulding.png',
    'assets/dark_moody_interior.png',
    'assets/interior_trends.png'
  ],
  turnkey: [
    'assets/blog_best_interior_designer_islamabad.png',
    'assets/blog_apartment_renovation_dha.png',
    'assets/blog_commercial_office_fitout.png',
    'assets/dark_moody_interior.png',
    'assets/interior_trends.png',
    'assets/modern_dining_room.png'
  ]
};'''

    # Filter chips bar HTML to place above gallery grid
    portfolio_chips_html = '''      <!-- PORTFOLIO CATEGORY FILTER BAR -->
      <div class="portfolio-filter-bar" style="display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:2.2rem;">
        <button class="pf-chip active" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display='block');" style="padding:0.55rem 1.1rem; background:#C4141B; color:#FFFFFF; border:1px solid rgba(212,163,74,0.4); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">ALL</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='wallpaper'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">WALLPAPERS</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='tvPanel'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">WALL PANELS</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='blinds'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">WINDOW BLINDS</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='ceiling'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">FALSE CEILINGS</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='flooring'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">LUXURY FLOORING</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='curtains'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">MOTORIZED CURTAINS</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='moulding'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">WALL MOULDING</button>
        <button class="pf-chip" onclick="document.querySelectorAll('.pf-chip').forEach(c=>c.classList.remove('active')); this.classList.add('active'); document.querySelectorAll('.portfolio-card-item').forEach(el=>el.style.display=(el.dataset.cat==='turnkey'?'block':'none'));" style="padding:0.55rem 1.1rem; background:rgba(255,255,255,0.05); color:#FFFFFF; border:1px solid rgba(212,163,74,0.3); font-family:var(--font-display); font-size:0.75rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; cursor:pointer; border-radius:4px; transition:all 0.25s ease;">TURNKEY INTERIORS</button>
      </div>'''

    for fname in os.listdir('.'):
        if not fname.endswith('.html'):
            continue
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'id="gallery"' not in content and 'GALLERY_DEFS' not in content:
            continue

        # Replace GALLERY_DEFS
        content = re.sub(
            r'const GALLERY_DEFS = \[.*?\];',
            new_gallery_defs,
            content,
            flags=re.DOTALL
        )

        # Replace SHOWCASES
        content = re.sub(
            r'const SHOWCASES = \{.*?\};',
            new_showcases,
            content,
            flags=re.DOTALL
        )

        # Update gallery card wrapper to add data-cat
        content = re.sub(
            r'<div class="wf-cap-card" style="position:relative;',
            r'<div class="wf-cap-card portfolio-card-item" data-cat="{{ item.key }}" style="position:relative;',
            content
        )

        # Insert filter chips bar above gallery grid if not already present
        if 'class="portfolio-filter-bar"' not in content:
            content = re.sub(
                r'(<div style="display:grid; grid-template-columns:repeat\(auto-fill, minmax\(260px,1fr\)\); gap:1\.2rem;">)',
                portfolio_chips_html + '\n\\1',
                content
            )

        # Add CSS for .pf-chip.active highlight
        chip_css = '''
<style>
.pf-chip.active { background: #C4141B !important; color: #FFFFFF !important; border-color: rgba(212,163,74,0.5) !important; font-weight: 700 !important; }
.pf-chip:hover { background: rgba(196,20,27,0.8) !important; color: #FFFFFF !important; }
</style>
'''
        if '.pf-chip.active' not in content:
            content = content.replace('</head>', f'{chip_css}\n</head>')

        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated Portfolio section with category filter chips and new images in {fname}")

if __name__ == '__main__':
    update_portfolio()
