/* Shared collection-page anchor navigation; works with the dynamically rendered site shell. */
(function () {
  "use strict";
  const selector = '.wf-collection-nav a[href^="#"], .wf-collection-hero-cta[href^="#"]';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  function targetFor(hash) {
    if (!hash || hash === '#') return null;
    let id;
    try { id = decodeURIComponent(hash.slice(1)); } catch (_) { return null; }
    return Array.from(document.querySelectorAll('[id]')).find(function (node) {
      return node.id === id && node.getClientRects().length > 0 && !node.closest('template,noscript');
    }) || null;
  }
  function offset() {
    const header = Array.from(document.querySelectorAll('header')).find(function (node) {
      return node.getClientRects().length && getComputedStyle(node).position === 'fixed';
    });
    return (header ? Math.max(0, header.getBoundingClientRect().bottom) : 72) + 20;
  }
  function mark(hash) {
    document.querySelectorAll('.wf-collection-nav a[href^="#"]').forEach(function (link) {
      if (link.getAttribute('href') === hash) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  function navigate(hash, updateHistory, focusTarget) {
    const target = targetFor(hash);
    if (!target) return false;
    if (updateHistory && location.hash !== hash) history.pushState(null, '', hash);
    if (focusTarget) {
      if (!target.hasAttribute('tabindex')) {
        target.setAttribute('tabindex', '-1');
        target.addEventListener('blur', function () { target.removeAttribute('tabindex'); }, {once:true});
      }
      target.focus({preventScroll:true});
    }
    mark(hash);
    const top = Math.max(0, window.scrollY + target.getBoundingClientRect().top - offset());
    window.scrollTo({top:top, behavior:reduced.matches ? 'instant' : 'smooth'});
    return true;
  }
  document.addEventListener('click', function (event) {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const link = event.target instanceof Element && event.target.closest(selector);
    if (!link) return;
    const hash = link.getAttribute('href');
    if (!targetFor(hash)) return;
    event.preventDefault();
    event.stopPropagation();
    navigate(hash, true, true);
  }, true);
  window.addEventListener('popstate', function () {
    if (location.hash) navigate(location.hash, false, false);
    else mark('');
  });
  function initialHash() {
    if (!location.hash) return;
    if (navigate(location.hash, false, false)) return;
    const observer = new MutationObserver(function () {
      if (navigate(location.hash, false, false)) observer.disconnect();
    });
    observer.observe(document.body, {childList:true, subtree:true});
    window.setTimeout(function () { observer.disconnect(); }, 5000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initialHash, {once:true});
  else initialHash();
})();

/* Shared, accessible Design Inspiration lightbox. Category-related images
   are drawn from the existing collection cards, not unrelated stock images. */
(function () {
  "use strict";
  const catalog = [{"path":"wallpapers.html","name":"Wallpaper","note":"Consider how pattern scale, colour and surface texture work with your room lighting.","cards":[["premium-metallic.html","assets/wallpaper_showcase.webp","Premium Metallic","Gold, silver, and champagne metallic foils that catch natural and artificial light to create luminous statement walls."],["non-woven.html","assets/wallpaper-design-neutral-lounge.webp","Non Woven","Eco-friendly natural synthetic fibers. Tear-resistant, easy dry-stripping, ideal for bedrooms &amp; lounges."],["vinyl-paper.html","assets/wallpaper_showcase_2.webp","Vinyl Paper","100% washable and stain-resistant wall coverings. Ideal for high-traffic corridors, dining rooms, and offices."],["suede-paper.html","assets/wallpaper_showcase_3.webp","Suede Paper","Tactile velvet micro-fibers offering acoustic sound-dampening and cocoon-like cozy luxury in master bedrooms."],["silk-texture.html","assets/wallpaper-design-bronze-accent.webp","Silk / Texture","Shimmering woven silk look that brings timeless elegance and warmth to formal drawing rooms and foyers."],["grass-cloth-jute.html","assets/wallpaper_showcase_4.webp","Grass Cloth / Jute","Handwoven organic plant fibers delivering eco-chic texture and natural warmth to executive rooms &amp; studies."],["wall-murals.html","assets/batch02-custom-wall-mural.webp","Wall Murals","Panoramic landscapes, architectural art, and abstract feature wall murals designed for modern living areas."],["fabric-wallpaper.html","assets/wallpaper_showcase_5.webp","Fabric Wallpaper","Genuine woven fabric wall coverings providing thermal insulation and acoustic softness for luxury suites."],["customized-pictures.html","assets/blog_custom_3d_wallpapers.webp","Customized Pictures","High-definition 3D photo wall murals custom-scaled to your wall's precise height and width dimensions."],["kids-wallpapers.html","assets/batch02-childrens-wall-design.webp","Kids Wallpapers","Playful, non-toxic, antibacterial designs for children's bedrooms, nurseries, and play areas."],["floral-wallpapers.html","assets/wallpaper_blog.webp","Floral Wallpapers","Classic English cottage floral patterns to bold tropical palm leaves that bring refreshing nature indoors."],["geometric-wallpapers.html","assets/wf-wallpaper.webp","Geometric Wallpapers","Art-deco gold lines, Scandinavian minimal shapes, and 3D optical illusion patterns for modern interiors."],["brick-stone-look.html","assets/cat_wallpapers.webp","Brick / Stone Look","Textured exposed red brick, rustic slate stone, and marble sheet wallpaper for industrial loft styling."],["office-wallpapers.html","assets/wallpaper-design-neutral-lounge.webp","Office Wallpapers","Heavy commercial-grade, fire-rated, stain-resistant wallpapers for corporate offices, shops, and reception desks."]]},{"path":"wall-panels.html","name":"Wall panel","note":"Look at panel profile, surface finish and the relationship between cladding and surrounding furniture.","cards":[["pvc-panel.html","assets/tv_panel_showcase.webp","PVC Panel","Lightweight, waterproof PVC panels with high-gloss or matte finish. Perfect for bathrooms, kitchens, and feature walls."],["wpc-panel.html","assets/wf-panels-crop.webp","WPC Panel","Wood-plastic composite fluted panels. 100% waterproof, termite-proof, and UV-resistant for TV walls and feature walls."],["ps-solid-panel.html","assets/tv_panel_showcase_2.webp","PS Solid Panel","High-density polystyrene solid panels with wood grain, marble, and solid color finishes for interior wall cladding."],["3d-wall-panel.html","assets/cat_panels.webp","3D Wall Panel","Geometric and organic 3D relief wall panels adding architectural depth and shadow play to feature walls."],["pu-panel.html","assets/wf-panels-crop.webp","PU Panel","Polyurethane lightweight 3D embossed relief panels replicating stone, brick, and geometric textures in luxury interiors."],["marble-sheet.html","assets/blog_pvc_wpc_wall_panels.webp","Marble Sheet","Explore marble-look sheets for feature walls and coordinated interior finishes."],["bamboo-charcoal-sheets.html","assets/tv_panel_showcase_2.webp","Bamboo Charcoal Sheets","Discover bamboo charcoal sheet finishes for contemporary decorative surfaces."],["composite-cladding.html","assets/wf-wallpanels-poster.webp","Composite Cladding","Durable composite wall cladding for exterior facades, balconies, and outdoor feature walls. Weather and UV resistant."],["fluted-wall-panels.html","assets/wf-panels-crop.webp","Fluted Wall Panels","Contemporary vertical grooved fluted panels in PS, WPC, and MDF for stylish feature walls and TV backdrops."],["wooden-wall-panels.html","assets/tv_panel_showcase.webp","Wooden Wall Panels","Real and engineered wood wall cladding adding natural warmth and acoustic comfort to living rooms and bedrooms."],["charcoal-panels.html","assets/cat_panels.webp","Charcoal Panels","Bamboo charcoal infused panels offering air purification, antibacterial properties, and sleek modern aesthetics."],["tv-wall-panels.html","assets/room-tvwall.webp","TV Wall Panels","Specially designed TV backdrop panels with cable management, LED grooves, and 3D textured finishes."],["waterproof-panels.html","assets/blog_pvc_wpc_wall_panels.webp","Waterproof Panels","100% waterproof wall panels for bathrooms, laundry rooms, and wet areas. Mold-resistant and easy-clean surfaces."],["classic-wall-frames.html","assets/classic-wall-frame-design.webp","Classic Wall Frames","Traditional wainscoting and classic wall frame moulding for elegant paneled walls in formal dining and drawing rooms."]]},{"path":"wall-blinds.html","name":"Window blind","note":"Consider window proportions, fabric appearance and the balance of daylight and privacy.","cards":[["roller-blinds.html","assets/blinds_showcase.webp","Roller Blinds","Clean minimalist roller blinds in blackout, sunscreen, and sheer fabrics. Ideal for bedrooms, offices, and living rooms."],["zebra-blinds.html","assets/blog_zebra_roller_blinds.webp","Zebra Blinds","Dual-layer alternating sheer and solid stripes for adjustable light and privacy. Modern choice for lounges and offices."],["wooden-blinds.html","assets/blinds_showcase_2.webp","Wooden Blinds","Real basswood and faux wood venetian blinds for executive offices, libraries, and formal drawing rooms."],["vertical-blinds.html","assets/cat_blinds.webp","Vertical Blinds","Stain-resistant vertical slat blinds in 89mm and 127mm widths. Ideal for large windows, sliding doors, and patio doors."],["roman.html","assets/wf-blinds.webp","Roman Blinds","Elegant fabric Roman blinds that fold into neat horizontal pleats. Timeless classic for living rooms and dining areas."],["blackout-blinds.html","assets/blinds_showcase_2.webp","Blackout Blinds","100% light-blocking blackout blinds for bedrooms, home theaters, and conference rooms requiring total darkness."],["office-blinds.html","assets/wf-blinds-poster.webp","Office Blinds","Durable, anti-glare office blinds in fire-retardant fabrics for corporate spaces, banks, and commercial buildings."],["printed-blinds.html","assets/blinds_showcase.webp","Printed Blinds","Digital photo-printed custom blinds with logos, artwork, or scenic designs for unique corporate or home interiors."],["motorized-blinds.html","assets/blog_zebra_roller_blinds.webp","Motorized Blinds","Remote-controlled and app-operated motorized blinds with smart home integration for modern automated homes."],["outdoor-blinds.html","assets/batch02-exterior-roller-shutters.webp","Outdoor Blinds","UV-resistant, weatherproof outdoor blinds for balconies, patios, pergolas, and verandas. Wind and rain resistant."]]},{"path":"ceiling.html","name":"Ceiling","note":"Look at ceiling depth, lighting placement and the proportions of the room.","cards":[["pvc-ceiling-panels.html","assets/ceiling_showcase.webp","PVC Ceiling Panels","Lightweight PVC ceiling panels with glossy or matte finish. 100% waterproof for bathrooms, kitchens, and wet areas."],["false-ceiling.html","assets/blog_modern_false_ceiling.webp","False Ceiling","Drop ceiling systems creating multi-level architectural depth with concealed wiring and lighting for modern interiors."],["wooden-ceiling.html","assets/ceiling_showcase_2.webp","Wooden Ceiling","Real and engineered wood ceiling panels adding natural warmth, acoustic properties, and timeless elegance."],["gypsum-ceiling.html","assets/cat_ceiling.webp","Gypsum Ceiling","Smooth gypsum board false ceilings with clean lines, cove lighting channels, and premium finishing for luxury spaces."],["3d-ceiling-designs.html","assets/wf-ceiling.webp","3D Ceiling Designs","Sculptural 3D ceiling panels and embossed tiles creating stunning visual impact in lobbies, bedrooms, and drawing rooms."],["led-ceiling-designs.html","assets/ceiling_showcase.webp","LED Ceiling Designs","Integrated LED strip, downlight, and backlit ceiling designs creating dramatic mood lighting effects in any space."],["ceiling-borders.html","assets/ceiling_showcase_2.webp","Ceiling Borders","Ornamental PU and plaster ceiling borders and cornices framing rooms with classic or contemporary decorative detail."],["ceiling-panels.html","assets/wf-ceiling-poster.webp","Ceiling Panels","Modular ceiling tile systems in mineral fiber, metal, and gypsum for fast installation in offices and commercial spaces."],["cove-lighting.html","assets/blog_modern_false_ceiling.webp","Cove Lighting","Hidden cove and recessed LED strip lighting in gypsum channels for soft, indirect ambient ceiling illumination."],["modern-concepts.html","assets/wf-ceiling.webp","Modern Concepts","Explore contemporary ceiling compositions, lighting and architectural detailing."]]},{"path":"moulding.html","name":"Moulding and trim","note":"Consider frame proportions, trim profiles and how the finish coordinates with adjacent surfaces.","cards":[["wall-moulding.html","assets/wall-moulding-classic-living-room.webp","Wall Moulding","Decorative wall moulding strips creating wainscoting panels and chair rail accents in bedrooms and formal rooms."],["ceiling-moulding.html","assets/pu-moulding-classic-drawing-room.webp","Ceiling Moulding","Crown and cornice ceiling moulding in PU and gypsum, adding classic architectural elegance to living and dining rooms."],["decorative-trims.html","assets/wall-trims-16x9.webp","Decorative Trims","Ornamental PU trims, rosettes, and pilasters adding classical European architectural detail to modern interiors."],["panel-moulding.html","assets/pu-wainscoting-dining-room.webp","Panel Moulding","Rectangular panel moulding frames creating classic wainscoting and raised panel wall designs in luxury interiors."],["classic-wall-frames.html","assets/classic-wall-frame-design.webp","Classic Wall Frames","Traditional raised frame wall paneling creating elegant wainscoting for formal dining rooms, studies, and libraries."],["modern-wall-frames.html","assets/modern-wall-frame-design.webp","Modern Wall Frames","Contemporary clean-line wall frame panels in minimalist geometric patterns for modern and Scandinavian-style rooms."],["corner-moulding.html","assets/pu-moulding-corner-detail.webp","Corner Moulding","Internal and external corner moulding strips for clean, sharp transitions between walls and ceilings."],["skirting.html","assets/wainscoting-hallway-design.webp","Skirting","Protective and decorative skirting boards covering wall-floor joints in PVC, MDF, and aluminium finishes."],["border-strips.html","assets/wall-trims-4x3.webp","Border Strips","Slim decorative border strips separating wall zones, framing doors, and adding finishing detail to painted walls."],["gold-accent-trims.html","assets/gold-accent-wall-trim.webp","Gold Accent Trims","Luxurious gold and champagne metallic accent strips and trim profiles for premium hotel-style interior finishes."]]},{"path":"flooring.html","name":"Flooring","note":"Compare surface texture, plank direction and the relationship with surrounding finishes.","cards":[["wooden-flooring.html","assets/flooring_showcase.webp","Wooden Flooring","Solid and engineered hardwood flooring adding timeless warmth and luxury to bedrooms, studies, and living rooms."],["vinyl-flooring.html","assets/flooring_blog.webp","Vinyl Flooring","Flexible LVT vinyl flooring in tile and plank formats. Comfortable underfoot, waterproof, and sound-absorbing."],["spc-flooring.html","assets/blog_spc_flooring_comparison.webp","SPC Flooring","Stone Plastic Composite flooring. 100% waterproof, rigid core, scratch-resistant. Ideal for high-traffic areas and wet spaces."],["laminate-flooring.html","assets/wf-flooring.webp","Laminate Flooring","AC4 &amp; AC5 rated laminate flooring with realistic wood grain textures. Cost-effective and easy-click installation."],["pvc-flooring.html","assets/cat_flooring.webp","PVC Flooring","Affordable PVC tile and roll flooring for commercial spaces, hospitals, and light residential applications."],["herringbone-flooring.html","assets/flooring_showcase.webp","Herringbone Flooring","Classic herringbone and chevron pattern flooring in wood, laminate, and SPC for elegant formal spaces."],["carpet-flooring.html","assets/room-rug.webp","Carpet Flooring","Plush carpet tiles and broadloom in cut-pile, loop-pile, and Berber styles for offices, bedrooms, and prayer rooms."],["artificial-grass.html","assets/batch02-artificial-grass-terrace.webp","Artificial Grass","UV-stable artificial grass for rooftop gardens, playgrounds, indoor gyms, and commercial landscape installations."],["gym-rubber-flooring.html","assets/batch02-gym-rubber-floor.webp","Gym / Rubber Flooring","High-density rubber gym flooring in rolls and tiles for home gyms, sports halls, and commercial fitness centers."],["outdoor-flooring.html","assets/wf-flooring-poster.webp","Outdoor Flooring","Anti-slip outdoor tiles and decking for terraces, balconies, driveways, and garden paths. Weather and UV resistant."],["waterproof-flooring.html","assets/blog_spc_flooring_comparison.webp","Waterproof Flooring","Compare flooring options designed for spaces where moisture resistance matters."],["office-flooring.html","assets/flooring_blog.webp","Office Flooring","Explore practical flooring finishes for workspaces, reception areas and shared offices."],["marble-sheet.html","assets/tv_panel_showcase_2.webp","Marble Sheet Flooring","Lightweight PVC marble-look sheet flooring replicating Calacatta and Carrara marble at a fraction of the cost."]]},{"path":"motorized-curtains.html","name":"Curtain","note":"Consider fabric drape, layering, window proportions and light control.","cards":[["sheer.html","assets/remote-curtain-sheer-lined-fabric.webp","Motorized Sheer Curtains","Translucent sheer and voile curtains diffusing natural light while maintaining privacy in formal and casual spaces."],["blackout.html","assets/smart-curtains-bedroom.webp","Motorized Blackout Curtains","Triple-weave blackout curtains blocking 99% of light for bedrooms, home theaters, and shift workers."],["ripple-fold.html","assets/curtain-styles-modern-drapery.webp","Ripple Fold Curtains","Contemporary ripple fold S-wave curtains on glide tracks for modern, seamless, and minimalist window treatments."],["pleated.html","assets/curtain-styles-classic-lounge.webp","Motorized Pleated Curtains","Discover tailored pleated drapery and motorized options for a structured window treatment."],["smart-tracks.html","assets/remote-curtain-track-operation.webp","Smart Curtain Tracks","Explore automated curtain track options and ways to integrate them into your window design."],["remote-control-curtains.html","assets/remote-curtain-window-measurements.webp","Remote Control Curtains","RF and IR remote-operated curtain systems for effortless one-touch open and close from anywhere in the room."],["app-controlled-curtains.html","assets/smart-curtains-app-control.webp","App Controlled Curtains","WiFi-enabled smart curtains controlled via smartphone app with scheduling, automation, and scene setting features."],["voice-controlled-curtains.html","assets/smart-curtains-wide-window-lounge.webp","Voice Controlled Curtains","Alexa, Google Home, and Siri compatible smart curtain systems. Control with simple voice commands."],["hotel-curtains.html","assets/hotel-curtains-layered-drapery.webp","Hotel Curtains","Premium hotel-grade interlined curtains with blackout lining, pinch pleat headings, and fire-retardant fabric."],["bedroom-curtains.html","assets/smart-curtains-bedroom.webp","Bedroom Curtains","Blackout and sheer bedroom curtains in velvet, linen, and polyester for complete privacy and restful sleep environments."],["living-room-curtains.html","assets/smart-curtains-living-room.webp","Living Room Curtains","Elegant floor-to-ceiling living room curtains in premium fabrics with matching sheers for sophisticated window dressing."]]},{"path":"turnkey-interior-works.html","name":"Interior","note":"Look at how materials, lighting and furniture work together as a coordinated interior.","cards":[["complete-home-interior.html","assets/wf-turnkey.webp","Complete Home Interior","End-to-end complete home interior fitout covering flooring, wall panels, ceilings, curtains, and all finishing works."],["apartment-interior.html","assets/blog_apartment_renovation_dha.webp","Apartment Interior","Complete apartment renovation and interior fitout for DHA, Bahria Town, and Gulberg apartments in Islamabad &amp; Rawalpindi."],["villa-interior.html","assets/lux_living_room.webp","Villa Interior","Luxury villa interior design and fitout with premium materials, custom ceilings, and high-end finishing works throughout."],["office-interior.html","assets/blog_commercial_office_fitout.webp","Office Interior","Commercial office interior fitout with acoustic panels, modular ceiling, carpet or SPC flooring, and blinds installation."],["commercial-interior.html","assets/blog_best_interior_designer_islamabad.webp","Commercial Interior","Full commercial interior fitout for shops, showrooms, restaurants, and retail spaces with complete supply and installation."],["bedroom-interior.html","assets/modern_bedroom.webp","Bedroom Interior","Complete master bedroom interior with feature wall panels, false ceiling, wardrobe finish, flooring, and curtain installation."],["living-room-interior.html","assets/room-lounge.webp","Living Room Interior","TV lounge and living room complete interior with wall panels, cove lighting, flooring, and motorized curtain installation."],["tv-lounge-interior.html","assets/room-tvwall.webp","TV Lounge Interior","Dedicated TV lounge fitout with fluted TV wall panel backdrop, LED cove ceiling, SPC flooring, and blackout curtains."],["kitchen-finishing.html","assets/modern_dining_room.webp","Kitchen Finishing","Kitchen wall cladding, waterproof PVC panels, marble sheet countertops, and vinyl flooring installation works."],["full-renovation.html","assets/wf-turnkey-poster.webp","Full Renovation","Complete home renovation from scratch including all wall, ceiling, floor, and window treatments with project management."],["interior-consultation.html","assets/interior_trends.webp","Interior Consultation","Discuss your layout, finish selections and project requirements before work begins."],["installation-services.html","assets/blog_apartment_renovation_dha.webp","Installation Services","Explore installation support for coordinating interior finishes and fittings."]]}];
  const page = location.pathname.split('/').pop() || 'index.html';
  const category = catalog.find(c => c.path === page) ||
    catalog.find(c => c.cards.some(card => card[0] === page));
  if (!category) return;
  const selector = '.wf-info-gallery figure';
  const decode = s => new DOMParser().parseFromString(String(s || ''), 'text/html').body.textContent;
  let dialog, stageImage, titleEl, descEl, contextEl, countEl, thumbs, prev, next, relatedLink;
  let items = [], index = 0, opener = null, scrollBefore = 0, bodyOverflow = '';
  let pointerStart = null, railPrev, railNext, railObserver;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  function imageKey(src) {
    try {
      return new URL(src, document.baseURI).pathname.split('/').pop()
        .replace(/-[a-f0-9]{8}-\d+w(?=\.webp$)/i, '');
    } catch (_) { return src; }
  }
  function fullImage(img) {
    const candidates = (img.getAttribute('srcset') || '').split(',').map(s => {
      const m = s.trim().match(/^(\S+)\s+(\d+)w$/);
      return m ? {src:m[1],width:Number(m[2])} : null;
    }).filter(Boolean).sort((a,b)=>b.width-a.width);
    return candidates[0]?.src || img.getAttribute('src') || img.currentSrc;
  }
  function prepare() {
    document.querySelectorAll(selector).forEach(figure => {
      if (!figure.getClientRects().length || figure.querySelector('.wf-gallery-open')) return;
      const img = figure.querySelector('img');
      if (!img) return;
      const caption = figure.querySelector('figcaption')?.textContent.trim() || img.alt || 'Design inspiration';
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'wf-gallery-open';
      btn.setAttribute('aria-label','Open image: '+caption);
      btn.setAttribute('aria-haspopup','dialog');
      btn.innerHTML = '<span class="wf-gallery-expand" aria-hidden="true"><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/></svg></span><span class="wf-gallery-view-label" aria-hidden="true">View design</span>';
      figure.appendChild(btn);
    });
  }
  function collect(clicked) {
    const gallery = clicked.closest('.wf-info-gallery');
    const result = [], seen = new Set();
    const add = item => {
      if (!item.src) return;
      const key = imageKey(item.src);
      if (seen.has(key)) return;
      seen.add(key); result.push(item);
    };
    [...gallery.querySelectorAll('figure')].forEach(figure => {
      const img = figure.querySelector('img'); if (!img) return;
      const title = figure.querySelector('figcaption')?.textContent.trim() || img.alt || 'Design inspiration';
      add({src:fullImage(img),thumb:img.currentSrc || img.getAttribute('src'),title,
        desc:category.note,kind:'Gallery image'});
    });
    const ownIndex = category.cards.findIndex(c => c[0] === page);
    const ordered = ownIndex < 0 ? category.cards :
      category.cards.map((c,i)=>({c,d:Math.abs(i-ownIndex)})).sort((a,b)=>a.d-b.d).map(x=>x.c);
    ordered.forEach(card => {
      if (result.length >= 9) return;
      add({src:card[1],thumb:card[1],title:decode(card[2]),desc:decode(card[3]),
        href:card[0]===page?null:card[0],kind:card[0]===page?'Selected product inspiration':'Related collection inspiration'});
    });
    return result;
  }
  function create() {
    dialog=document.createElement('dialog');
    dialog.className='wf-lightbox';
    dialog.setAttribute('aria-labelledby','wf-lightbox-title');
    dialog.innerHTML='<div class="wf-lb-top"><div class="wf-lb-brand"><span class="wf-lb-mark"></span><span>WALL &amp; FLOOR <small>DESIGN SHOWCASE</small></span></div><span class="wf-lb-count" aria-live="polite"></span><button type="button" class="wf-lb-close" aria-label="Close gallery" autofocus><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m6 6 12 12M18 6 6 18"/></svg><span>Close</span></button></div><div class="wf-lb-body"><div class="wf-lb-stage"><img class="wf-lb-image" alt="" draggable="false"><button class="wf-lb-arrow wf-lb-prev" type="button" aria-label="Previous image"><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m15 5-7 7 7 7"/></svg></button><button class="wf-lb-arrow wf-lb-next" type="button" aria-label="Next image"><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m9 5 7 7-7 7"/></svg></button></div><aside class="wf-lb-info"><span class="wf-lb-context"></span><h2 id="wf-lightbox-title"></h2><p class="wf-lb-description"></p><a class="wf-lb-related-link" hidden>Explore this design <span aria-hidden="true">↗</span></a><p class="wf-lb-disclaimer">Illustrative imagery. Confirm the actual finish and material with our team.</p></aside></div><div class="wf-lb-bottom"><div class="wf-lb-bottom-heading"><span>GALLERY &amp; RELATED DESIGNS</span><small>Choose an image to explore</small></div><div class="wf-lb-rail"><button type="button" class="wf-lb-rail-prev" aria-label="Previous thumbnails"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m15 5-7 7 7 7"/></svg></button><div class="wf-lb-thumbs" aria-label="Gallery images"></div><button type="button" class="wf-lb-rail-next" aria-label="Next thumbnails"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m9 5 7 7-7 7"/></svg></button></div></div>';
    document.body.appendChild(dialog);
    stageImage=dialog.querySelector('.wf-lb-image');titleEl=dialog.querySelector('h2');descEl=dialog.querySelector('.wf-lb-description');
    contextEl=dialog.querySelector('.wf-lb-context');countEl=dialog.querySelector('.wf-lb-count');
    thumbs=dialog.querySelector('.wf-lb-thumbs');prev=dialog.querySelector('.wf-lb-prev');next=dialog.querySelector('.wf-lb-next');
    relatedLink=dialog.querySelector('.wf-lb-related-link');
    railPrev=dialog.querySelector('.wf-lb-rail-prev');
    railNext=dialog.querySelector('.wf-lb-rail-next');
    railPrev.addEventListener('click',()=>moveRail(-1));
    railNext.addEventListener('click',()=>moveRail(1));
    thumbs.addEventListener('scroll',updateRail,{passive:true});
    if(window.ResizeObserver){railObserver=new ResizeObserver(updateRail);railObserver.observe(thumbs);}
    window.addEventListener('resize',()=>{if(dialog.open)ensureActive(false)});
    dialog.querySelector('.wf-lb-close').addEventListener('click',()=>dialog.close());
    prev.addEventListener('click',()=>show(index-1));next.addEventListener('click',()=>show(index+1));
    dialog.addEventListener('keydown',e=>{
      if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(index+(e.key==='ArrowLeft'?-1:1))}
    });
    dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
    dialog.addEventListener('close',()=>{
      document.body.style.overflow=bodyOverflow;
      window.scrollTo({top:scrollBefore,behavior:'instant'});
      if(opener?.isConnected)opener.focus({preventScroll:true});
      opener=null;
    });
    const stage=dialog.querySelector('.wf-lb-stage');
    stage.addEventListener('touchstart',e=>{
      if(e.target.closest('button'))return;
      const p=e.changedTouches[0];pointerStart={x:p.clientX,y:p.clientY};
    },{passive:true});
    stage.addEventListener('touchend',e=>{
      if(pointerStart===null)return;const p=e.changedTouches[0];
      const dx=p.clientX-pointerStart.x,dy=p.clientY-pointerStart.y;
      pointerStart=null;
      if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.3)show(index+(dx<0?1:-1));
    },{passive:true});
    stage.addEventListener('touchcancel',()=>{pointerStart=null});
  }
  function updateRail() {
    if(!thumbs||!dialog.open)return;
    const max=Math.max(0,thumbs.scrollWidth-thumbs.clientWidth);
    railPrev.disabled=thumbs.scrollLeft<=2;
    railNext.disabled=thumbs.scrollLeft>=max-2;
    const noOverflow=max<=2;
    railPrev.classList.toggle('wf-lb-rail-inactive',noOverflow);
    railNext.classList.toggle('wf-lb-rail-inactive',noOverflow);
  }
  function railStep() {
    const first=thumbs.children[0],second=thumbs.children[1];
    return first&&second ? second.offsetLeft-first.offsetLeft : (first?.offsetWidth||120);
  }
  function moveRail(direction) {
    const step=railStep();
    if(step<=0)return;
    const count=Math.max(1,Math.floor((thumbs.clientWidth+8)/step)-1);
    thumbs.scrollBy({left:direction*step*count,behavior:reducedMotion.matches?'instant':'smooth'});
  }
  function ensureActive(animate) {
    const active=thumbs.children[index];if(!active)return;
    const b=active.getBoundingClientRect(),t=thumbs.getBoundingClientRect();
    let delta=0;
    if(b.left<t.left-1)delta=b.left-t.left;
    else if(b.right>t.right+1)delta=b.right-t.right;
    if(delta)thumbs.scrollTo({left:thumbs.scrollLeft+delta,behavior:animate&&!reducedMotion.matches?'smooth':'instant'});
    updateRail();
  }
  function show(n,animate=true) {
    if (!items.length) return;
    index=((n%items.length)+items.length)%items.length;
    const item=items[index];
    stageImage.src=item.src;stageImage.alt=item.title;
    titleEl.textContent=item.title;descEl.textContent=item.desc;
    contextEl.textContent=category.name+' / '+item.kind;
    countEl.textContent=String(index+1).padStart(2,'0')+' / '+String(items.length).padStart(2,'0');
    relatedLink.hidden=!item.href;
    if(item.href)relatedLink.href=item.href;else relatedLink.removeAttribute('href');
    prev.hidden=next.hidden=items.length<2;
    Array.from(thumbs.children).forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)));
    ensureActive(animate);
  }
  function open(figure,button) {
    if(!window.HTMLDialogElement||!HTMLDialogElement.prototype.showModal)return;
    items=collect(figure);if(!items.length)return;
    if(!dialog)create();
    const src=fullImage(figure.querySelector('img')), selected=items.findIndex(item=>imageKey(item.src)===imageKey(src));
    opener=button;scrollBefore=window.scrollY;bodyOverflow=document.body.style.overflow;
    thumbs.replaceChildren();
    items.forEach((item,i)=>{
      const button=document.createElement('button');button.type='button';button.className='wf-lb-thumb';
      button.setAttribute('aria-label',item.title);button.setAttribute('aria-pressed','false');
      const img=document.createElement('img');img.src=item.thumb||item.src;img.alt='';img.loading='lazy';img.decoding='async';
      const label=document.createElement('span');label.textContent=item.title;
      button.append(img,label);button.addEventListener('click',()=>show(i));thumbs.appendChild(button);
    });
    document.body.style.overflow='hidden';
    dialog.showModal();
    dialog.scrollTop=0;thumbs.scrollLeft=0;
    show(Math.max(0,selected),false);
    requestAnimationFrame(()=>{if(dialog.open)ensureActive(false)});
  }
  document.addEventListener('click',e=>{
    const button=e.target instanceof Element&&e.target.closest('.wf-gallery-open');
    if(!button)return;e.preventDefault();e.stopPropagation();open(button.closest('figure'),button);
  },true);
  function init() {
    if(!window.HTMLDialogElement||!HTMLDialogElement.prototype.showModal)return;
    prepare();
    let pending=false;
    new MutationObserver(()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;prepare()})}).observe(document.body,{childList:true,subtree:true});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
