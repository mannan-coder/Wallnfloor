import re

cards_html = '''
        <!-- NEW ARTICLE 1 -->
        <a href="blog-best-interior-designer-islamabad-rawalpindi.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_best_interior_designer_islamabad.png" alt="Best Home Interior Designer in Islamabad & Rawalpindi">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Turnkey Interior</span>
            <h2><span>Best Home Interior Designer in Islamabad &amp; Rawalpindi: Top 10 Luxury Design Tips</span></h2>
            <p>Discover why Wall &amp; Floor is rated among the best home interior designers in Islamabad &amp; Rawalpindi for turnkey transformations.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 2 -->
        <a href="blog-spc-vs-laminate-vs-vinyl-flooring.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_spc_flooring_comparison.png" alt="SPC vs Laminate vs Vinyl Flooring in Pakistan">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Flooring</span>
            <h2><span>SPC vs Laminate vs Vinyl Flooring in Pakistan: Durability &amp; Price Guide</span></h2>
            <p>Comprehensive comparison of Stone Polymer Composite (SPC), Laminate Wood, and Luxury Vinyl Plank flooring.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 3 -->
        <a href="blog-customized-3d-wallpapers-living-room-bedroom.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_custom_3d_wallpapers.png" alt="Customized 3D Wallpapers & Murals for Living Room & Bedroom">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Wallpapers</span>
            <h2><span>Customized 3D Wallpapers &amp; Murals for Living Room &amp; Bedroom</span></h2>
            <p>Elevate your interior design with custom 3D wall murals, textured metallic wallpapers, and non-woven coverings.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 4 -->
        <a href="blog-pvc-wpc-ps-fluted-wall-panel-cost-guide.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_pvc_wpc_wall_panels.png" alt="PVC, WPC, PS Solid & PU Wall Panels">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Wall Panels</span>
            <h2><span>PVC, WPC, PS Solid &amp; PU Wall Panels: Materials &amp; Cost Guide</span></h2>
            <p>Learn the structural differences between PVC, WPC, PS Solid, and PU Stone panels for modern accent walls.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 5 -->
        <a href="blog-smart-motorized-curtains-home-automation.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_smart_motorized_curtains.png" alt="Smart Motorized Curtains & Voice-Controlled Blinds">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Motorized Curtains</span>
            <h2><span>Smart Motorized Curtains &amp; Voice-Controlled Blinds Automation</span></h2>
            <p>Automated window drapery combining smartphone control, scheduled timer closing, and silent electric tracks.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 6 -->
        <a href="blog-modern-false-ceiling-led-cove-lighting.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_modern_false_ceiling.png" alt="Modern False Ceiling Designs with Cove Lighting">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Ceiling</span>
            <h2><span>Modern False Ceiling Designs with LED Cove Lighting in Pakistan</span></h2>
            <p>Gypsum board ceilings, PVC ceiling panels, and wooden ceiling beams with indirect LED cove illumination.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 7 -->
        <a href="blog-zebra-roller-motorized-office-blinds.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_zebra_roller_blinds.png" alt="Zebra Blinds, Roller Blinds & Motorized Office Window Treatments">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Wall Blinds</span>
            <h2><span>Zebra Blinds, Roller Blinds &amp; Motorized Office Window Coverings</span></h2>
            <p>Filter sunlight, maintain glare-free privacy, and reduce thermal heat ingress with modern indoor window blinds.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 8 -->
        <a href="blog-pu-moulding-classic-wall-frames-wainscoting.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_pu_moulding_wainscoting.png" alt="PU Moulding, Wainscoting & Classic Wall Frames">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Moulding</span>
            <h2><span>PU Moulding, Wainscoting &amp; Classic Wall Frames Guide</span></h2>
            <p>Polyurethane architectural mouldings delivering crisp carved details and classic wall frame borders.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 9 -->
        <a href="blog-apartment-renovation-dha-bahria-islamabad.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_apartment_renovation_dha.png" alt="Complete Apartment Interior Renovation in DHA & Bahria Town">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Turnkey Interior</span>
            <h2><span>Complete Apartment Interior Renovation in DHA &amp; Bahria Town</span></h2>
            <p>Renovating high-rise apartments to maximize spatial flow, acoustic insulation, and contemporary storage.</p>
          </div>
        </a>

        <!-- NEW ARTICLE 10 -->
        <a href="blog-commercial-office-interior-fitouts.html" class="blog-post-card">
          <div class="blog-card-img-wrapper">
            <img decoding="async" loading="lazy" src="assets/blog_commercial_office_fitout.png" alt="Luxury Commercial Office Interior Design in Islamabad">
          </div>
          <div class="blog-card-content">
            <span class="wf-hero-chip" style="font-size:0.65rem; padding:0.2rem 0.6rem; margin-bottom:0.5rem; display:inline-block;">Turnkey Interior</span>
            <h2><span>Luxury Commercial Office Interior Design &amp; Corporate Fitouts</span></h2>
            <p>State-of-the-art office interior architecture, acoustic wall paneling, and heavy-duty commercial flooring.</p>
          </div>
        </a>
'''

def update_main_blog():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    if 'blog-best-interior-designer-islamabad-rawalpindi.html' not in content:
        # Prepend new cards to <div class="blog-cards-grid">
        content = re.sub(
            r'(<div class="blog-cards-grid">)',
            r'\1' + cards_html,
            content,
            count=1
        )
        with open('blog.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print("Updated blog.html with 10 new blog post cards.")
    else:
        print("blog.html already contains the new cards.")

if __name__ == '__main__':
    update_main_blog()
