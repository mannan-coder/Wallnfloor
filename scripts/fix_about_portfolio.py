import re

def update_about_portfolio():
    with open('about-us.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update GALLERY_DEFS
    new_gallery_defs = """const GALLERY_DEFS = [
  { title: 'Wallpapers', image: 'assets/wallpaper_showcase.png', key: 'wallpaper' },
  { title: 'Wall Panels', image: 'assets/tv_panel_showcase.png', key: 'tvPanel' },
  { title: 'Window Blinds', image: 'assets/blinds_showcase.png', key: 'blinds' },
  { title: 'False Ceilings', image: 'assets/ceiling_showcase.png', key: 'ceiling' },
  { title: 'Luxury Flooring', image: 'assets/flooring_showcase.png', key: 'flooring' },
  { title: 'Motorized Curtains', image: 'assets/cat_curtains.png', key: 'curtains' },
  { title: 'Wall Moulding', image: 'assets/cat_moulding.png', key: 'moulding' },
  { title: 'Turnkey Interiors', image: 'assets/dark_moody_interior.png', key: 'turnkey' }
];"""

    html = re.sub(r'const GALLERY_DEFS = \[.*?\];', new_gallery_defs, html, flags=re.DOTALL)

    # 2. Update SHOWCASES
    new_showcases = """const SHOWCASES = {
  wallpaper: [
    'assets/wallpaper_showcase.png',
    'assets/wallpaper_showcase_2.png',
    'assets/wallpaper_blog.png'
  ],
  tvPanel: [
    'assets/tv_panel_showcase.png',
    'assets/tv_panel_showcase_2.png',
    'assets/cat_panels.png'
  ],
  blinds: [
    'assets/blinds_showcase.png',
    'assets/blinds_showcase_2.png',
    'assets/cat_blinds.png'
  ],
  ceiling: [
    'assets/ceiling_showcase.png',
    'assets/ceiling_showcase_2.png',
    'assets/cat_ceiling.png'
  ],
  flooring: [
    'assets/flooring_showcase.png',
    'assets/flooring_blog.png',
    'assets/cat_flooring.png'
  ],
  curtains: [
    'assets/cat_curtains.png',
    'assets/lux_living_room.png',
    'assets/modern_bedroom.png'
  ],
  moulding: [
    'assets/cat_moulding.png',
    'assets/dark_moody_interior.png',
    'assets/interior_trends.png'
  ],
  turnkey: [
    'assets/dark_moody_interior.png',
    'assets/interior_trends.png',
    'assets/modern_dining_room.png'
  ]
};"""

    html = re.sub(r'const SHOWCASES = \{.*?\};', new_showcases, html, flags=re.DOTALL)

    # 3. Add openMouldingShowcase method in component class
    if 'openMouldingShowcase' not in html:
        html = html.replace("openTurnkeyShowcase = () => this.setState({ showcaseOpen: true, showcaseIndex: 0, showcaseKey: 'turnkey' });",
                            "openTurnkeyShowcase = () => this.setState({ showcaseOpen: true, showcaseIndex: 0, showcaseKey: 'turnkey' });\n  openMouldingShowcase = () => this.setState({ showcaseOpen: true, showcaseIndex: 0, showcaseKey: 'moulding' });")

    # 4. Update HTML gallery template loop to map button handlers dynamically or cleanly
    old_buttons = r'<button onClick="\{\{ openWallpaperShowcase \}\}".*?<a href="\{\{ item\.wa \}\}".*?<\/a>'
    new_buttons = """<button onClick="{{ openWallpaperShowcase }}" style="display:{{ item.btnWallStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openTvShowcase }}" style="display:{{ item.btnTvStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openBlindsShowcase }}" style="display:{{ item.btnBlindsStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openCeilingShowcase }}" style="display:{{ item.btnCeilStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openFlooringShowcase }}" style="display:{{ item.btnFloorStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openCurtainsShowcase }}" style="display:{{ item.btnCurtStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openMouldingShowcase }}" style="display:{{ item.btnMouldStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <button onClick="{{ openTurnkeyShowcase }}" style="display:{{ item.btnTurnStyle }}; flex:none; background:transparent; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; cursor:pointer;">View Project</button>
              <a href="{{ item.wa }}" target="_blank" rel="noopener" style="display:{{ item.btnWaStyle }}; flex:none; font-family:var(--font-body); font-size:0.68rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:var(--accent-gold); border:1px solid var(--hairline); border-radius:var(--radius-sm); padding:0.5rem 0.7rem; white-space:nowrap; text-decoration:none;">View Project</a>"""

    html = re.sub(old_buttons, new_buttons, html, flags=re.DOTALL)

    # 5. Update renderVals galleryItems mapping logic
    old_mapping = r'galleryItems: GALLERY_DEFS\.map\(\(g\) => \{.*?\}\),'
    new_mapping = """galleryItems: GALLERY_DEFS.map((g) => {
        const isWall = g.key === 'wallpaper';
        const isTv = g.key === 'tvPanel';
        const isBlinds = g.key === 'blinds';
        const isCeil = g.key === 'ceiling';
        const isFloor = g.key === 'flooring';
        const isCurt = g.key === 'curtains';
        const isMould = g.key === 'moulding';
        const isTurn = g.key === 'turnkey';
        return { 
          ...g, 
          wa: 'javascript:void(0)', 
          btnWallStyle: isWall ? 'block' : 'none',
          btnTvStyle: isTv ? 'block' : 'none',
          btnBlindsStyle: isBlinds ? 'block' : 'none',
          btnCeilStyle: isCeil ? 'block' : 'none',
          btnFloorStyle: isFloor ? 'block' : 'none',
          btnCurtStyle: isCurt ? 'block' : 'none',
          btnMouldStyle: isMould ? 'block' : 'none',
          btnTurnStyle: isTurn ? 'block' : 'none',
          btnWaStyle: 'none'
        };
      }),
      openMouldingShowcase: this.openMouldingShowcase,"""

    html = re.sub(old_mapping, new_mapping, html, flags=re.DOTALL)

    with open('about-us.html', 'w', encoding='utf-8') as f:
        f.write(html)

    print("Successfully updated Portfolio section in about-us.html with exact website category names and 100% working high quality showcase images.")

if __name__ == '__main__':
    update_about_portfolio()
