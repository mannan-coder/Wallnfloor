import os
import re

# Read template wallpapers.html
with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    template_html = f.read()

# Define data for all 7 category pages
category_pages_data = [
    {
        'filename': 'wall-panels.html',
        'title': 'Wall Panels in Rawalpindi & Islamabad | Wall & Floor Home Interior',
        'desc': 'Explore 12+ luxury wall panel types: WPC fluted panels, PVC acoustic, 3D relief, PU charcoal, UV marble sheets & solid PS accent walls in Rawalpindi & Islamabad.',
        'keywords': 'Wall Panels Rawalpindi, WPC Fluted Panels Islamabad, UV Marble Sheet Pakistan, PVC Wall Panels, 3D Wall Panels Rawalpindi, PU Charcoal Panels',
        'canonical': 'https://www.wallnfloor.com/wall-panels.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_panels.webp',
        'hero_img': 'assets/cat_panels.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD WALL CLADDING & PANELS',
        'hero_title': 'LUXURY <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">WALL PANELS</em> IN PAKISTAN',
        'hero_desc': 'Transform feature walls in your TV lounge, master bedroom, and executive office with waterproof WPC fluted panels, 3D embossed relief, PU charcoal, and UV marble sheets. Complete 2026 price guide & expert installation in Rawalpindi & Islamabad.',
        'badges': ['✓ 12+ Panel Types', '✓ 100% Waterproof WPC & PVC', '✓ Zero Termite Risk', '✓ 1-Day Quick Installation'],
        'intro_eyebrow': 'ARCHITECTURAL WALL COVERINGS',
        'intro_h2': 'Why Choose Wall Panels for Home & Office Interior?',
        'intro_p': 'Wall panels provide instant architectural depth, sound insulation, and zero-maintenance durability for modern interiors. Whether you are creating a statement TV wall in DHA Islamabad, an acoustic office backdrop in Rawalpindi, or luxury bedroom wainscoting in Bahria Town, imported wall panels deliver high-end sophistication with zero paint maintenance.',
        'features': [
            {'title': 'Waterproof & Damp Proof', 'desc': 'Engineered WPC & PVC substrates withstand wall dampness, moisture, and high humidity.', 'icon': '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>'},
            {'title': '15+ Years Lifespan', 'desc': 'Impact-resistant solid polymer and composite structures resist scuffs and fading for decades.', 'icon': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>'},
            {'title': 'Acoustic Sound Dampening', 'desc': 'Fluted grooves and charcoal backing absorb echo and unwanted sound reflections in lounges.', 'icon': '<path d="M2 10v4"/><path d="M6 6v12"/><path d="M10 3v18"/><path d="M14 8v8"/><path d="M18 5v14"/><path d="M22 10v4"/>'},
            {'title': 'Quick Dry Installation', 'desc': 'Interlocking tongue & groove profiles install over existing paint or brick walls in a single day.', 'icon': '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 12 WALL PANEL SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized wall panel collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • WPC FLUTED', 'name': 'WPC Fluted Wall Panels', 'href': 'wpc-panel.html', 'desc': 'Waterproof wood-plastic composite fluted slats for modern TV walls & bed headboards.', 'price': 'PKR 850 – 2,200 / panel', 'btn': 'View WPC Panels →'},
            {'num': '02 • PVC CLADDING', 'name': 'PVC Wall Panels', 'href': 'pvc-panel.html', 'desc': 'Lightweight, termite-proof & 100% washable PVC wall cladding for quick room revamps.', 'price': 'PKR 450 – 1,200 / panel', 'btn': 'View PVC Panels →'},
            {'num': '03 • CHARCOAL SLATS', 'name': 'PU Charcoal & Fluted Panels', 'href': 'pu-panel.html', 'desc': 'High-density polyurethane acoustic panels with matte dark charcoal finish.', 'price': 'PKR 1,500 – 3,800 / panel', 'btn': 'View Charcoal Panels →'},
            {'num': '04 • UV MARBLE', 'name': 'UV Marble Sheets', 'href': 'marble-sheet.html', 'desc': '3mm high-gloss faux marble alternative sheets for luxury TV consoles & bath walls.', 'price': 'PKR 3,200 – 6,500 / sheet', 'btn': 'View Marble Sheets →'},
            {'num': '05 • ECO CHARCOAL', 'name': 'Bamboo Charcoal Sheets', 'href': 'bamboo-charcoal-sheets.html', 'desc': 'Eco-friendly moisture-absorbing charcoal composite sheets with metallic inlay.', 'price': 'PKR 4,000 – 8,500 / sheet', 'btn': 'View Bamboo Sheets →'},
            {'num': '06 • 3D TEXTURE', 'name': '3D Relief Wall Panels', 'href': '3d-wall-panel.html', 'desc': 'Architectural 3D geometric embossed wall tiles engineered for dramatic accent walls.', 'price': 'PKR 650 – 1,800 / panel', 'btn': 'View 3D Panels →'},
            {'num': '07 • TV CONSOLE', 'name': 'TV Lounge Accent Panels', 'href': 'tv-wall-panels.html', 'desc': 'Integrated LED back-lit fluted panels tailored specifically for TV console backdrops.', 'price': 'PKR 12,000 – 35,000 / setup', 'btn': 'View TV Panels →'},
            {'num': '08 • PS SOLID', 'name': 'PS Solid Core Panels', 'href': 'ps-solid-panel.html', 'desc': 'Impact-resistant polystyrene solid slats with natural timber grain feel.', 'price': 'PKR 750 – 1,950 / panel', 'btn': 'View PS Panels →'},
            {'num': '09 • NATURAL WOOD', 'name': 'Wooden Wall Panels', 'href': 'wooden-wall-panels.html', 'desc': 'Warm real timber veneer acoustic slat wall panels for cozy living rooms.', 'price': 'PKR 2,200 – 5,500 / panel', 'btn': 'View Wood Panels →'},
            {'num': '10 • EXTERIOR', 'name': 'Composite Exterior Cladding', 'href': 'composite-cladding.html', 'desc': 'All-weather exterior WPC louvers & elevation cladding resistant to heat & rain.', 'price': 'PKR 1,200 – 2,800 / sqft', 'btn': 'View Cladding →'},
            {'num': '11 • WATERPROOF', 'name': 'Waterproof Wall Panels', 'href': 'waterproof-panels.html', 'desc': '100% moisture-sealed wall panels designed for kitchens, basements & bathrooms.', 'price': 'PKR 900 – 2,500 / panel', 'btn': 'View Waterproof →'},
            {'num': '12 • METALLIC STRIP', 'name': 'Charcoal Accent Panels', 'href': 'charcoal-panels.html', 'desc': 'Premium metallic-strip charcoal panels with embedded LED lighting channels.', 'price': 'PKR 2,800 – 6,200 / panel', 'btn': 'View Accent Panels →'}
        ],
        'table_title': 'Wall Panel Material Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'WPC Fluted Panels', 'material': 'Wood Plastic Composite', 'thickness': '12mm – 24mm', 'price': 'PKR 850 – 2,200 / panel', 'usage': 'TV Lounges, Bedrooms & Offices'},
            {'type': 'PVC Wall Panels', 'material': 'Virgin PVC Resin', 'thickness': '7mm – 9mm', 'price': 'PKR 450 – 1,200 / panel', 'usage': 'Bedrooms, Hallways & Ceiling'},
            {'type': 'PU Charcoal Slats', 'material': 'Polyurethane + Charcoal', 'thickness': '12mm – 18mm', 'price': 'PKR 1,500 – 3,800 / panel', 'usage': 'Acoustic Walls & Executive Lounges'},
            {'type': 'UV Marble Sheets', 'material': 'PVC + Calcium Carbonate', 'thickness': '3.0mm', 'price': 'PKR 3,200 – 6,500 / sheet', 'usage': 'TV Console, Bath & Feature Walls'},
            {'type': 'Bamboo Charcoal Sheets', 'material': 'Bamboo Fiber Composite', 'thickness': '5mm – 8mm', 'price': 'PKR 4,000 – 8,500 / sheet', 'usage': 'Luxury Villa & Commercial Fitouts'}
        ]
    },

    {
        'filename': 'wall-blinds.html',
        'title': 'Window Blinds in Rawalpindi & Islamabad | Wall & Floor Home Interior',
        'desc': 'Explore 10+ custom window blinds: Zebra blinds, blackout roller, wooden venetian, motorized smart blinds & vertical office blinds in Rawalpindi & Islamabad.',
        'keywords': 'Window Blinds Rawalpindi, Zebra Blinds Islamabad, Roller Blinds Pakistan, Wooden Blinds Rawalpindi, Office Blinds, Motorized Blinds',
        'canonical': 'https://www.wallnfloor.com/wall-blinds.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_blinds.webp',
        'hero_img': 'assets/cat_blinds.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD WINDOW TREATMENT',
        'hero_title': 'LUXURY <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">WINDOW BLINDS</em> IN PAKISTAN',
        'hero_desc': 'Control daylight, privacy, and glare with precision. Custom-tailored zebra blinds, blackout roller shades, genuine wooden venetian slats, and smart motorized blinds for home & office. Complete 2026 price guide & expert fitting in Rawalpindi & Islamabad.',
        'badges': ['✓ 100% Custom Made', '✓ Dual Layer Zebra & Roller', '✓ Motorized Smart Automation', '✓ Free On-Site Measurement'],
        'intro_eyebrow': 'SOLAR & PRIVACY CONTROL',
        'intro_h2': 'Why Choose Custom Blinds for Home & Office?',
        'intro_p': 'Modern window blinds offer clean aesthetic lines, total sunlight management, and compact space savings compared to heavy drapery. Whether you are outfitting corporate offices in Rawalpindi, a master bedroom in DHA Islamabad, or a sunlit drawing room in Bahria Town, our custom window blinds deliver seamless privacy and glare protection.',
        'features': [
            {'title': 'Precision Light Control', 'desc': 'Adjust horizontal stripes or vertical louvers to filter soft natural light or block glare entirely.', 'icon': '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>'},
            {'title': '100% Thermal & UV Blocking', 'desc': 'Blackout and solar sunscreen fabrics reflect harmful UV rays, reducing summer AC energy costs.', 'icon': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'},
            {'title': 'Smart App & Remote Control', 'desc': 'Integrate window shades with Smart Life / Tuya app, handheld remotes & Alexa voice commands.', 'icon': '<rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>'},
            {'title': 'Dust-Resistant Fabrics', 'desc': 'Anti-static, stain-repellent synthetic fabrics wiped clean with a dry microfiber cloth.', 'icon': '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L12 3Z"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 10 WINDOW BLIND SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized window blind collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • DUAL LAYER', 'name': 'Zebra Day & Night Blinds', 'href': 'zebra-blinds.html', 'desc': 'Alternating sheer & solid horizontal stripes allowing instant view-through or privacy.', 'price': 'PKR 180 – 380 / sqft', 'btn': 'View Zebra Blinds →'},
            {'num': '02 • BLACKOUT', 'name': 'Blackout Roller Blinds', 'href': 'blackout-blinds.html', 'desc': '100% light sealing vinyl roller shades ideal for bedrooms, media rooms & boardrooms.', 'price': 'PKR 160 – 320 / sqft', 'btn': 'View Blackout →'},
            {'num': '03 • REAL WOOD', 'name': 'Wooden Venetian Blinds', 'href': 'wooden-blinds.html', 'desc': 'Genuine basswood & faux-wood 50mm horizontal slats bringing timeless corporate elegance.', 'price': 'PKR 320 – 650 / sqft', 'btn': 'View Wooden Blinds →'},
            {'num': '04 • COMMERCIAL', 'name': 'Office Vertical Blinds', 'href': 'vertical-blinds.html', 'desc': '89mm & 127mm vertical fabric louvers designed for wide floor-to-ceiling glass windows.', 'price': 'PKR 120 – 240 / sqft', 'btn': 'View Vertical Blinds →'},
            {'num': '05 • SUNSCREEN', 'name': 'Executive Office Blinds', 'href': 'office-blinds.html', 'desc': 'Solar-reflective 3% & 5% openness factor sunscreen shades reducing computer screen glare.', 'price': 'PKR 140 – 290 / sqft', 'btn': 'View Office Blinds →'},
            {'num': '06 • AUTOMATED', 'name': 'Smart Motorized Blinds', 'href': 'motorized-blinds.html', 'desc': 'Quiet tubular motor blinds controlled via smartphone app, remote control, or Alexa.', 'price': 'PKR 8,500 – 18,000 / motor', 'btn': 'View Motorized →'},
            {'num': '07 • CUSTOM LOGO', 'name': 'Custom Printed Blinds', 'href': 'printed-blinds.html', 'desc': 'HD custom graphic, brand logo & photo printed window roller shades for shops & offices.', 'price': 'PKR 220 – 450 / sqft', 'btn': 'View Printed Blinds →'},
            {'num': '08 • BALCONY', 'name': 'Outdoor Waterproof Blinds', 'href': 'outdoor-blinds.html', 'desc': 'Heavy-duty clear PVC weather guards protecting balconies & terraces from wind & rain.', 'price': 'PKR 250 – 480 / sqft', 'btn': 'View Outdoor Blinds →'},
            {'num': '09 • ROMAN FABRIC', 'name': 'Roman Fabric Shades', 'href': 'roman.html', 'desc': 'Elegant soft-folding fabric Roman shades for formal drawing & dining room windows.', 'price': 'PKR 220 – 420 / sqft', 'btn': 'View Roman Shades →'},
            {'num': '10 • INSULATING', 'name': 'Pleated Solar Shades', 'href': 'pleated.html', 'desc': 'Honeycomb cellular thermal pleated shades offering maximum insulation against summer heat.', 'price': 'PKR 200 – 390 / sqft', 'btn': 'View Pleated Shades →'}
        ],
        'table_title': 'Window Blind Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'Zebra Blinds', 'material': '100% Polyester Woven', 'thickness': '0.35mm', 'price': 'PKR 180 – 380 / sqft', 'usage': 'Living Rooms, Lounges & Offices'},
            {'type': 'Blackout Roller', 'material': '3-Ply PVC / Polyester', 'thickness': '0.45mm', 'price': 'PKR 160 – 320 / sqft', 'usage': 'Bedrooms & Conference Rooms'},
            {'type': 'Wooden Venetian', 'material': 'Natural Basswood / Faux Wood', 'thickness': '50mm Slats', 'price': 'PKR 320 – 650 / sqft', 'usage': 'Executive Offices & Libraries'},
            {'type': 'Vertical Blinds', 'material': 'Stain-Resistant Polyester', 'thickness': '89mm / 127mm', 'price': 'PKR 120 – 240 / sqft', 'usage': 'Large Glass Windows & Offices'}
        ]
    },

    {
        'filename': 'ceiling.html',
        'title': 'False Ceiling & LED Design in Rawalpindi & Islamabad | Wall & Floor',
        'desc': 'Modern false ceiling designs, gypsum board ceilings, PVC panels, 3D ceilings & LED cove lighting in Rawalpindi & Islamabad. Complete 2026 cost guide & installation.',
        'keywords': 'False Ceiling Rawalpindi, Gypsum Ceiling Islamabad, PVC Ceiling Panels, LED Cove Lighting Pakistan, Modern Ceiling Designs',
        'canonical': 'https://www.wallnfloor.com/ceiling.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_ceiling.webp',
        'hero_img': 'assets/cat_ceiling.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD ARCHITECTURAL CEILINGS',
        'hero_title': 'LUXURY <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">FALSE CEILINGS</em> IN PAKISTAN',
        'hero_desc': 'Transform overhead architectural spaces with modern gypsum board false ceilings, waterproof PVC ceiling tiles, 3D relief panels, and dimmable LED cove lighting. Complete 2026 price guide & expert installation in Rawalpindi & Islamabad.',
        'badges': ['✓ Gypsum & PVC Systems', '✓ Integrated LED Cove Channels', '✓ Acoustic Echo Reduction', '✓ Turnkey Framework & Finish'],
        'intro_eyebrow': 'OVERHEAD ELEGANCE & LIGHTING',
        'intro_h2': 'Why Invest in Modern Architectural False Ceilings?',
        'intro_p': 'False ceilings redefine interior height, conceal unsightly wiring & ducting, and provide ambient indirect LED lighting that turns plain rooms into luxury sanctuaries. Whether you are building a new villa in DHA Islamabad, remodeling a master bedroom in Bahria Town, or renovating an office in Rawalpindi, ceiling design is paramount.',
        'features': [
            {'title': 'Integrated Warm LED Coves', 'desc': 'Concealed LED strip channels create soft, glare-free perimeter halo illumination.', 'icon': '<path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>'},
            {'title': 'Thermal Insulation', 'desc': 'Air gap between structural slab and false ceiling insulates top floors from extreme summer heat.', 'icon': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'},
            {'title': 'Concealed Wiring & AC Ducts', 'desc': 'Hide electrical cables, copper pipes, split AC lines, and sound speakers seamlessly overhead.', 'icon': '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6v6H9z"/>'},
            {'title': 'Clean Light Weight Metal Frame', 'desc': 'Galvanized iron (GI) channels ensure rust-proof structural stability without sagging.', 'icon': '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 9 CEILING SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized ceiling collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • GYPSUM BOARD', 'name': 'Gypsum False Ceiling', 'href': 'gypsum-ceiling.html', 'desc': 'Seamless double-layer gypsum board ceilings with indirect cove lighting & smooth paint.', 'price': 'PKR 110 – 240 / sqft', 'btn': 'View Gypsum →'},
            {'num': '02 • WATERPROOF PVC', 'name': 'PVC Ceiling Panels', 'href': 'pvc-ceiling-panels.html', 'desc': 'Waterproof, lightweight PVC ceiling planks perfect for master baths, kitchens & balconies.', 'price': 'PKR 75 – 150 / sqft', 'btn': 'View PVC Ceilings →'},
            {'num': '03 • MODERN FLOATING', 'name': 'Modern False Ceiling Designs', 'href': 'false-ceiling.html', 'desc': 'Multi-level floating ceiling islands with ambient LED strip grooves & CNC wood cutouts.', 'price': 'PKR 140 – 320 / sqft', 'btn': 'View Modern Ceilings →'},
            {'num': '04 • TIMBER BAFFLE', 'name': 'Wooden Ceiling Planks', 'href': 'wooden-ceiling.html', 'desc': 'Rich natural timber finish baffle ceilings for warm dining rooms & luxury foyers.', 'price': 'PKR 220 – 550 / sqft', 'btn': 'View Wood Ceilings →'},
            {'num': '05 • 3D RELIEF', 'name': '3D Architectural Ceilings', 'href': '3d-ceiling-designs.html', 'desc': 'Embossed geometric & medallion 3D ceiling tiles for luxury drawing rooms & banquet halls.', 'price': 'PKR 180 – 380 / sqft', 'btn': 'View 3D Ceilings →'},
            {'num': '06 • LIGHTING TRACKS', 'name': 'LED Cove & Profile Lighting', 'href': 'cove-lighting.html', 'desc': 'Architectural aluminum magnetic profile tracks & dimmable warm LED cove lighting.', 'price': 'PKR 150 – 450 / rft', 'btn': 'View LED Cove →'},
            {'num': '07 • ACOUSTIC GRID', 'name': 'Commercial Grid Ceilings', 'href': 'ceiling-panels.html', 'desc': '2x2 acoustic mineral fiber grid ceiling tiles for corporate offices, schools & hospitals.', 'price': 'PKR 85 – 180 / sqft', 'btn': 'View Grid Ceilings →'},
            {'num': '08 • LED ISLANDS', 'name': 'LED Ceiling Light Islands', 'href': 'led-ceiling-designs.html', 'desc': 'Integrated linear LED ceiling fixtures & chandelier drop boxes engineered for lounges.', 'price': 'PKR 18,000 – 45,000 / setup', 'btn': 'View Light Islands →'},
            {'num': '09 • BORDER ACCENTS', 'name': 'Perimeter Decorative Borders', 'href': 'ceiling-borders.html', 'desc': 'Crown moulding perimeter accents framing recessed false ceiling coves.', 'price': 'PKR 90 – 220 / rft', 'btn': 'View Borders →'}
        ],
        'table_title': 'False Ceiling Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'Gypsum Board Ceiling', 'material': 'Elephant / Knauf Gypsum 12mm', 'thickness': '12mm Board + GI Frame', 'price': 'PKR 110 – 240 / sqft', 'usage': 'Living Rooms, Bedrooms & Drawing Rooms'},
            {'type': 'PVC Ceiling Panels', 'material': 'Waterproof PVC Laminated', 'thickness': '7mm – 8mm Planks', 'price': 'PKR 75 – 150 / sqft', 'usage': 'Bathrooms, Kitchens & Balconies'},
            {'type': 'Wooden Baffle Ceiling', 'material': 'WPC / MDF Veneered Slats', 'thickness': '50mm x 100mm Slats', 'price': 'PKR 220 – 550 / sqft', 'usage': 'Luxury Foyers, Executive Offices'}
        ]
    },

    {
        'filename': 'moulding.html',
        'title': 'PU Wall Moulding & Wainscoting in Rawalpindi & Islamabad | Wall & Floor',
        'desc': 'Polyurethane wall moulding, wainscoting frames, ceiling cornices, skirting boards & gold accent trims in Rawalpindi & Islamabad. Expert 2026 installation.',
        'keywords': 'Wall Moulding Rawalpindi, PU Wainscoting Islamabad, Skirting Boards Pakistan, Ceiling Cornices, Gold Accent Trims',
        'canonical': 'https://www.wallnfloor.com/moulding.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_moulding.webp',
        'hero_img': 'assets/cat_moulding.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD ARCHITECTURAL FRAMING',
        'hero_title': 'ELEGANT <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">WALL MOULDINGS</em> &amp; WAINSCOTING',
        'hero_desc': 'Add timeless Neoclassical architectural framing to drawing rooms, hallways, and master bedrooms with high-density polyurethane (PU) wall mouldings, dado wainscoting, skirting boards, and gold accent trims. Complete 2026 price guide in Rawalpindi & Islamabad.',
        'badges': ['✓ High-Density PU Material', '✓ Pre-Primed Ready for Paint', '✓ Crack & Moisture Proof', '✓ Factory Precision Cut Corners'],
        'intro_eyebrow': 'NEOCLASSICAL ARCHITECTURAL TRIMS',
        'intro_h2': 'Why Choose Polyurethane Wall Mouldings & Wainscoting?',
        'intro_p': 'PU wall mouldings offer sharp architectural definition without the heavy weight, cracking, or termite decay of traditional plaster or wood trims. Whether you are crafting luxury wall boxes in DHA Islamabad, hallway wainscoting in Bahria Town, or gold trim framing in Rawalpindi, polyurethane mouldings deliver flawless refinement.',
        'features': [
            {'title': 'High-Density Polyurethane', 'desc': 'Lightweight yet impact-resistant solid density synthetic polymer that never shrinks or warps.', 'icon': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'},
            {'title': 'Pre-Primed Smooth Finish', 'desc': 'Factory coated with white primer—ready to be painted in matte, satin, or metallic gold enamel.', 'icon': '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>'},
            {'title': 'Water & Termite Proof', 'desc': '100% impervious to humidity, damp wall moisture, rot, and termite destruction.', 'icon': '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>'},
            {'title': 'Seamless Mitred Installation', 'desc': 'Bonded with special PU adhesive for seamless joints and razor-sharp corner mitres.', 'icon': '<rect x="3" y="3" width="18" height="18" rx="2"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 10 MOULDING SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized moulding & wainscoting collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • PU FRAMES', 'name': 'Polyurethane Wall Moulding', 'href': 'wall-moulding.html', 'desc': 'Precision factory-primed PU wall trim profiles for elegant Classical wall box framing.', 'price': 'PKR 80 – 220 / rft', 'btn': 'View Wall Moulding →'},
            {'num': '02 • WAINSCOTING', 'name': 'Classic Wall Wainscoting', 'href': 'classic-wall-frames.html', 'desc': 'High-density wainscoting dado panel frames for hallways, staircases & dining rooms.', 'price': 'PKR 120 – 280 / rft', 'btn': 'View Wainscoting →'},
            {'num': '03 • BASEBOARDS', 'name': 'High-Density Skirting Boards', 'href': 'skirting.html', 'desc': 'Waterproof 3-inch to 6-inch PS & PU baseboards protecting lower walls from mop water.', 'price': 'PKR 95 – 240 / rft', 'btn': 'View Skirting →'},
            {'num': '04 • CORNICE', 'name': 'Ceiling Cornice Moulding', 'href': 'ceiling-moulding.html', 'desc': 'Decorative perimeter crown cornices connecting walls seamlessly to ceiling slabs.', 'price': 'PKR 110 – 260 / rft', 'btn': 'View Cornices →'},
            {'num': '05 • GOLD TRIMS', 'name': 'Gold & Metallic Accent Trims', 'href': 'gold-accent-trims.html', 'desc': 'Brushed gold, brass, and champagne metallic inlay T-profiles for modern feature walls.', 'price': 'PKR 140 – 350 / rft', 'btn': 'View Gold Trims →'},
            {'num': '06 • PANEL TRIMS', 'name': 'Decorative Panel Moulding', 'href': 'panel-moulding.html', 'desc': 'Intricate relief floral & geometric wall border trim profiles for luxury dining rooms.', 'price': 'PKR 90 – 210 / rft', 'btn': 'View Panel Moulding →'},
            {'num': '07 • MODERN SLIM', 'name': 'Modern Minimalist Wall Frames', 'href': 'modern-wall-frames.html', 'desc': 'Slim 15mm step profile wall frames for contemporary gallery walls & art frames.', 'price': 'PKR 70 – 160 / rft', 'btn': 'View Slim Frames →'},
            {'num': '08 • CORNER GUARD', 'name': 'Corner & Edge Mouldings', 'href': 'corner-moulding.html', 'desc': 'Protective L-shape and rounded corner trims preventing wall chip damage in corridors.', 'price': 'PKR 65 – 150 / rft', 'btn': 'View Corner Guards →'},
            {'num': '09 • DADO RAILS', 'name': 'Wall Border Strips', 'href': 'border-strips.html', 'desc': 'Decorative horizontal division rails framing dual-color wall paint or wallpaper.', 'price': 'PKR 75 – 180 / rft', 'btn': 'View Border Strips →'},
            {'num': '10 • ARCHITECTURAL', 'name': 'Custom Architectural Trims', 'href': 'decorative-trims.html', 'desc': 'Fluted column wraps, archway casings, and door frame architraves for grand entrances.', 'price': 'PKR 150 – 420 / rft', 'btn': 'View Custom Trims →'}
        ],
        'table_title': 'Wall Moulding Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'PU Wall Moulding', 'material': 'High-Density Polyurethane', 'thickness': '15mm – 40mm Width', 'price': 'PKR 80 – 220 / rft', 'usage': 'Drawing Rooms, Bedrooms & Hallways'},
            {'type': 'PU Skirting Boards', 'material': 'Waterproof Polystyrene / PU', 'thickness': '75mm – 150mm Height', 'price': 'PKR 95 – 240 / rft', 'usage': 'Floor Baseboards & Perimeter Protection'},
            {'type': 'Gold Accent Trims', 'material': 'Anodized Aluminum / Stainless Steel', 'thickness': '6mm – 20mm T-Profile', 'price': 'PKR 140 – 350 / rft', 'usage': 'Wall Panels & Marble Sheet Inlays'}
        ]
    },

    {
        'filename': 'flooring.html',
        'title': 'SPC, Laminate & Wooden Flooring in Rawalpindi & Islamabad | Wall & Floor',
        'desc': '100% Waterproof SPC flooring, commercial laminate, wooden parquet, herringbone & vinyl tile flooring in Rawalpindi & Islamabad. 2026 price guide & fitting.',
        'keywords': 'SPC Flooring Rawalpindi, Laminate Flooring Islamabad, Wooden Flooring Pakistan, Herringbone Flooring, Vinyl Flooring Rawalpindi',
        'canonical': 'https://www.wallnfloor.com/flooring.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_flooring.webp',
        'hero_img': 'assets/cat_flooring.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD PREMIUM FLOORING',
        'hero_title': 'PREMIUM <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">FLOORING SOLUTIONS</em> IN PAKISTAN',
        'hero_desc': 'Step onto luxury with 100% waterproof SPC rigid core flooring, AC4 commercial German laminate, natural wood parquet, luxury herringbone tiles, and heavy-duty gym rubber floors. Complete 2026 price guide & expert fitting in Rawalpindi & Islamabad.',
        'badges': ['✓ 100% Waterproof SPC Core', '✓ AC4 Scratch & Wear Layer', '✓ Click-Lock Glueless Installation', '✓ Built-in IXPE Acoustic Padding'],
        'intro_eyebrow': 'DURABLE & LUXURY FLOOR COVERINGS',
        'intro_h2': 'Why Choose SPC & Laminate Flooring Over Tiles?',
        'intro_p': 'Modern SPC rigid core and wooden laminate flooring provide warm underfoot comfort, noise reduction, and zero cold tile feeling during winter. Whether you are upgrading an apartment floor in DHA Islamabad, an executive suite in Rawalpindi, or a dining room in Bahria Town, imported click-lock floors offer unmatched beauty.',
        'features': [
            {'title': '100% Waterproof Rigid Core', 'desc': 'Stone Plastic Composite (SPC) core will never swell, warp, or cup even under standing water.', 'icon': '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>'},
            {'title': 'AC4 Wear Layer Protection', 'desc': 'Micro-ceramic wear layer resists high-heel scuffs, pet claws, and heavy foot traffic.', 'icon': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'},
            {'title': 'Built-In Acoustic IXPE Foam', 'desc': 'Underlayment padding absorbs footstep impact noise and dampens floor echo.', 'icon': '<path d="M2 10v4"/><path d="M6 6v12"/><path d="M10 3v18"/><path d="M14 8v8"/><path d="M18 5v14"/><path d="M22 10v4"/>'},
            {'title': 'Fast Click-Lock Fitting', 'desc': 'Precision UNILIN click lock joins planks seamlessly without glue or messy mortar in 1 day.', 'icon': '<rect x="3" y="3" width="18" height="18" rx="2"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 11 FLOORING SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized flooring collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • WATERPROOF SPC', 'name': 'SPC Rigid Core Flooring', 'href': 'spc-flooring.html', 'desc': '100% waterproof Stone Plastic Composite flooring with built-in IXPE sound underlayment.', 'price': 'PKR 195 – 380 / sqft', 'btn': 'View SPC Flooring →'},
            {'num': '02 • LAMINATE WOOD', 'name': 'Commercial Laminate Flooring', 'href': 'laminate-flooring.html', 'desc': 'AC4 heavy-duty commercial wooden laminate planks with natural timber grain textures.', 'price': 'PKR 150 – 290 / sqft', 'btn': 'View Laminate →'},
            {'num': '03 • HERRINGBONE', 'name': 'Luxury Herringbone SPC', 'href': 'herringbone-flooring.html', 'desc': 'Classic V-shaped herringbone parquet interlocking waterproof SPC tiles for grand lounges.', 'price': 'PKR 240 – 450 / sqft', 'btn': 'View Herringbone →'},
            {'num': '04 • HARDWOOD', 'name': 'Real Hardwood & Engineered Wood', 'href': 'wooden-flooring.html', 'desc': 'Oak, walnut & teak natural timber parquet flooring for master bedrooms & luxury villas.', 'price': 'PKR 650 – 1,600 / sqft', 'btn': 'View Hardwood →'},
            {'num': '05 • LVT VINYL', 'name': 'Flexible Vinyl Sheet & Tile', 'href': 'vinyl-flooring.html', 'desc': 'Heavy-duty 2mm/3mm LVT vinyl floor planks for budget-friendly residential spaces.', 'price': 'PKR 90 – 180 / sqft', 'btn': 'View Vinyl Flooring →'},
            {'num': '06 • KITCHEN & BATH', 'name': 'Waterproof Kitchen & Bath Floor', 'href': 'waterproof-flooring.html', 'desc': 'Seamless click-lock 5mm SPC tiles engineered specifically for wet high-moisture areas.', 'price': 'PKR 210 – 390 / sqft', 'btn': 'View Waterproof →'},
            {'num': '07 • COMMERCIAL', 'name': 'Executive Office Flooring', 'href': 'office-flooring.html', 'desc': 'Heavy foot-traffic commercial carpet tiles & anti-static vinyl flooring for corporate hubs.', 'price': 'PKR 130 – 280 / sqft', 'btn': 'View Office Floor →'},
            {'num': '08 • SPORTS RUBBER', 'name': 'Gym & Sports Rubber Flooring', 'href': 'gym-rubber-flooring.html', 'desc': 'High-impact 15mm-25mm shock-absorbing rubber interlocking tiles for home & commercial gyms.', 'price': 'PKR 220 – 480 / sqft', 'btn': 'View Gym Flooring →'},
            {'num': '09 • CARPET TILES', 'name': 'Luxury Carpet Flooring', 'href': 'carpet-flooring.html', 'desc': 'Wall-to-wall tufted broadloom carpets & modular soft acoustic carpet tiles for boardrooms.', 'price': 'PKR 110 – 320 / sqft', 'btn': 'View Carpet →'},
            {'num': '10 • OUTDOOR DECK', 'name': 'Outdoor WPC Decking', 'href': 'outdoor-flooring.html', 'desc': 'UV-stabilized wood-plastic composite outdoor terrace & poolside louver deck tiles.', 'price': 'PKR 450 – 950 / sqft', 'btn': 'View Outdoor Deck →'},
            {'num': '11 • TURF GRASS', 'name': 'Synthetic Artificial Grass', 'href': 'artificial-grass.html', 'desc': '25mm to 40mm lush green landscaping turf for lawns, rooftops, balconies & courtyards.', 'price': 'PKR 85 – 190 / sqft', 'btn': 'View Artificial Grass →'}
        ],
        'table_title': 'Flooring Material Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'SPC Rigid Core Floor', 'material': 'Stone Plastic Composite + IXPE', 'thickness': '4mm – 6.5mm', 'price': 'PKR 195 – 380 / sqft', 'usage': 'Homes, Kitchens, Offices & Basements'},
            {'type': 'Laminate Wooden Floor', 'material': 'HDF High Density Fiberboard', 'thickness': '8mm – 12mm AC4', 'price': 'PKR 150 – 290 / sqft', 'usage': 'Bedrooms, Lounges & Executive Cabins'},
            {'type': 'Herringbone SPC', 'material': 'Rigid Stone Polymer Parquet', 'thickness': '5mm Click-Lock', 'price': 'PKR 240 – 450 / sqft', 'usage': 'Luxury Drawing Rooms & Master Suites'}
        ]
    },

    {
        'filename': 'motorized-curtains.html',
        'title': 'Smart Motorized Curtains in Rawalpindi & Islamabad | Wall & Floor',
        'desc': 'Automated smart curtain tracks, remote control motorized curtains, Tuya/Alexa app integrated drapery, sheer & blackout curtains in Rawalpindi & Islamabad.',
        'keywords': 'Motorized Curtains Rawalpindi, Smart Curtains Islamabad, Automated Drapery Tracks, Electric Curtains Pakistan, Remote Control Curtains',
        'canonical': 'https://www.wallnfloor.com/motorized-curtains.html',
        'og_image': 'https://www.wallnfloor.com/assets/cat_curtains.webp',
        'hero_img': 'assets/cat_curtains.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD SMART AUTOMATION',
        'hero_title': 'SMART <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">MOTORIZED CURTAINS</em> IN PAKISTAN',
        'hero_desc': 'Experience effortless automated living with quiet electric curtain tracks, Smartphone App control, wireless remotes, and Alexa/Google Home voice commands. Custom sheer & blackout drapery tailored for high-ceiling villas in Rawalpindi & Islamabad.',
        'badges': ['✓ Tuya / Smart Life App Sync', '✓ Whisper-Quiet Motor (<30dB)', '✓ Voice Control (Alexa/Google)', '✓ Supports Heavy Fabrics (Up to 50kg)'],
        'intro_eyebrow': 'HOME AUTOMATION & LUXURY DRAPERY',
        'intro_h2': 'Why Automate Your Window Curtains?',
        'intro_p': 'Motorized smart curtains bring touchless elegance, energy efficiency, and security to your home. Open or close floor-to-ceiling drapery in double-height living rooms in DHA Islamabad, master bedrooms in Bahria Town, or executive penthouses in Rawalpindi with a single tap or voice command.',
        'features': [
            {'title': 'Smartphone App Scheduling', 'desc': 'Schedule curtains to open automatically at sunrise and close at dusk using Tuya or Smart Life app.', 'icon': '<rect x="5" y="2" width="14" height="20" rx="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>'},
            {'title': 'Hands-Free Voice Integration', 'desc': 'Compatible with Amazon Alexa and Google Assistant—just say "Alexa, close living room curtains".', 'icon': '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/>'},
            {'title': 'Touch-Motion Manual Override', 'desc': 'Gently pull the fabric by hand and the motor automatically takes over to smoothly slide the curtain.', 'icon': '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'},
            {'title': 'Whisper Quiet Motor Technology', 'desc': 'Heavy-duty electric motor operates at under 30 decibels—quieter than a whispered conversation.', 'icon': '<path d="M2 10v4"/><path d="M6 6v12"/><path d="M10 3v18"/><path d="M14 8v8"/><path d="M18 5v14"/><path d="M22 10v4"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 10 MOTORIZED CURTAIN SUBCATEGORIES',
        'catalog_p': 'Browse through our specialized smart curtain collections below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • SMART TRACKS', 'name': 'Smart Motorized Tracks', 'href': 'smart-tracks.html', 'desc': 'Silent heavy-duty aluminum motorized tracks custom-built for straight & curved windows.', 'price': 'PKR 14,000 – 28,000 / track', 'btn': 'View Smart Tracks →'},
            {'num': '02 • REMOTE CONTROL', 'name': 'Remote Control Curtains', 'href': 'remote-control-curtains.html', 'desc': 'Multi-channel wireless RF remote curtain system ideal for double-height foyer windows.', 'price': 'PKR 12,500 – 24,000 / unit', 'btn': 'View Remote Control →'},
            {'num': '03 • APP CONTROLLED', 'name': 'App & WiFi Controlled Curtains', 'href': 'app-controlled-curtains.html', 'desc': 'Tuya / Smart Life app automation allowing remote curtain control from anywhere in the world.', 'price': 'PKR 15,000 – 30,000 / unit', 'btn': 'View App Control →'},
            {'num': '04 • VOICE CONTROL', 'name': 'Voice Controlled Automation', 'href': 'voice-controlled-curtains.html', 'desc': 'Alexa & Google Home hands-free voice command integrated curtain motors.', 'price': 'PKR 16,500 – 32,000 / unit', 'btn': 'View Voice Control →'},
            {'num': '05 • SHEER FABRICS', 'name': 'Motorized Sheer Curtains', 'href': 'sheer.html', 'desc': 'Soft linen & sheer voiles diffusing daylight with whisper-quiet motorized glide.', 'price': 'PKR 180 – 350 / sqft', 'btn': 'View Motorized Sheers →'},
            {'num': '06 • HEAVY BLACKOUT', 'name': 'Motorized Blackout Curtains', 'href': 'blackout.html', 'desc': 'Heavy thermal-lined 100% room darkening velvet & jacquard automated drapery.', 'price': 'PKR 220 – 480 / sqft', 'btn': 'View Blackout Drapes →'},
            {'num': '07 • RIPPLE FOLD', 'name': 'Ripple Fold Motorized Drapes', 'href': 'ripple-fold.html', 'desc': 'Architectural S-fold ripple curtains maintaining perfect uniform S-waves along tracks.', 'price': 'PKR 210 – 420 / sqft', 'btn': 'View Ripple Fold →'},
            {'num': '08 • PLEATED DRAPES', 'name': 'Motorized Pleated Curtains', 'href': 'pleated.html', 'desc': 'Classic pinch-pleat automated curtains tailored for formal drawing & dining room windows.', 'price': 'PKR 190 – 390 / sqft', 'btn': 'View Pleated Drapes →'},
            {'num': '09 • BEDROOM SET', 'name': 'Master Bedroom Motorized Drapes', 'href': 'bedroom-curtains.html', 'desc': 'Dual-track motorized setup combining soft sheer & 100% blackout curtains for deep sleep.', 'price': 'PKR 350 – 750 / sqft', 'btn': 'View Bedroom Drapes →'},
            {'num': '10 • HOTEL SUITES', 'name': 'Hotel & Commercial Drapery', 'href': 'hotel-curtains.html', 'desc': 'Fire-retardant heavy-duty motorized curtain systems for auditoriums & luxury hotel suites.', 'price': 'PKR 250 – 580 / sqft', 'btn': 'View Commercial Drapes →'}
        ],
        'table_title': 'Motorized Curtain Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'Tuya Smart Motor Track', 'material': 'Anodized Aluminum + Copper Motor', 'thickness': 'Supports up to 50kg', 'price': 'PKR 14,000 – 28,000 / track', 'usage': 'Villas, Living Rooms & Master Bedrooms'},
            {'type': 'Motorized Sheer Fabrics', 'material': 'Linen & Polyester Sheer Voile', 'thickness': 'Light Diffusing', 'price': 'PKR 180 – 350 / sqft', 'usage': 'Daytime Light Filtration'},
            {'type': 'Motorized Blackout Drapes', 'material': 'Heavy Velvet / Thermal Lined', 'thickness': '100% Light Sealing', 'price': 'PKR 220 – 480 / sqft', 'usage': 'Nighttime Darkening & Home Cinema'}
        ]
    },

    {
        'filename': 'turnkey-interior-works.html',
        'title': 'Turnkey Interior Design & Execution in Rawalpindi & Islamabad | Wall & Floor',
        'desc': 'Complete home renovation, turnkey commercial office fitouts, bedroom styling, TV lounges, false ceilings & 3D finishing in Rawalpindi, DHA & Bahria Town.',
        'keywords': 'Turnkey Interior Rawalpindi, Home Renovation Islamabad, Commercial Interior Fitout, Bedroom Interior Design, Complete Interior Execution',
        'canonical': 'https://www.wallnfloor.com/turnkey-interior-works.html',
        'og_image': 'https://www.wallnfloor.com/assets/wf-turnkey.webp',
        'hero_img': 'assets/wf-turnkey.webp',
        'hero_eyebrow': 'RAWALPINDI & ISLAMABAD FULL RENOVATION SERVICES',
        'hero_title': 'COMPLETE <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">TURNKEY INTERIORS</em> IN PAKISTAN',
        'hero_desc': 'From conceptual 3D layout to final key handover. Comprehensive residential & commercial interior design execution, false ceilings, lighting, wall panelling, flooring, and custom wood works. Complete 2026 price guide in Rawalpindi & Islamabad.',
        'badges': ['✓ End-to-End Key Handover', '✓ 3D Visualization & Layout', '✓ Dedicated Site Manager', '✓ 100% Guaranteed On-Time Delivery'],
        'intro_eyebrow': 'COMPLETE RENOVATION & EXECUTION',
        'intro_h2': 'Why Choose Turnkey Interior Execution?',
        'intro_p': 'Managing multiple contractors for ceilings, electrical, paint, panelling, and flooring leads to delays and budget blowouts. Wall & Floor provides unified turnkey execution where every detail—from initial 3D architectural plan to final polish—is handled by our master craftsmen in DHA, Bahria Town, Islamabad & Rawalpindi.',
        'features': [
            {'title': 'Single Point Responsibility', 'desc': 'One dedicated project director manages civil, electrical, carpentry, panelling & finishing work.', 'icon': '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="20" y1="8" x2="20" y2="14"/><line x1="23" y1="11" x2="17" y2="11"/>'},
            {'title': '3D Photorealistic Renders', 'desc': 'Visualize every room in high resolution before any physical work starts on site.', 'icon': '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>'},
            {'title': 'Transparent BOQ Pricing', 'desc': 'Detailed itemized bill of quantities with guaranteed no hidden cost escalation.', 'icon': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>'},
            {'title': 'On-Time Guaranteed Handover', 'desc': 'Strict project milestones ensuring your home or office is delivered ready to occupy.', 'icon': '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>'}
        ],
        'catalog_eyebrow': 'COMPLETE CATALOG',
        'catalog_h2': 'EXPLORE OUR 10 TURNKEY INTERIOR SERVICES',
        'catalog_p': 'Browse through our specialized turnkey interior execution packages below. Click any category to view full specifications, design options, and gallery previews:',
        'subcategories': [
            {'num': '01 • FULL RESIDENTIAL', 'name': 'Complete Home Interior', 'href': 'complete-home-interior.html', 'desc': 'Full house turnkey interior design & execution package from ceiling slab to finished floor.', 'price': 'PKR 450 – 950 / sqft', 'btn': 'View Home Interior →'},
            {'num': '02 • CORPORATE', 'name': 'Executive Office Interior', 'href': 'office-interior.html', 'desc': 'Turnkey corporate office interiors, glass acoustic partitions, flooring & ceiling systems.', 'price': 'PKR 380 – 850 / sqft', 'btn': 'View Office Interior →'},
            {'num': '03 • COMMERCIAL', 'name': 'Commercial Interior Fitouts', 'href': 'commercial-interior.html', 'desc': 'Luxury retail store, showroom, restaurant & boutique interior renovation & fitout.', 'price': 'PKR 420 – 900 / sqft', 'btn': 'View Commercial →'},
            {'num': '04 • MASTER BEDROOM', 'name': 'Luxury Bedroom Interior', 'href': 'bedroom-interior.html', 'desc': 'Custom upholstered headboard walls, ambient cove lighting, wardrobe & SPC flooring.', 'price': 'PKR 180,000 – 450,000 / room', 'btn': 'View Bedroom Interior →'},
            {'num': '05 • MEDIA WALL', 'name': 'Modern TV Lounge Design', 'href': 'tv-lounge-interior.html', 'desc': 'Statement media wall console with UV marble, fluted WPC panels & concealed wiring.', 'price': 'PKR 120,000 – 320,000 / setup', 'btn': 'View TV Lounges →'},
            {'num': '06 • DRAWING ROOM', 'name': 'Formal Living Room Design', 'href': 'living-room-interior.html', 'desc': 'Wainscoting wall frames, velvet drapery, chandelier false ceiling & SPC parquet floor.', 'price': 'PKR 250,000 – 650,000 / room', 'btn': 'View Living Rooms →'},
            {'num': '07 • ESTATES', 'name': 'Villa & Estate Renovation', 'href': 'villa-interior.html', 'desc': 'High-end estate interior architectural makeover & custom bespoke finishing packages.', 'price': 'PKR 550 – 1,200 / sqft', 'btn': 'View Villa Interior →'},
            {'num': '08 • APARTMENTS', 'name': 'Apartment Interior Finishing', 'href': 'apartment-interior.html', 'desc': 'Space-optimized luxury apartment interior packages tailored for DHA & Bahria high-rises.', 'price': 'PKR 350,000 – 850,000 / unit', 'btn': 'View Apartments →'},
            {'num': '09 • KITCHENS', 'name': 'Kitchen Interior & Cabinetry', 'href': 'kitchen-finishing.html', 'desc': 'Acrylic & UV high-gloss kitchen cabinets, quartz countertops & tile backsplash finishing.', 'price': 'PKR 220,000 – 680,000 / kitchen', 'btn': 'View Kitchens →'},
            {'num': '10 • FULL REMODEL', 'name': 'Full Home Renovation', 'href': 'full-renovation.html', 'desc': 'Complete masonry, plumbing, electrical, ceiling, painting & surface transformation.', 'price': 'PKR 400 – 880 / sqft', 'btn': 'View Full Renovation →'}
        ],
        'table_title': 'Turnkey Interior Package Specs & 2026 Price Guide (PKR)',
        'specs_table': [
            {'type': 'Complete Home Turnkey', 'material': 'Civil + Woodwork + Ceiling + Floor', 'thickness': 'Full Turnkey Package', 'price': 'PKR 450 – 950 / sqft', 'usage': 'New Houses, Villas & Complete Remodels'},
            {'type': 'Corporate Office Fitout', 'material': 'Glass Partitions + Grid Ceiling + Flooring', 'thickness': 'Commercial Standard', 'price': 'PKR 380 – 850 / sqft', 'usage': 'Executive Offices & Commercial Workspaces'},
            {'type': 'TV Lounge Media Wall', 'material': 'WPC Fluted + UV Marble Sheet + LED', 'thickness': 'Custom Console Setup', 'price': 'PKR 120,000 – 320,000 / setup', 'usage': 'Feature Walls in Lounges & Bedrooms'}
        ]
    }
]

def generate_subcategories_html(subcats):
    cards = []
    for s in subcats:
        card = f'''        <!-- Card -->
        <div class="subtype-card">
          <div class="subtype-card-content">
            <span class="subtype-num-badge">{s['num']}</span>
            <h3 class="subtype-card-h3"><a href="{s['href']}">{s['name']}</a></h3>
            <p class="subtype-card-p">{s['desc']}</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">{s['price']}</span>
            <a href="{s['href']}" class="subtype-card-btn">{s['btn']}</a>
          </div>
        </div>'''
        cards.append(card)
    return '\n\n'.join(cards)

def generate_features_html(features):
    cards = []
    for f in features:
        card = f'''        <div class="wf-feature-card">
          <div style="width:48px; height:48px; border-radius:10px; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.28); display:flex; align-items:center; justify-content:center; margin-bottom:1rem; box-shadow:0 4px 12px rgba(212,163,74,0.15);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{f['icon']}</svg>
          </div>
          <h4 class="wf-feature-h4">{f['title']}</h4>
          <p class="wf-feature-p">{f['desc']}</p>
        </div>'''
        cards.append(card)
    return '\n'.join(cards)

def generate_table_rows(specs):
    rows = []
    for r in specs:
        row = f'''            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff; text-align:center;">{r['type']}</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim); text-align:center;">{r['material']}</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim); text-align:center;">{r['thickness']}</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600; text-align:center;">{r['price']}</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim); text-align:center;">{r['usage']}</td>
            </tr>'''
        rows.append(row)
    return '\n'.join(rows)

new_thead_html = '''<thead>
            <tr style="border-bottom:2px solid var(--accent-gold); background:rgba(212,163,74,0.12);">
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">Category Type</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">Material / Substrate</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">Specs / Thickness</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">2026 Price Guide (PKR)</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">Ideal Application</th>
            </tr>
          </thead>'''

for page in category_pages_data:
    content = template_html
    
    # 1. Update Title & Meta
    content = re.sub(r'<title>.*?</title>', f'<title>{page["title"]}</title>', content)
    content = re.sub(r'<meta name="description" content=".*?" />', f'<meta name="description" content="{page["desc"]}" />', content)
    content = re.sub(r'<meta name="keywords" content=".*?" />', f'<meta name="keywords" content="{page["keywords"]}" />', content)
    content = re.sub(r'<link rel="canonical" href=".*?" />', f'<link rel="canonical" href="{page["canonical"]}" />', content)
    content = re.sub(r'<meta property="og:title" content=".*?" />', f'<meta property="og:title" content="{page["title"]}" />', content)
    content = re.sub(r'<meta property="og:description" content=".*?" />', f'<meta property="og:description" content="{page["desc"]}" />', content)
    content = re.sub(r'<meta property="og:url" content=".*?" />', f'<meta property="og:url" content="{page["canonical"]}" />', content)
    content = re.sub(r'<meta property="og:image" content=".*?" />', f'<meta property="og:image" content="{page["og_image"]}" />', content)
    content = re.sub(r'<meta name="twitter:title" content=".*?" />', f'<meta name="twitter:title" content="{page["title"]}" />', content)
    content = re.sub(r'<meta name="twitter:description" content=".*?" />', f'<meta name="twitter:description" content="{page["desc"]}" />', content)
    content = re.sub(r'<meta name="twitter:image" content=".*?" />', f'<meta name="twitter:image" content="{page["og_image"]}" />', content)

    # 2. Hero Section Replacement
    hero_badges_html = '\n'.join([f'        <span style="padding:0.4rem 0.9rem; background:rgba(212,163,74,0.12); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-size:0.8rem; color:var(--accent-gold); font-weight:500;">{b}</span>' for b in page['badges']])
    
    old_hero_regex = r'<!-- HERO BANNER SECTION -->.*?<!-- SEO CONTENT & FEATURES SECTION -->'
    new_hero_html = f'''<!-- HERO BANNER SECTION -->
  <section class="wf-reveal" style="position:relative; min-height:65vh; padding-top:140px; padding-bottom:var(--section-y); display:flex; align-items:center; overflow:hidden;">
    <img decoding="async" src="{page['hero_img']}" alt="{page['title']}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; z-index:0;" width="1024" height="1024" loading="eager" fetchpriority="high" />
    <div style="position:absolute; inset:0; background:rgba(12,10,8,0.68); backdrop-filter:blur(4px); -webkit-backdrop-filter:blur(4px); z-index:1;"></div>
    
    <div style="position:relative; z-index:2; width:min(1240px, 100% - 2 * var(--gutter)); margin-inline:auto; text-align:center;">
      <span class="wf-eyebrow wf-reveal-child" style="letter-spacing:0.18em; font-weight:600; color:var(--accent-gold); font-size:0.82rem;">{page['hero_eyebrow']}</span>
      <h1 class="wf-reveal-child" style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(2.2rem, 1.8rem + 2.5vw, 3.8rem); color:var(--text-strong); margin:0.6rem 0 1.2rem; line-height:1.1;">
        {page['hero_title']}
      </h1>
      <p class="wf-reveal-child" style="color:var(--text-dim); font-weight:300; font-size:1.05rem; max-width:68ch; margin:0 auto 2.4rem; line-height:1.65;">
        {page['hero_desc']}
      </p>

      <!-- Quick Action Badges -->
      <div style="display:flex; align-items:center; justify-content:center; gap:0.8rem; flex-wrap:wrap; margin-top:1.5rem;">
{hero_badges_html}
      </div>
    </div>
  </section>

  <!-- SEO CONTENT & FEATURES SECTION -->'''
    content = re.sub(old_hero_regex, new_hero_html, content, flags=re.DOTALL)

    # 3. Intro Section (Centered Layout)
    old_intro_regex = r'<!-- Section Title \(Centered Layout\) -->.*?<!-- Features Cards Grid -->'
    new_intro_html = f'''<!-- Section Title (Centered Layout) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-bottom:2.8rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">{page['intro_eyebrow']}</span>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1vw, 2.4rem); color:var(--text-strong); margin:0 0 1.2rem; text-align:center; line-height:1.2;">
          {page['intro_h2']}
        </h2>
        <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; max-width:720px; margin:0 auto 2.8rem; text-align:center !important;">
          {page['intro_p']}
        </p>
      </div>

      <!-- Features Cards Grid -->'''
    content = re.sub(old_intro_regex, new_intro_html, content, flags=re.DOTALL)

    # 4. Features Grid Cards
    features_html = generate_features_html(page['features'])
    old_features_grid_regex = r'<div class="wf-features-grid">.*?</div>\n\n      <!-- 14 SUBTYPES GRID SECTION'
    new_features_grid_html = f'''<div class="wf-features-grid">
{features_html}
      </div>

      <!-- 14 SUBTYPES GRID SECTION'''
    content = re.sub(old_features_grid_regex, new_features_grid_html, content, flags=re.DOTALL)

    # 5. Catalog Header & Cards
    old_catalog_header_regex = r'<!-- 14 SUBTYPES GRID SECTION \(Centered\) -->.*?<div class="subtypes-showcase-grid">'
    new_catalog_header_html = f'''<!-- 14 SUBTYPES GRID SECTION (Centered) -->
      <div style="text-align:center; max-width:850px; margin-inline:auto; margin-top:4rem; margin-bottom:2.5rem;">
        <span style="font-family:var(--font-serif); font-size:0.78rem; letter-spacing:0.22em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.5rem; text-align:center;">{page['catalog_eyebrow']}</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase; text-align:center;">
          {page['catalog_h2']}
        </h2>
        <p style="color:var(--text-dim); font-size:1.02rem; line-height:1.7; max-width:680px; margin:0 auto; text-align:center !important;">
          {page['catalog_p']}
        </p>
      </div>

      <div class="subtypes-showcase-grid">'''
    content = re.sub(old_catalog_header_regex, new_catalog_header_html, content, flags=re.DOTALL)

    # Subcategories Cards Grid
    subcats_html = generate_subcategories_html(page['subcategories'])
    old_cards_regex = r'<div class="subtypes-showcase-grid">.*?</div>\n\n    </div>\n  </section>\n\n  <!-- TECHNICAL SPECIFICATIONS'
    new_cards_html = f'''<div class="subtypes-showcase-grid">\n\n{subcats_html}\n\n      </div>\n\n    </div>\n  </section>\n\n  <!-- TECHNICAL SPECIFICATIONS'''
    content = re.sub(old_cards_regex, new_cards_html, content, flags=re.DOTALL)

    # 6. Table Section Title
    table_title_regex = r'<h3 style="font-family:var\(--font-display\); font-weight:500; font-size:clamp\(1\.6rem, 1\.3rem \+ 1vw, 2\.2rem\); color:var\(--text-strong\); margin:0 0 0\.8rem; text-transform:uppercase;">\s*Wallpaper Material Specs &amp; 2026 Price Guide \(PKR\)\s*</h3>'
    new_table_title_html = f'''<h3 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.6rem, 1.3rem + 1vw, 2.2rem); color:var(--text-strong); margin:0 0 0.8rem; text-transform:uppercase;">
          {page['table_title']}
        </h3>'''
    content = re.sub(table_title_regex, new_table_title_html, content)

    # 7. Table <thead>
    old_thead_regex = r'<thead>.*?</thead>'
    content = re.sub(old_thead_regex, new_thead_html, content, flags=re.DOTALL)

    # 8. Table <tbody> rows
    table_rows_html = generate_table_rows(page['specs_table'])
    old_table_rows_regex = r'<tbody>.*?</tbody>'
    new_table_rows_html = f'''<tbody>\n{table_rows_html}\n          </tbody>'''
    content = re.sub(old_table_rows_regex, new_table_rows_html, content, flags=re.DOTALL)

    # Save file
    filepath = os.path.join('f:/Wallnfloor/project', page['filename'])
    with open(filepath, 'w', encoding='utf-8') as out_f:
        out_f.write(content)
    print(f"Successfully generated category page: {page['filename']}")

print("\nAll 7 category landing pages updated with 5-column specs tables and category titles successfully!")
