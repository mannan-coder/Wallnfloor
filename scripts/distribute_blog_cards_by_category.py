import re
import os

card_dict = {
    "Turnkey Interior": [
        '''
        <a href="blog-best-interior-designer-islamabad-rawalpindi.html" class="blog-post-card" data-category="Turnkey Interior">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_best_interior_designer_islamabad.png" alt="Best Home Interior Designer in Islamabad & Rawalpindi">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Turnkey Interior</span>
            <h2><span>Best Home Interior Designer in Islamabad &amp; Rawalpindi: Top 10 Luxury Design Tips</span></h2>
            <p>Discover why Wall &amp; Floor is rated among the best home interior designers in Islamabad &amp; Rawalpindi for turnkey transformations.</p>
          </div>
        </a>
        ''',
        '''
        <a href="blog-apartment-renovation-dha-bahria-islamabad.html" class="blog-post-card" data-category="Turnkey Interior">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_apartment_renovation_dha.png" alt="Complete Apartment Interior Renovation in DHA & Bahria Town">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Turnkey Interior</span>
            <h2><span>Complete Apartment Interior Renovation in DHA &amp; Bahria Town</span></h2>
            <p>Renovating high-rise apartments to maximize spatial flow, acoustic insulation, and contemporary storage.</p>
          </div>
        </a>
        ''',
        '''
        <a href="blog-commercial-office-interior-fitouts.html" class="blog-post-card" data-category="Turnkey Interior">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_commercial_office_fitout.png" alt="Luxury Commercial Office Interior Design in Islamabad">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Turnkey Interior</span>
            <h2><span>Luxury Commercial Office Interior Design &amp; Corporate Fitouts</span></h2>
            <p>State-of-the-art office interior architecture, acoustic wall paneling, and heavy-duty commercial flooring.</p>
          </div>
        </a>
        '''
    ],
    "Flooring": [
        '''
        <a href="blog-spc-vs-laminate-vs-vinyl-flooring.html" class="blog-post-card" data-category="Flooring">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_spc_flooring_comparison.png" alt="SPC vs Laminate vs Vinyl Flooring in Pakistan">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Flooring</span>
            <h2><span>SPC vs Laminate vs Vinyl Flooring in Pakistan: Durability &amp; Price Guide</span></h2>
            <p>Comprehensive comparison of Stone Polymer Composite (SPC), Laminate Wood, and Luxury Vinyl Plank flooring.</p>
          </div>
        </a>
        '''
    ],
    "Wallpapers": [
        '''
        <a href="blog-customized-3d-wallpapers-living-room-bedroom.html" class="blog-post-card" data-category="Wallpapers">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_custom_3d_wallpapers.png" alt="Customized 3D Wallpapers & Murals for Living Room & Bedroom">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Wallpapers</span>
            <h2><span>Customized 3D Wallpapers &amp; Murals for Living Room &amp; Bedroom</span></h2>
            <p>Elevate your interior design with custom 3D wall murals, textured metallic wallpapers, and non-woven coverings.</p>
          </div>
        </a>
        '''
    ],
    "Wall Panels": [
        '''
        <a href="blog-pvc-wpc-ps-fluted-wall-panel-cost-guide.html" class="blog-post-card" data-category="Wall Panels">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_pvc_wpc_wall_panels.png" alt="PVC, WPC, PS Solid & PU Wall Panels">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Wall Panels</span>
            <h2><span>PVC, WPC, PS Solid &amp; PU Wall Panels: Materials &amp; Cost Guide</span></h2>
            <p>Learn the structural differences between PVC, WPC, PS Solid, and PU Stone panels for modern accent walls.</p>
          </div>
        </a>
        '''
    ],
    "Motorized Curtains": [
        '''
        <a href="blog-smart-motorized-curtains-home-automation.html" class="blog-post-card" data-category="Motorized Curtains">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_smart_motorized_curtains.png" alt="Smart Motorized Curtains & Voice-Controlled Blinds">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Motorized Curtains</span>
            <h2><span>Smart Motorized Curtains &amp; Voice-Controlled Blinds Automation</span></h2>
            <p>Automated window drapery combining smartphone control, scheduled timer closing, and silent electric tracks.</p>
          </div>
        </a>
        '''
    ],
    "Ceiling": [
        '''
        <a href="blog-modern-false-ceiling-led-cove-lighting.html" class="blog-post-card" data-category="Ceiling">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_modern_false_ceiling.png" alt="Modern False Ceiling Designs with Cove Lighting">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Ceiling</span>
            <h2><span>Modern False Ceiling Designs with LED Cove Lighting in Pakistan</span></h2>
            <p>Gypsum board ceilings, PVC ceiling panels, and wooden ceiling beams with indirect LED cove illumination.</p>
          </div>
        </a>
        '''
    ],
    "Wall Blinds": [
        '''
        <a href="blog-zebra-roller-motorized-office-blinds.html" class="blog-post-card" data-category="Wall Blinds">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_zebra_roller_blinds.png" alt="Zebra Blinds, Roller Blinds & Motorized Office Window Treatments">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Wall Blinds</span>
            <h2><span>Zebra Blinds, Roller Blinds &amp; Motorized Office Window Coverings</span></h2>
            <p>Filter sunlight, maintain glare-free privacy, and reduce thermal heat ingress with modern indoor window blinds.</p>
          </div>
        </a>
        '''
    ],
    "Moulding": [
        '''
        <a href="blog-pu-moulding-classic-wall-frames-wainscoting.html" class="blog-post-card" data-category="Moulding">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_pu_moulding_wainscoting.png" alt="PU Moulding, Wainscoting & Classic Wall Frames">
          </div>
          <div class="blog-card-content">
            <span style="font-size: 0.75rem; font-weight: 600; letter-spacing: 0.1em; color: var(--accent-gold); text-transform: uppercase;">Moulding</span>
            <h2><span>PU Moulding, Wainscoting &amp; Classic Wall Frames Guide</span></h2>
            <p>Polyurethane architectural mouldings delivering crisp carved details and classic wall frame borders.</p>
          </div>
        </a>
        '''
    ]
}

def clean_and_distribute():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove all NEW ARTICLE comment blocks first to clean up blog.html
    content = re.sub(r'<!-- NEW ARTICLE \d+ -->.*?</a>\s*', '', content, flags=re.DOTALL)

    # 1. Add Turnkey Interior section if not present
    if 'id="cat-Turnkey-Interior"' not in content:
        turnkey_section = f'''
            <div class="blog-category-section" id="cat-Turnkey-Interior" data-section-category="Turnkey Interior">
                <h2>Turnkey Interior</h2>
                <div class="blog-cards-grid">
                    {"".join(card_dict['Turnkey Interior'])}
                </div>
            </div>
        '''
        content = content.replace('<div class="blog-main-content-wrapper" style="padding: 3.5rem 0 0;">', f'<div class="blog-main-content-wrapper" style="padding: 3.5rem 0 0;">\n{turnkey_section}')
    
    # 2. Inject respective cards into existing category grids
    for cat_name, id_name in [
        ("Wall Panels", "cat-Wall-Panels"),
        ("Wallpapers", "cat-Wallpapers"),
        ("Flooring", "cat-Flooring"),
        ("Motorized Curtains", "cat-Curtains"),
        ("Wall Blinds", "cat-Blinds"),
        ("Ceiling", "cat-Ceiling"),
        ("Moulding", "cat-Wall-Moulding")
    ]:
        key = cat_name if cat_name in card_dict else ("Motorized Curtains" if cat_name == "Motorized Curtains" else cat_name)
        if key in card_dict:
            cards_to_add = "".join(card_dict[key])
            # Inject inside <div class="blog-category-section" id="{id_name}"...><div class="blog-cards-grid">
            pattern = rf'(id="{id_name}"[^>]*>\s*<h2>[^<]*</h2>\s*<div class="blog-cards-grid">)'
            def inject_cards(m):
                return m.group(1) + "\n" + cards_to_add
            content = re.sub(pattern, inject_cards, content)

    # 3. Add TURNKEY INTERIOR chip to top filter chips bar if missing
    if '#cat-Turnkey-Interior' not in content:
        content = content.replace(
            '<a href="#top-of-blog" class="wf-btn wf-btn--gold wf-hero-chip active"',
            '<a href="#cat-Turnkey-Interior" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll(\'.wf-hero-chip\').forEach(p=>p.classList.remove(\'active\')); this.classList.add(\'active\');">TURNKEY INTERIOR</a>\n<a href="#top-of-blog" class="wf-btn wf-btn--gold wf-hero-chip active"'
        )

    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully distributed blog cards cleanly across their respective category sections in blog.html.")

if __name__ == '__main__':
    clean_and_distribute()
