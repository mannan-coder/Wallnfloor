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
  const catalog = [{"path":"wallpapers.html","name":"Wallpaper","note":"Consider how pattern scale, colour and surface texture work with your room lighting.","cards":[["premium-metallic.html","assets/wallpaper-design-bronze-accent.webp","Premium Metallic","Look at the sample from the door and from the sofa. Foil can change from a quiet highlight to a mirror-like patch as you move."],["non-woven.html","assets/wallpaper-design-neutral-lounge.webp","Non Woven","The backing tells you how to hang a roll. Its face determines how it can be cleaned."],["vinyl-paper.html","assets/wallpaper_showcase_2.webp","Vinyl Paper","Read the cleaning symbol before choosing vinyl for a busy wall. Similar surfaces can tolerate very different cleaning methods."],["suede-paper.html","assets/wallpaper_showcase_3.webp","Suede Paper","A flock surface feels soft but records pressure. Plan its distance from chairs, hands and headboards."],["silk-texture.html","assets/wallpaper-design-bronze-accent.webp","Silk / Texture","A silk-effect finish is easiest to judge in the light that runs along the wall."],["grass-cloth-jute.html","assets/grass-cloth-jute-concept-1440.webp","Grass Cloth / Jute","Expect visible seams and tonal shifts in a natural woven wall. They are part of the selection decision."],["wall-murals.html","assets/batch02-custom-wall-mural.webp","Wall Murals","Start with a scaled view of the whole wall. A mural has one composition, so a misplaced crop is hard to disguise."],["fabric-wallpaper.html","assets/wallpaper_showcase_5.webp","Fabric Wallpaper","Look along a textile wallcovering as well as straight at it. The weave can shift in tone as you move."],["customized-pictures.html","assets/blog_custom_3d_wallpapers.webp","Customized Pictures","Start with the original file. A picture forwarded through a messaging app may have lost detail needed for a full wall."],["kids-wallpapers.html","assets/batch02-childrens-wall-design.webp","Kids Wallpapers","Pick a pattern that can outlast the current bed size and check the cleaning symbol on the actual roll."],["floral-wallpapers.html","assets/wallpaper_showcase.webp","Floral Wallpapers","Choose the flower you want to see from the doorway, then check how often it repeats."],["geometric-wallpapers.html","assets/wallpaper_showcase_2.webp","Geometric Wallpapers","A straight printed grid makes a leaning door frame easy to see. Choose the main sight line before cutting."],["brick-stone-look.html","assets/wallpaper_showcase_4.webp","Brick / Stone Look","Judge a brick print against a real door or a shelf. The scale of the blocks can make or break the illusion."],["office-wallpapers.html","assets/cat_wallpapers.webp","Office Wallpapers","A reception wall is often photographed. Check the pattern behind the logo on a phone screen as well as in person."]]},{"path":"wall-panels.html","name":"Wall panel","note":"Look at panel profile, surface finish and the relationship between cladding and surrounding furniture.","cards":[["pvc-panel.html","assets/tv_panel_showcase.webp","PVC Panel","Inspect the join and the end cap as closely as the face of a PVC panel."],["wpc-panel.html","assets/wf-panels-crop.webp","WPC Panel","Compare wood-plastic composite profiles by their visible width, surface finish and fixing detail."],["ps-solid-panel.html","assets/tv_panel_showcase_2.webp","PS Solid Panel","Compare a cut section of solid polystyrene trim with a hollow panel before deciding how to finish an exposed edge."],["3d-wall-panel.html","assets/cat_panels.webp","3D Wall Panel","Judge a relief panel from both ends of the room. A shallow pattern can cast strong shadows under side lighting."],["pu-panel.html","assets/wf-panels-crop.webp","PU Panel","For a stone-effect wall, inspect where the texture crosses from one polyurethane panel to the next."],["marble-sheet.html","assets/blog_pvc_wpc_wall_panels.webp","Marble Sheet","A marble-look wall sheet looks most convincing when the vein continues across the joint. Approve the layout before anyone trims an edge."],["bamboo-charcoal-sheets.html","assets/tv_panel_showcase_2.webp","Bamboo Charcoal Sheets","Check sheet size against the route into the room before choosing a finish."],["composite-cladding.html","assets/composite-cladding-concept-1440.webp","Composite Cladding","Price exterior cladding as a façade assembly, including supports, weather details and access."],["fluted-wall-panels.html","assets/wf-panels-crop.webp","Fluted Wall Panels","The position of the last rib can matter more than the colour of the sample."],["wooden-wall-panels.html","assets/tv_panel_showcase.webp","Wooden Wall Panels","Wood veneer, slats on felt and wood-look WPC can have similar colours but very different edges and moisture limits."],["charcoal-panels.html","assets/tv_panel_showcase_2.webp","Charcoal Panels","A charcoal wall can look nearly black in a narrow lobby. Test your sample after sunset."],["tv-wall-panels.html","assets/tv_panel_showcase.webp","TV Wall Panels","Set the screen, bracket and access openings on a drawing before choosing the decorative surround."],["waterproof-panels.html","assets/blog_pvc_wpc_wall_panels.webp","Waterproof Panels","Start with the water source. A wipeable panel can handle splashes without solving damp behind the wall."],["classic-wall-frames.html","assets/classic-wall-frame-design.webp","Classic Wall Frames","A classic frame gives a painting or mirror a second border. Size both together."]]},{"path":"wall-blinds.html","name":"Window blind","note":"Consider window proportions, fabric appearance and the balance of daylight and privacy.","cards":[["roller-blinds.html","assets/blog_zebra_roller_blinds.webp","Roller Blinds","The fabric is narrower than the bracket assembly. Ask for both widths before accepting a roller blind measurement."],["zebra-blinds.html","assets/blinds_showcase.webp","Zebra Blinds","Two overlapping bands let you change the view without lifting the whole blind. Try the fabric with the lights on after dark."],["wooden-blinds.html","assets/wf-blinds.webp","Wooden Blinds","Tilt a real wood slat and a faux-wood slat in the same light. Compare the grain, weight and stack when raised."],["vertical-blinds.html","assets/cat_blinds.webp","Vertical Blinds","Decide where the vanes will gather while the door is in use."],["roman.html","assets/roman-concept-1440.webp","Roman Blinds","A Roman blind gathers into folds above the view. Plan for that stack before measuring the drop."],["blackout-blinds.html","assets/blinds_showcase_2.webp","Blackout Blinds","A blackout fabric can still leave a bright outline around the window. Plan the edges as well as the cloth."],["office-blinds.html","assets/cat_blinds.webp","Office Blinds","A glare problem at a west-facing desk can persist even when the rest of the office feels dim."],["printed-blinds.html","assets/printed-blinds-concept-1440.webp","Printed Blinds","Approve the artwork at the size it will appear on the window. A small screen proof can hide soft lettering."],["motorized-blinds.html","assets/blog_zebra_roller_blinds.webp","Motorized Blinds","Start with the blind that is hardest to reach. Its power and service access will shape the choice of motor."],["outdoor-blinds.html","assets/batch02-exterior-roller-shutters.webp","Outdoor Blinds","A sheltered veranda and an exposed upper-floor balcony need different wind and fixing checks."]]},{"path":"ceiling.html","name":"Ceiling","note":"Look at ceiling depth, lighting placement and the proportions of the room.","cards":[["pvc-ceiling-panels.html","assets/ceiling_showcase.webp","PVC Ceiling Panels","Plan the length of the PVC runs so a joint does not land across the main view."],["false-ceiling.html","assets/blog_modern_false_ceiling.webp","False Ceiling","The important height is the clearance below the lowest finished point, including any perimeter drop."],["wooden-ceiling.html","assets/ceiling_showcase_2.webp","Wooden Ceiling","Use the gap between timber slats to control how much of the backing remains visible."],["gypsum-ceiling.html","assets/cat_ceiling.webp","Gypsum Ceiling","Decide where future access will be needed before approving a smooth gypsum ceiling."],["3d-ceiling-designs.html","assets/wf-ceiling.webp","3D Ceiling Designs","A raised border looks different from the sofa than it does on a top-down drawing."],["led-ceiling-designs.html","assets/ceiling_showcase.webp","LED Ceiling Designs","A continuous line of light needs a route, a control plan and a way to reach the driver."],["ceiling-borders.html","assets/ceiling_showcase_2.webp","Ceiling Borders","Select a border by how far it projects over the ceiling and how far it drops down the wall."],["ceiling-panels.html","assets/wf-ceiling.webp","Ceiling Panels","A ceiling tile that lifts out makes the equipment above it easier to reach. A continuous plank creates a different finish."],["cove-lighting.html","assets/blog_modern_false_ceiling.webp","Cove Lighting","The glow depends on where the strip sits and what it lights. Price the cove by its actual route."],["modern-concepts.html","assets/wf-ceiling.webp","Modern Concepts","A floating ceiling panel can define a dining table without lowering the whole room."]]},{"path":"moulding.html","name":"Moulding and trim","note":"Consider frame proportions, trim profiles and how the finish coordinates with adjacent surfaces.","cards":[["wall-moulding.html","assets/wall-moulding-classic-living-room.webp","Wall Moulding","Mark the frames at full size with low-tack tape before choosing a profile."],["ceiling-moulding.html","assets/pu-moulding-classic-drawing-room.webp","Ceiling Moulding","A ceiling outline should leave room for lights, fans and the view through adjoining doors."],["decorative-trims.html","assets/wall-trims-16x9.webp","Decorative Trims","Use a trim to resolve a real junction, such as the change from painted plaster to a thicker wall panel."],["panel-moulding.html","assets/pu-wainscoting-dining-room.webp","Panel Moulding","Set the top rail against the furniture and window sills before dividing the lower wall into panels."],["classic-wall-frames.html","assets/classic-wall-frame-design.webp","Classic Wall Frames","A classic frame gives a painting or mirror a second border. Size both together."],["modern-wall-frames.html","assets/modern-wall-frame-design.webp","Modern Wall Frames","A slim frame draws attention to spacing. Check the lines beside windows and tall cabinets."],["corner-moulding.html","assets/pu-moulding-corner-detail.webp","Corner Moulding","An inside corner, a projecting column and a decorative corner block need different pieces."],["skirting.html","assets/wainscoting-hallway-design.webp","Skirting","A skirting board has to cover the floor junction while leaving the door casing and any movement space clear."],["border-strips.html","assets/wall-trims-4x3.webp","Border Strips","Choose a border strip after the two adjoining finishes are known."],["gold-accent-trims.html","assets/gold-accent-wall-trim.webp","Gold Accent Trims","A narrow gold line reflects more light than a wide matte border. Compare finishes against the adjoining surface."]]},{"path":"flooring.html","name":"Flooring","note":"Compare surface texture, plank direction and the relationship with surrounding finishes.","cards":[["wooden-flooring.html","assets/flooring_showcase.webp","Wooden Flooring","Look at a board edge before choosing a timber floor. A real wood face can sit over very different constructions."],["vinyl-flooring.html","assets/flooring_blog.webp","Vinyl Flooring","Compare sheet vinyl and individual planks by seam position, repair access and the smoothness of the existing base."],["spc-flooring.html","assets/blog_spc_flooring_comparison.webp","SPC Flooring","Check the locking edge, pack coverage and condition of the slab before settling on an SPC colour."],["laminate-flooring.html","assets/wf-flooring.webp","Laminate Flooring","For laminate, compare the wear class and the rules for wet cleaning alongside the wood pattern."],["pvc-flooring.html","assets/cat_flooring.webp","PVC Flooring","When specifying PVC flooring for a corridor or clinic, put the seam layout and cleaning requirements on the quotation."],["herringbone-flooring.html","assets/flooring_showcase.webp","Herringbone Flooring","Herringbone describes a pattern. The material beneath it determines the fitting and care."],["carpet-flooring.html","assets/room-rug.webp","Carpet Flooring","Choose a carpet by how the room will be used, how it will be cleaned and where a visible join would bother you."],["artificial-grass.html","assets/batch02-artificial-grass-terrace.webp","Artificial Grass","A terrace lawn needs somewhere for rainwater to go. Start at the drain and work back to the balcony door."],["gym-rubber-flooring.html","assets/batch02-gym-rubber-floor.webp","Gym / Rubber Flooring","A treadmill and a deadlift platform put very different demands on the same room. Price the two zones separately."],["outdoor-flooring.html","assets/batch02-artificial-grass-terrace.webp","Outdoor Flooring","Choose terrace decking around drainage, direct sun and the height available under the door."],["waterproof-flooring.html","assets/blog_spc_flooring_comparison.webp","Waterproof Flooring","A water-resistant plank can still leave water beneath the floor. Choose the system according to where the water comes from."],["office-flooring.html","assets/cat_flooring.webp","Office Flooring","A reception desk, a bank of rolling chairs and a pantry rarely wear a floor in the same way."]]},{"path":"motorized-curtains.html","name":"Curtain","note":"Consider fabric drape, layering, window proportions and light control.","cards":[["sheer.html","assets/remote-curtain-sheer-lined-fabric.webp","Motorized Sheer Curtains","Check a sheer curtain after sunset with the lamps on. A weave that looks private in daylight can reveal silhouettes at night."],["blackout.html","assets/smart-curtains-bedroom.webp","Motorized Blackout Curtains","Room darkness depends on the top, centre and side edges as much as the lining."],["ripple-fold.html","assets/curtain-styles-modern-drapery.webp","Ripple Fold Curtains","The spacing of the carriers shapes a ripple curtain even when the cloth is partly open."],["pleated.html","assets/curtain-styles-classic-lounge.webp","Motorized Pleated Curtains","Compare a stitched pinch pleat with a softer heading on the same fabric before deciding how full the window should look."],["smart-tracks.html","assets/remote-curtain-track-operation.webp","Smart Curtain Tracks","Choose the rail route, drive position and service opening before the curtain pocket is closed."],["remote-control-curtains.html","assets/blog_smart_motorized_curtains.webp","Remote Control Curtains","Give each rail a clearly named channel before setting up an all-room control."],["app-controlled-curtains.html","assets/smart-curtains-app-control.webp","App Controlled Curtains","Check the exact motor and bridge in the proposed app before buying a connected track."],["voice-controlled-curtains.html","assets/smart-curtains-wide-window-lounge.webp","Voice Controlled Curtains","A short, distinct room name makes voice control more useful than a long list of similar devices."],["hotel-curtains.html","assets/hotel-curtains-layered-drapery.webp","Hotel Curtains","Specify one complete sample room before ordering curtains for an entire floor."],["bedroom-curtains.html","assets/smart-curtains-bedroom.webp","Bedroom Curtains","Check morning light from the pillow and evening privacy from the street before choosing a bedroom lining."],["living-room-curtains.html","assets/smart-curtains-living-room.webp","Living Room Curtains","Start with the view you want to keep when the curtains are open."]]},{"path":"turnkey-interior-works.html","name":"Interior","note":"Look at how materials, lighting and furniture work together as a coordinated interior.","cards":[["complete-home-interior.html","assets/wf-turnkey.webp","Complete Home Interior","Build the house quotation room by room so you can move money between finishes without losing track of essential work."],["apartment-interior.html","assets/blog_apartment_renovation_dha.webp","Apartment Interior","Measure the lift and stair turn before ordering full-height panels for an apartment."],["villa-interior.html","assets/blog_best_interior_designer_islamabad.webp","Villa Interior","Make one finish schedule for connected spaces and a separate access plan for high areas."],["office-interior.html","assets/blog_commercial_office_fitout.webp","Office Interior","Plan a working day on paper before choosing the boardroom finish."],["commercial-interior.html","assets/blog_commercial_office_fitout.webp","Commercial Interior","Design the customer route and staff work area together so the finished space can stay usable during busy hours."],["bedroom-interior.html","assets/modern_bedroom.webp","Bedroom Interior","Locate the bed, bedside tables and wardrobe swing before drawing a feature wall."],["living-room-interior.html","assets/room-lounge.webp","Living Room Interior","Walk from the entrance to the seating area with the proposed furniture marked on the floor."],["tv-lounge-interior.html","assets/room-tvwall.webp","TV Lounge Interior","Test the television reflection from the seats people use most before ordering a dark feature wall."],["kitchen-finishing.html","assets/blog_apartment_renovation_dha.webp","Kitchen Finishing","Map the hob, sink and appliances before choosing a kitchen wall finish."],["full-renovation.html","assets/wf-turnkey-poster.webp","Full Renovation","Identify what has failed before spending the renovation allowance on finishes."],["interior-consultation.html","assets/modern_dining_room.webp","Interior Consultation","Bring a room photo, rough dimensions and one problem you want the visit to solve."],["installation-services.html","assets/blog_apartment_renovation_dha.webp","Installation Services","Already have the material? Start with its label, quantity and fitting instructions."]]},{"path":"turnkey-products.html","name":"Turnkey Products","note":"Illustrative product design concept; confirm actual material, finish and dimensions at enquiry.","cards":[["wall-cushioning.html","assets/turnkey-products/wall-cushioning.webp","Wall Cushioning","Upholstered wall panels for headboards, seating areas and softly textured feature walls."],["pvc-folding-doors.html","assets/turnkey-products/pvc-folding-doors.webp","PVC Folding Doors","Space-saving accordion doors for internal openings where a swinging door would occupy valuable floor area."],["ss-metallic-gold-strips.html","assets/turnkey-products/ss-metallic-gold-strips.webp","SS Metallic Gold Strips","Gold-finish stainless-steel decorative strips and profiles for crisp joints, inlays and accents."],["beveled-glass.html","assets/turnkey-products/beveled-glass.webp","Beveled Glass","Decorative glass or mirror with angled polished edges for reflective feature panels and refined interior details."],["artificial-hedge-tiles.html","assets/turnkey-products/artificial-hedge-tiles.webp","Artificial Hedge Tiles","Modular artificial foliage for green feature walls, screens and selected decorative areas."],["acrylic-mirror-tiles.html","assets/turnkey-products/acrylic-mirror-tiles.webp","Acrylic Mirror Tiles","Lightweight decorative reflective tiles for geometric wall arrangements and accent features."],["artificial-planters.html","assets/turnkey-products/artificial-planters.webp","Artificial Planters","Decorative artificial plants and coordinated containers for interiors with minimal routine plant care."],["contemporary-furniture.html","assets/turnkey-products/contemporary-furniture.webp","Contemporary Furniture","Coordinated sofas, seating, tables and storage selected around room proportions and daily use."],["sensor-profile-lights.html","assets/turnkey-products/sensor-profile-lights.webp","Sensor Profile Lights","Linear LED profiles with compatible sensors for cabinetry, wardrobes and selected accent-lighting details."],["landscaping.html","assets/turnkey-products/landscaping.webp","Landscaping","Coordinated garden surfaces, planted features, planters and pathway lighting for outdoor spaces."]]}];
  const page = location.pathname.split('/').pop() || 'index.html';
  const category = catalog.find(c => c.path === page) ||
    catalog.find(c => c.cards.some(card => card[0] === page) && (page !== "classic-wall-frames.html" || c.path === "moulding.html"));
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
        desc:figure.getAttribute('data-description') || category.note,kind:'Design reference'});
    });
    if (gallery.querySelector('img[src*="-concept-"]')) return result;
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
    thumbs.textContent='';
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

/* Product thumbnail controller: delegated to survive React/template remounts. */
(function () {
  "use strict";
  if (window.__wfProductThumbnailController) return;
  window.__wfProductThumbnailController = true;
  document.addEventListener('click', function (event) {
    const button = event.target instanceof Element && event.target.closest('.wf-floor-thumbs button[data-preview-src], .pdp-gallery-controls button[data-photo], .pdp-gallery-controls button[data-preview-src]');
    if (!button) return;
    const root = button.closest('#pdp-product-details');
    if (!root) return;
    const group = button.closest('.wf-floor-thumbs, .pdp-gallery-controls');
    const photo = root.querySelector(group.classList.contains('wf-floor-thumbs') ? '.wf-floor-preview img' : '#pdp-stage img');
    const source = button.dataset.previewSrc || button.dataset.photo;
    if (!photo || !source) return;
    // Preserve dedicated finish controllers (including PVC colour selectors).
    // Apply after their synchronous handlers, using the currently mounted DOM.
    const update = function () {
      if (!button.isConnected || !photo.isConnected) return;
      const picture = photo.closest('picture');
      if (picture) picture.querySelectorAll('source').forEach(function (node) { node.removeAttribute('srcset'); node.removeAttribute('sizes'); });
      photo.removeAttribute('srcset');
      photo.removeAttribute('sizes');
      photo.src = source;
      photo.alt = button.dataset.previewAlt || button.dataset.finish || button.querySelector('img')?.alt || button.getAttribute('aria-label') || photo.alt;
      photo.hidden = false;
      const profile = root.querySelector('#pdp-profile');
      if (profile) profile.hidden = true;
      group.querySelectorAll('button[aria-pressed]').forEach(function (item) { item.setAttribute('aria-pressed', String(item === button)); });
      const windowCaption = root.querySelector('#pdp-window-caption');
      if (windowCaption && button.dataset.windowCaption) windowCaption.textContent = button.dataset.windowCaption;
      const caption = root.querySelector('#pdp-gallery-caption');
      if (caption && !button.dataset.finish && button.dataset.index !== undefined) {
        const label = button.getAttribute('aria-label');
        if (label) caption.textContent = label.replace(/^View /, '') + ' — illustrative sample';
      } else if (caption && button.dataset.finish) {
        caption.textContent = button.dataset.finish + ' — representative finish';
      }
    };
    // Capture observes the click even if a page-specific handler stops propagation.
    // A microtask runs after the original click handlers without blocking them.
    queueMicrotask(update);
  }, true);
})();
