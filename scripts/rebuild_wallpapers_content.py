import os

# Read existing wallpapers.html to preserve helmet and bottom scripts
with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract from <script type="text/x-dc" to end of file
script_start = content.find('<script type="text/x-dc"')
tail_scripts = content[script_start:]

html_code = '''<!DOCTYPE html>
<html lang="en">
<head>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8770030989673919" crossorigin="anonymous"></script>
<link rel="icon" type="image/webp" href="assets/mark-light.webp?v=10">
<link rel="icon" type="image/png" href="assets/mark-light.png?v=10">
<link rel="shortcut icon" href="favicon.ico?v=10">

<link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>

<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="./support.js?v=2" defer></script>

<!-- Core Technical SEO -->
<title>Wallpapers in Rawalpindi & Islamabad | Wall & Floor Home Interior</title>
<meta name="description" content="Explore 500+ premium wallpaper designs, 3D photo murals, vinyl, suede, non-woven & metallic textures in Rawalpindi & Islamabad. Complete 2026 price guide & expert installation." />
<meta name="keywords" content="Wallpapers Rawalpindi, Wallpapers Islamabad, 3D Wallpaper Pakistan, Vinyl Wallpaper Rawalpindi, Luxury Wall Coverings, Wallpaper Shop Islamabad" />
<link rel="canonical" href="https://www.wallnfloor.com/wallpapers.html" />
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
<meta name="author" content="Wall & Floor Home Interior" />
<meta name="theme-color" content="#100D0B" />
<meta name="referrer" content="strict-origin-when-cross-origin" />

<!-- Open Graph / Facebook / WhatsApp -->
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Wall & Floor Home Interior" />
<meta property="og:locale" content="en_PK" />
<meta property="og:title" content="Wallpapers in Rawalpindi & Islamabad | Wall & Floor Home Interior" />
<meta property="og:description" content="Explore 500+ premium wallpaper designs, 3D photo murals, vinyl, suede, non-woven & metallic textures in Rawalpindi & Islamabad. Complete 2026 price guide & expert installation." />
<meta property="og:url" content="https://www.wallnfloor.com/wallpapers.html" />
<meta property="og:image" content="https://www.wallnfloor.com/assets/cat_wallpapers.webp" />

<!-- Twitter Cards -->
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="Wallpapers in Rawalpindi & Islamabad | Wall & Floor Home Interior" />
<meta name="twitter:description" content="Explore 500+ premium wallpaper designs, 3D photo murals, vinyl, suede, non-woven & metallic textures in Rawalpindi & Islamabad. Complete 2026 price guide & expert installation." />
<meta name="twitter:image" content="https://www.wallnfloor.com/assets/cat_wallpapers.webp" />

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": [
    "LocalBusiness",
    "HomeAndConstructionBusiness"
  ],
  "@id": "https://www.wallnfloor.com/#organization",
  "name": "Wall & Floor Home Interior",
  "legalName": "Wall & Floor Home Interior Pakistan",
  "url": "https://www.wallnfloor.com",
  "logo": {
    "@type": "ImageObject",
    "url": "https://www.wallnfloor.com/assets/mark-light.webp"
  },
  "image": "https://www.wallnfloor.com/assets/cat_wallpapers.webp",
  "telephone": "+923002444460",
  "email": "info@wallnfloor.com",
  "priceRange": "$$",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Shop # 1, Ashraf Plaza, Opposite Meezan Bank, Adyala Road",
    "addressLocality": "Rawalpindi",
    "addressRegion": "Punjab",
    "postalCode": "46000",
    "addressCountry": "PK"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 33.5550243,
    "longitude": 73.0564749
  },
  "areaServed": [
    "Rawalpindi",
    "Islamabad",
    "Lahore",
    "Karachi",
    "Peshawar"
  ],
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday"
      ],
      "opens": "09:00",
      "closes": "21:00"
    }
  ],
  "sameAs": [
    "https://www.facebook.com/wallnfloor16/",
    "https://www.instagram.com/wallnfloor_lnterior/",
    "https://www.linkedin.com/company/wallnfloor"
  ]
}
</script>

<style>
/* Page Loader CSS */
@keyframes wfPageFade { from { opacity: 1; visibility: visible; } to { opacity: 0; visibility: hidden; } }
@keyframes wfPulse { 0% { transform: scale(0.95); opacity: 0.3; } 50% { transform: scale(1.05); opacity: 0.7; } 100% { transform: scale(0.95); opacity: 0.3; } }
.wf-page-loader { position: fixed; inset: 0; background: var(--bg); z-index: 38; display: flex; align-items: center; justify-content: center; pointer-events: none; animation: wfPageFade 0.6s ease-out 0.2s forwards; }

.wf-mobile-drawer {
  position: fixed !important;
  inset: 0 !important;
  z-index: 100 !important;
  background: rgba(16,13,11,0.97) !important;
  backdrop-filter: blur(8px) !important;
  -webkit-backdrop-filter: blur(8px) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  overflow-y: auto !important;
  opacity: 0 !important;
  transform: translateX(100%) !important;
  pointer-events: none !important;
  transition: opacity 0.28s ease, transform 0.28s ease !important;
}

/* Feature Grid Cards */
.wf-features-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 1.4rem;
    margin: 2.5rem 0 3.5rem;
}
.wf-feature-card {
    background: rgba(26, 22, 19, 0.7);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 10px;
    padding: 1.5rem;
    transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
}
.wf-feature-card:hover {
    transform: translateY(-4px);
    border-color: var(--accent-gold);
    box-shadow: 0 10px 24px rgba(0,0,0,0.35);
}
.wf-feature-icon {
    font-size: 1.8rem;
    margin-bottom: 0.8rem;
    display: inline-block;
}
.wf-feature-h4 {
    font-family: var(--font-display);
    font-size: 1.1rem;
    color: #ffffff;
    margin: 0 0 0.5rem;
    font-weight: 600;
}
.wf-feature-p {
    font-size: 0.88rem;
    color: var(--text-dim);
    line-height: 1.55;
    margin: 0;
}

/* Subcategories 14 Showcase Grid */
.subtypes-showcase-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 1.5rem;
    margin: 2.5rem 0 4rem;
}
.subtype-card {
    background: rgba(22, 19, 16, 0.9);
    border: 1px solid rgba(212, 163, 74, 0.22);
    border-radius: 12px;
    padding: 1.6rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    transition: transform 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease;
}
.subtype-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-gold), transparent);
    opacity: 0;
    transition: opacity 0.35s ease;
}
.subtype-card:hover {
    transform: translateY(-6px);
    border-color: var(--accent-gold);
    box-shadow: 0 14px 30px rgba(0,0,0,0.5);
}
.subtype-card:hover::before {
    opacity: 1;
}
.subtype-num-badge {
    font-family: var(--font-display);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: var(--accent-gold);
    background: rgba(212, 163, 74, 0.12);
    border: 1px solid rgba(212, 163, 74, 0.3);
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    display: inline-block;
    margin-bottom: 0.8rem;
    text-transform: uppercase;
}
.subtype-card-h3 {
    font-family: var(--font-display);
    font-size: 1.25rem;
    color: #ffffff;
    margin: 0 0 0.6rem;
    font-weight: 600;
    line-height: 1.3;
}
.subtype-card-h3 a {
    color: #ffffff;
    text-decoration: none;
    transition: color 0.2s ease;
}
.subtype-card-h3 a:hover {
    color: var(--accent-gold);
}
.subtype-card-p {
    font-size: 0.9rem;
    color: var(--text-dim);
    line-height: 1.6;
    margin-bottom: 1.3rem;
}
.subtype-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.8rem;
    margin-top: auto;
    padding-top: 1rem;
    border-top: 1px solid rgba(212, 163, 74, 0.12);
}
.subtype-price-badge {
    font-size: 0.75rem;
    color: var(--accent-gold);
    font-weight: 500;
}
.subtype-card-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #ffffff;
    text-decoration: none;
    background: rgba(212, 163, 74, 0.15);
    padding: 0.5rem 0.9rem;
    border-radius: 4px;
    border: 1px solid rgba(212, 163, 74, 0.35);
    transition: all 0.25s ease;
}
.subtype-card-btn:hover {
    background: var(--accent-gold);
    color: #100D0B;
    border-color: var(--accent-gold);
}

/* Related Blogs Grid */
.subcat-related-blogs {
    padding-block: 3.5rem 4rem;
    background: rgba(20, 17, 15, 0.95);
    border-top: 1px solid rgba(212, 163, 74, 0.25);
    border-radius: 12px;
    margin-block: 3.5rem;
}
.subcat-blogs-container {
    width: min(1240px, 100% - 2 * var(--gutter));
    margin-inline: auto;
}
.subcat-blogs-header {
    text-align: center;
    margin-bottom: 2.2rem;
}
.subcat-blogs-eyebrow {
    font-family: var(--font-serif);
    font-size: 0.72rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: var(--accent-gold);
    display: block;
    margin-bottom: 0.4rem;
}
.subcat-blogs-title {
    font-family: var(--font-display);
    font-size: clamp(1.6rem, 3.5vw, 2.2rem);
    color: #ffffff;
    margin: 0;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.subcat-blogs-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.5rem;
    padding-inline: 1rem;
}
.subcat-blog-card {
    background: rgba(34, 30, 27, 0.75);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 10px;
    overflow: hidden;
    text-decoration: none;
    display: flex;
    flex-direction: column;
    transition: transform 0.35s ease, box-shadow 0.35s ease, border-color 0.35s ease;
}
.subcat-blog-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 28px rgba(0,0,0,0.45);
    border-color: var(--accent-gold);
}
.subcat-blog-img-box {
    width: 100%;
    height: 180px;
    overflow: hidden;
    position: relative;
}
.subcat-blog-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.5s ease;
}
.subcat-blog-card:hover .subcat-blog-img {
    transform: scale(1.06);
}
.subcat-blog-content {
    padding: 1.3rem;
    display: flex;
    flex-direction: column;
    flex-grow: 1;
}
.subcat-blog-cat {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: var(--accent-gold);
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.subcat-blog-card-h3 {
    font-family: var(--font-display);
    font-size: 1.1rem;
    color: #ffffff !important;
    line-height: 1.35;
    margin: 0 0 0.5rem;
}
.subcat-blog-desc {
    font-size: 0.84rem;
    color: var(--text-dim);
    line-height: 1.5;
    margin: 0;
}

.header-nav-desktop a {
  font-size: 0.85rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  font-weight: 500;
  color: var(--text-dim) !important;
  white-space: nowrap;
  flex: none;
  text-decoration: none !important;
  position: relative;
  padding-block: 0.25rem;
  transition: color 0.25s ease, transform 0.25s ease;
}
.header-nav-desktop a:hover {
  color: #FFFFFF !important;
  transform: translateY(-1px);
}

@media (max-width: 900px) {
  .subcat-blogs-grid { grid-template-columns: repeat(2, 1fr) !important; }
}
@media (max-width: 640px) {
  .subcat-blogs-grid { grid-template-columns: 1fr !important; }
  .subtypes-showcase-grid { grid-template-columns: 1fr !important; }
  .wf-features-grid { grid-template-columns: 1fr !important; }
}
</style>
</head>
<body>

<x-dc>

<helmet>
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/fonts.css" media="print" onload="this.media='all'">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/colors.css" media="print" onload="this.media='all'">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/typography.css" media="print" onload="this.media='all'">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/spacing.css" media="print" onload="this.media='all'">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/base.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/components/ui.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/styles.css?v=9">
  <script src="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/_ds_bundle.js"></script>
</helmet>

<div style="background:var(--bg); color:var(--text); font-family:var(--font-body); position:relative;">
  <div class="wf-page-loader" id="pageLoader" style="position:fixed; inset:0; z-index:38; display:flex; align-items:center; justify-content:center; pointer-events:none; background:var(--bg); opacity:0; visibility:hidden; transition:opacity 0.3s ease;"><img decoding="async" loading="lazy" alt="Mark Dark - Wall & Floor Home Interior" src="assets/mark-dark.webp?v=10" style="width: 48px; opacity: 0.5;" width="150" height="151" fetchpriority="high" /></div>

  <!-- 01 HEADER -->
  <header style="{{ headerStyle }}">
    <div style="width:min(1320px, 100% - 2 * var(--gutter)); margin-inline:auto; display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:1.2rem; padding-block:1rem;">
      <a href="index.html" class="wf-logo" aria-label="Wall & Floor home">
        <img decoding="async" loading="eager" fetchpriority="high" src="assets/mark-dark.webp?v=10" alt="Wall & Floor Logo" width="150" height="151" />
        <span class="wf-logo-text">
          <span class="wf-logo-title">WALL <span class="wf-amp">&amp;</span> FLOOR</span>
          <span class="wf-logo-sub"><span class="wf-logo-sub-text">Home <span class="wf-red-text">Interior</span></span></span>
        </span>
      </a>
      <nav style="display:flex; align-items:center; gap:1.6rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html">Home</a>
        <a href="about-us.html">About</a>
        <a href="contact-us.html">Contact Us</a>
        <a href="blog.html">Blog</a>
      </nav>
      <div style="display:flex; align-items:center; gap:1rem; flex:none; justify-self:end;">
        <a href="https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20am%20interested%20in%20your%20wallpaper%20collection." target="_blank" rel="noopener" class="wf-btn wf-btn--primary wf-get-quote-btn" style="white-space:nowrap; padding:0.5rem 0.9rem; font-size:0.68rem;">Get Quote</a>
        <button onClick="{{ toggleMenu }}" aria-label="Open menu" style="display:inline-flex; align-items:center; justify-content:center; width:2.4rem; height:2.4rem; border-radius:var(--radius-xs); border:1px solid var(--border-strong); background:rgba(255,255,255,0.04); color:var(--text-strong); cursor:pointer;" class="header-menu-btn">
          <svg viewBox="0 0 24 24" width="18" fill="none" stroke="currentColor" stroke-width="1.6"><line x1="3" y1="7" x2="21" y2="7"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="17" x2="21" y2="17"/></svg>
        </button>
      </div>
    </div>
  </header>

  <!-- MOBILE DRAWER -->
  <div class="wf-mobile-drawer" style="{{ drawerStyle }}">
    <div style="display:flex; align-items:center; justify-content:space-between; padding:1.2rem 1.4rem; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0;">
      <span style="font-family:var(--font-display); font-size:0.9rem; font-weight:700; letter-spacing:0.18em; text-transform:uppercase; color:var(--accent-gold);">WALL &amp; FLOOR</span>
      <button onClick="{{ closeMenu }}" aria-label="Close menu" style="width:2.4rem; height:2.4rem; display:inline-flex; align-items:center; justify-content:center; border:1px solid rgba(212,163,74,0.4); background:rgba(255,255,255,0.06); color:#FFFFFF; cursor:pointer; border-radius:4px;">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
    <div style="display:flex; align-items:stretch; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0; background:rgba(255,255,255,0.02);">
      <a href="index.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">Home</a>
      <a href="about-us.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">About</a>
      <a href="contact-us.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">Contact</a>
      <a href="blog.html" onClick="{{ closeMenu }}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; text-align:center; text-decoration:none;">Blog</a>
    </div>
    <!-- Categories accordion -->
    <div style="flex-shrink:0; border-bottom:1px solid rgba(212,163,74,0.25);">
      <button onClick="{{ toggleDrawerCats }}" style="width:100%; display:flex; align-items:center; justify-content:space-between; padding:1.1rem 1.4rem; background:transparent; border:none; cursor:pointer; color:#FFFFFF;">
        <span style="font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:var(--accent-gold);">Categories</span>
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" style="{{ drawerCatsChevronStyle }}"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <sc-if value="{{ drawerCatsOpen }}" hint-placeholder-val="{{ false }}">
        <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.6rem; padding:0.4rem 1.2rem 1.2rem; background:rgba(0,0,0,0.3);">
          <a href="wallpapers.html" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wallpapers</a>
          <a href="index.html#wall-panels" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Panels</a>
          <a href="index.html#wall-blinds" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Wall Blinds</a>
          <a href="index.html#ceiling" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Ceiling</a>
          <a href="index.html#moulding" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Moulding</a>
          <a href="index.html#flooring" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Flooring</a>
          <a href="index.html#curtains" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Motorized Curtains</a>
          <a href="index.html#turnkey" onClick="{{ closeMenu }}" style="padding:0.75rem 0.5rem; font-family:var(--font-display); font-size:0.75rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; color:#FFFFFF; background:rgba(255,255,255,0.05); border:1px solid rgba(212,163,74,0.3); text-align:center; display:block; text-decoration:none; border-radius:2px;">Turnkey Interior</a>
        </div>
      </sc-if>
    </div>
    <div style="padding:1.4rem; flex-shrink:0;">
      <a href="https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20am%20interested%20in%20your%20wallpaper%20collection." target="_blank" rel="noopener" onClick="{{ closeMenu }}" class="wf-btn wf-btn--primary" style="width:100%; text-align:center; display:block; padding:0.9rem; font-size:0.85rem; font-weight:700;">Get Quote on WhatsApp</a>
    </div>
  </div>

  <!-- HERO BANNER SECTION -->
  <section class="wf-reveal" style="position:relative; min-height:65vh; padding-top:140px; padding-bottom:var(--section-y); display:flex; align-items:center; overflow:hidden;">
    <img decoding="async" src="assets/cat_wallpapers.webp" alt="Wallpapers in Islamabad and Rawalpindi" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; z-index:0;" width="1024" height="1024" loading="eager" fetchpriority="high" />
    <div style="position:absolute; inset:0; background:rgba(12,10,8,0.68); backdrop-filter:blur(4px); -webkit-backdrop-filter:blur(4px); z-index:1;"></div>
    
    <div style="position:relative; z-index:2; width:min(1240px, 100% - 2 * var(--gutter)); margin-inline:auto; text-align:center;">
      <span class="wf-eyebrow wf-reveal-child" style="letter-spacing:0.18em; font-weight:600; color:var(--accent-gold); font-size:0.82rem;">RAWALPINDI &amp; ISLAMABAD WALL COVERINGS</span>
      <h1 class="wf-reveal-child" style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(2.4rem, 2rem + 3vw, 4.2rem); color:var(--text-strong); margin:0.6rem 0 1.2rem; line-height:1.1;">
        LUXURY <em style="font-style:italic; color:var(--accent-gold); font-weight:400;">WALLPAPERS</em> IN PAKISTAN
      </h1>
      <p class="wf-reveal-child" style="color:var(--text-dim); font-weight:300; font-size:1.05rem; max-width:64ch; margin:0 auto 2.4rem; line-height:1.65;">
        Elevate your living room, bedroom, and executive office with Pakistan's largest collection of imported wallpapers, 3D photo murals, silk fabrics, non-woven, and heavy vinyl wall coverings. Complete 2026 price guide &amp; expert installation in Rawalpindi &amp; Islamabad.
      </p>

      <!-- Quick Action Badges -->
      <div style="display:flex; align-items:center; justify-content:center; gap:0.8rem; flex-wrap:wrap; margin-top:1.5rem;">
        <span style="padding:0.4rem 0.9rem; background:rgba(212,163,74,0.12); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-size:0.8rem; color:var(--accent-gold); font-weight:500;">✓ 500+ Designs</span>
        <span style="padding:0.4rem 0.9rem; background:rgba(212,163,74,0.12); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-size:0.8rem; color:var(--accent-gold); font-weight:500;">✓ 10+ Years Lifespan</span>
        <span style="padding:0.4rem 0.9rem; background:rgba(212,163,74,0.12); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-size:0.8rem; color:var(--accent-gold); font-weight:500;">✓ German Heavy Adhesive</span>
        <span style="padding:0.4rem 0.9rem; background:rgba(212,163,74,0.12); border:1px solid rgba(212,163,74,0.3); border-radius:20px; font-size:0.8rem; color:var(--accent-gold); font-weight:500;">✓ Free Home Sample Consultation</span>
      </div>
    </div>
  </section>

  <!-- SEO CONTENT & FEATURES SECTION -->
  <section class="wf-reveal" style="padding-block:calc(var(--section-y) * 1.4); background:var(--bg);">
    <div style="width:min(1100px, 100% - 2 * var(--gutter)); margin-inline:auto;">
      
      <!-- Section Title -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin-bottom:2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">INTERIOR ELEGANCE</span>
        <h2 style="font-family:var(--font-display); font-weight:500; text-transform:uppercase; font-size:clamp(1.8rem, 1.5rem + 1vw, 2.4rem); color:var(--text-strong); margin:0;">
          Why Choose Wallpapers for Home &amp; Office Interior?
        </h2>
      </div>

      <p style="color:var(--text-dim); font-size:1.05rem; line-height:1.75; font-weight:300; margin-bottom:2.2rem;">
        Wallpapers offer unmatched aesthetic richness, texture, and durability compared to standard wall paint. Whether you are decorating a master bedroom in DHA Islamabad, a formal drawing room in Bahria Town, or an executive office fitout in Rawalpindi, premium wallpapers provide instant luxury with zero paint fumes and a lifespan exceeding 10 years.
      </p>

      <!-- Features Cards Grid -->
      <div class="wf-features-grid">
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🎨</span>
          <h4 class="wf-feature-h4">Rich Textures &amp; Relieves</h4>
          <p class="wf-feature-p">From 3D relief embossing to silk sheen and velvet flocking—textures that cannot be replicated with paint.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🛡️</span>
          <h4 class="wf-feature-h4">10+ Years Durability</h4>
          <p class="wf-feature-p">Washable vinyl and tear-resistant non-woven substrates resist moisture, scuffs, and fading over a decade.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">⚡</span>
          <h4 class="wf-feature-h4">Zero Fumes &amp; Fast Setup</h4>
          <p class="wf-feature-p">Clean 1-day installation without chemical fumes, mess, or long drying times. Ready to use immediately.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🌡️</span>
          <h4 class="wf-feature-h4">Thermal &amp; Sound Insulation</h4>
          <p class="wf-feature-p">Textile and woven backing absorbs room echo while dampening wall temperature loss.</p>
        </div>
      </div>

      <!-- 14 SUBTYPES GRID SECTION -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin:3.5rem 0 1.2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">COMPLETE CATALOG</span>
        <h2 style="font-family:var(--font-display); font-weight:500; font-size:clamp(1.7rem, 1.4rem + 1vw, 2.2rem); color:var(--text-strong); margin:0; text-transform:uppercase;">
          Explore Our 14 Wallpaper Subcategories
        </h2>
      </div>

      <p style="color:var(--text-dim); font-size:1.02rem; line-height:1.7; margin-bottom:2rem;">
        Browse through our specialized wallpaper collections below. Click any category to view full specifications, design options, and gallery previews:
      </p>

      <div class="subtypes-showcase-grid">

        <!-- 1 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">01 • LUXURY FOIL</span>
            <h3 class="subtype-card-h3"><a href="premium-metallic.html">Premium Metallic Wallpapers</a></h3>
            <p class="subtype-card-p">Gold, silver, and champagne metallic foils that catch natural and artificial light to create luminous statement walls.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 4,500 – 12,000 / roll</span>
            <a href="premium-metallic.html" class="subtype-card-btn">View Metallic &#x2192;</a>
          </div>
        </div>

        <!-- 2 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">02 • BREATHABLE</span>
            <h3 class="subtype-card-h3"><a href="non-woven.html">Non-Woven Wallpapers</a></h3>
            <p class="subtype-card-p">Eco-friendly natural synthetic fibers. Tear-resistant, easy dry-stripping, ideal for bedrooms &amp; lounges.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 2,500 – 5,500 / roll</span>
            <a href="non-woven.html" class="subtype-card-btn">View Non-Woven &#x2192;</a>
          </div>
        </div>

        <!-- 3 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">03 • WASHABLE</span>
            <h3 class="subtype-card-h3"><a href="vinyl-paper.html">Heavy-Duty Vinyl Paper</a></h3>
            <p class="subtype-card-p">100% washable and stain-resistant wall coverings. Ideal for high-traffic corridors, dining rooms, and offices.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 1,800 – 3,800 / roll</span>
            <a href="vinyl-paper.html" class="subtype-card-btn">View Vinyl &#x2192;</a>
          </div>
        </div>

        <!-- 4 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">04 • ACOUSTIC LUXURY</span>
            <h3 class="subtype-card-h3"><a href="suede-paper.html">Suede &amp; Velvet Wallpapers</a></h3>
            <p class="subtype-card-p">Tactile velvet micro-fibers offering acoustic sound-dampening and cocoon-like cozy luxury in master bedrooms.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 4,500 – 9,500 / roll</span>
            <a href="suede-paper.html" class="subtype-card-btn">View Suede &#x2192;</a>
          </div>
        </div>

        <!-- 5 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">05 • SHIMMER FABRIC</span>
            <h3 class="subtype-card-h3"><a href="silk-texture.html">Silk Texture Wallpapers</a></h3>
            <p class="subtype-card-p">Shimmering woven silk look that brings timeless elegance and warmth to formal drawing rooms and foyers.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 3,500 – 7,500 / roll</span>
            <a href="silk-texture.html" class="subtype-card-btn">View Silk &#x2192;</a>
          </div>
        </div>

        <!-- 6 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">06 • HANDWOVEN ORGANIC</span>
            <h3 class="subtype-card-h3"><a href="grass-cloth-jute.html">Grasscloth &amp; Natural Jute</a></h3>
            <p class="subtype-card-p">Handwoven organic plant fibers delivering eco-chic texture and natural warmth to executive rooms &amp; studies.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 7,500 – 16,000 / roll</span>
            <a href="grass-cloth-jute.html" class="subtype-card-btn">View Grasscloth &#x2192;</a>
          </div>
        </div>

        <!-- 7 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">07 • CUSTOM SCALED</span>
            <h3 class="subtype-card-h3"><a href="customized-pictures.html">3D Customized Photo Murals</a></h3>
            <p class="subtype-card-p">High-definition 3D photo wall murals custom-scaled to your wall's precise height and width dimensions.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 120 – 250 / sq.ft</span>
            <a href="customized-pictures.html" class="subtype-card-btn">View 3D Murals &#x2192;</a>
          </div>
        </div>

        <!-- 8 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">08 • PANORAMIC ART</span>
            <h3 class="subtype-card-h3"><a href="wall-murals.html">Large Format Wall Murals</a></h3>
            <p class="subtype-card-p">Panoramic landscapes, architectural art, and abstract feature wall murals designed for modern living areas.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 150 – 300 / sq.ft</span>
            <a href="wall-murals.html" class="subtype-card-btn">View Murals &#x2192;</a>
          </div>
        </div>

        <!-- 9 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">09 • TEXTILE INSULATED</span>
            <h3 class="subtype-card-h3"><a href="fabric-wallpaper.html">Textile &amp; Fabric Wallpapers</a></h3>
            <p class="subtype-card-p">Genuine woven fabric wall coverings providing thermal insulation and acoustic softness for luxury suites.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 5,000 – 12,000 / roll</span>
            <a href="fabric-wallpaper.html" class="subtype-card-btn">View Fabric &#x2192;</a>
          </div>
        </div>

        <!-- 10 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">10 • NON-TOXIC</span>
            <h3 class="subtype-card-h3"><a href="kids-wallpapers.html">Kids &amp; Nursery Wallpapers</a></h3>
            <p class="subtype-card-p">Playful, non-toxic, antibacterial designs for children's bedrooms, nurseries, and play areas.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 2,200 – 4,800 / roll</span>
            <a href="kids-wallpapers.html" class="subtype-card-btn">View Kids &#x2192;</a>
          </div>
        </div>

        <!-- 11 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">11 • BOTANICAL</span>
            <h3 class="subtype-card-h3"><a href="floral-wallpapers.html">Floral &amp; Botanical Wallpapers</a></h3>
            <p class="subtype-card-p">Classic English cottage floral patterns to bold tropical palm leaves that bring refreshing nature indoors.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 2,500 – 6,500 / roll</span>
            <a href="floral-wallpapers.html" class="subtype-card-btn">View Floral &#x2192;</a>
          </div>
        </div>

        <!-- 12 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">12 • ART DECO</span>
            <h3 class="subtype-card-h3"><a href="geometric-wallpapers.html">Geometric &amp; 3D Patterns</a></h3>
            <p class="subtype-card-p">Art-deco gold lines, Scandinavian minimal shapes, and 3D optical illusion patterns for modern interiors.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 2,800 – 6,000 / roll</span>
            <a href="geometric-wallpapers.html" class="subtype-card-btn">View Geometric &#x2192;</a>
          </div>
        </div>

        <!-- 13 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">13 • RUSTIC LOFT</span>
            <h3 class="subtype-card-h3"><a href="brick-stone-look.html">Brick &amp; Stone Look</a></h3>
            <p class="subtype-card-p">Textured exposed red brick, rustic slate stone, and marble sheet wallpaper for industrial loft styling.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 1,800 – 4,200 / roll</span>
            <a href="brick-stone-look.html" class="subtype-card-btn">View Brick &amp; Stone &#x2192;</a>
          </div>
        </div>

        <!-- 14 -->
        <div class="subtype-card">
          <div>
            <span class="subtype-num-badge">14 • COMMERCIAL GRADE</span>
            <h3 class="subtype-card-h3"><a href="office-wallpapers.html">Commercial &amp; Office Wallpapers</a></h3>
            <p class="subtype-card-p">Heavy commercial-grade, fire-rated, stain-resistant wallpapers for corporate offices, shops, and reception desks.</p>
          </div>
          <div class="subtype-card-footer">
            <span class="subtype-price-badge">PKR 2,000 – 5,000 / roll</span>
            <a href="office-wallpapers.html" class="subtype-card-btn">View Office &#x2192;</a>
          </div>
        </div>

      </div>

      <!-- TECHNICAL SPECIFICATIONS & COST GUIDE TABLE -->
      <div style="border-left:3px solid var(--accent-gold); padding-left:1.2rem; margin:3rem 0 1.2rem;">
        <span style="font-family:var(--font-serif); font-size:0.75rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--accent-gold); display:block; margin-bottom:0.3rem;">2026 PRICE &amp; SPECS</span>
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.5rem; color:var(--text-strong); margin:0; text-transform:uppercase;">
          Wallpaper Material Specs &amp; 2026 Price Guide (PKR)
        </h3>
      </div>

      <div style="overflow-x:auto; margin-bottom:2.8rem; background:rgba(22,19,16,0.6); border:1px solid rgba(212,163,74,0.2); border-radius:10px; padding:0.5rem;">
        <table style="width:100%; border-collapse:collapse; font-size:0.95rem;">
          <thead>
            <tr style="border-bottom:2px solid var(--accent-gold); background:rgba(212,163,74,0.12);">
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:left; font-weight:600;">Wallpaper Material</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:left; font-weight:600;">Price per Roll (PKR)</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:left; font-weight:600;">Usable Area</th>
              <th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:left; font-weight:600;">Durability</th>
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Heavy-Duty Vinyl</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 1,800 – 3,800</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">10+ Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Non-Woven Breathable</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 2,500 – 5,500</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">8–12 Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Silk Texture &amp; Fabric</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 3,500 – 7,500</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">8–10 Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Suede &amp; Velvet Flock</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 4,500 – 9,500</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">7–10 Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Premium Metallic Foil</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 4,500 – 12,000</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">10+ Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">Grasscloth &amp; Jute</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 7,500 – 16,000</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">~50 sq.ft (53cm x 10m)</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">8–10 Years</td>
            </tr>
            <tr style="border-bottom:1px solid rgba(212,163,74,0.12);">
              <td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">3D Custom Photo Murals</td>
              <td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">PKR 120 – 250 / sq.ft</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">Custom Sized Wall</td>
              <td style="padding:0.8rem 1rem; color:var(--text-dim);">10+ Years</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Ideal Applications -->
      <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:2.5rem 0 1rem;">
        Ideal Applications Across Your Home &amp; Office
      </h3>
      <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(260px, 1fr)); gap:0.7rem; margin-bottom:2.8rem;">
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Living Room &amp; TV Accent Walls</span></div>
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Master Bedroom Feature Walls</span></div>
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Formal Drawing Rooms &amp; Dining</span></div>
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Children's Nursery &amp; Playrooms</span></div>
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Executive Offices &amp; Boardrooms</span></div>
        <div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;"><span style="color:var(--accent-gold); font-size:0.9rem;">✓</span><span style="color:var(--text-dim); font-size:0.92rem;">Hotels, Cafes &amp; Retail Fitouts</span></div>
      </div>

      <!-- Installation Process -->
      <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:2.5rem 0 1rem;">
        Professional Installation Workflow
      </h3>
      <ol style="margin-bottom:2.8rem; padding-left:1.4rem;">
        <li style="margin-bottom:1rem; color:var(--text-dim); line-height:1.65;"><strong style="color:var(--text-strong); font-weight:500;">Wall Inspection &amp; Anti-Seepage Prep</strong> — We test wall plaster condition and apply anti-fungal primer for damp resistance.</li>
        <li style="margin-bottom:1rem; color:var(--text-dim); line-height:1.65;"><strong style="color:var(--text-strong); font-weight:500;">Surface Leveling &amp; Sanding</strong> — Putty coating and fine sanding guarantee a perfectly flat foundation.</li>
        <li style="margin-bottom:1rem; color:var(--text-dim); line-height:1.65;"><strong style="color:var(--text-strong); font-weight:500;">German Heavy Adhesive Coating</strong> — Non-staining anti-bacterial adhesive applied uniformly.</li>
        <li style="margin-bottom:1rem; color:var(--text-dim); line-height:1.65;"><strong style="color:var(--text-strong); font-weight:500;">Precision Laser Alignment</strong> — Seams are matched seamlessly with zero visible joints.</li>
      </ol>

      <!-- FAQ Accordion -->
      <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3rem 0 1.2rem;">
        Frequently Asked Questions
      </h3>
      <details style="margin-bottom:0.8rem; border:1px solid rgba(212,163,74,0.18); border-radius:8px; overflow:hidden; background:rgba(212,163,74,0.03);">
        <summary style="padding:1rem 1.2rem; cursor:pointer; font-weight:500; color:var(--text-strong); font-size:0.95rem; list-style:none; display:flex; align-items:center; justify-content:space-between;">Where is your wallpaper showroom located in Rawalpindi &amp; Islamabad?<span style="color:var(--accent-gold); font-size:1.2rem;">+</span></summary>
        <div style="padding:0.8rem 1.2rem 1rem; color:var(--text-dim); font-size:0.92rem; line-height:1.65; border-top:1px solid rgba(212,163,74,0.12);">Our main showroom is at Shop # 1, Ashraf Plaza, Opposite Meezan Bank, Adyala Road, Rawalpindi. We also bring physical sample catalogs directly to your home in Islamabad &amp; Rawalpindi for free consultation!</div>
      </details>
      <details style="margin-bottom:0.8rem; border:1px solid rgba(212,163,74,0.18); border-radius:8px; overflow:hidden; background:rgba(212,163,74,0.03);">
        <summary style="padding:1rem 1.2rem; cursor:pointer; font-weight:500; color:var(--text-strong); font-size:0.95rem; list-style:none; display:flex; align-items:center; justify-content:space-between;">How long does wallpaper installation take?<span style="color:var(--accent-gold); font-size:1.2rem;">+</span></summary>
        <div style="padding:0.8rem 1.2rem 1rem; color:var(--text-dim); font-size:0.92rem; line-height:1.65; border-top:1px solid rgba(212,163,74,0.12);">A single standard room (200 to 250 sq.ft) takes approximately 4 to 6 hours for complete surface prep, hanging, seam trimming, and clean-up.</div>
      </details>
      <details style="margin-bottom:0.8rem; border:1px solid rgba(212,163,74,0.18); border-radius:8px; overflow:hidden; background:rgba(212,163,74,0.03);">
        <summary style="padding:1rem 1.2rem; cursor:pointer; font-weight:500; color:var(--text-strong); font-size:0.95rem; list-style:none; display:flex; align-items:center; justify-content:space-between;">Can wallpaper withstand monsoon humidity in Islamabad?<span style="color:var(--accent-gold); font-size:1.2rem;">+</span></summary>
        <div style="padding:0.8rem 1.2rem 1rem; color:var(--text-dim); font-size:0.92rem; line-height:1.65; border-top:1px solid rgba(212,163,74,0.12);">Yes! When applied over anti-fungal primed walls with heavy vinyl or breathable non-woven backings, wallpapers resist humidity without peeling or fading.</div>
      </details>

      <!-- IMAGE GALLERY -->
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1.5rem; margin-top:3.5rem; margin-bottom:4rem;">
        <img decoding="async" loading="lazy" src="assets/wallpaper_showcase.webp" alt="Luxury Textured Wallpapers" style="width:100%; height:220px; object-fit:cover; border-radius:var(--radius-md); box-shadow:0 8px 24px rgba(0,0,0,0.3);" width="1024" height="1024" />
        <img decoding="async" loading="lazy" src="assets/wallpaper_showcase_2.webp" alt="Floral & Geometric Patterns" style="width:100%; height:220px; object-fit:cover; border-radius:var(--radius-md); box-shadow:0 8px 24px rgba(0,0,0,0.3);" width="1024" height="1024" />
        <img decoding="async" loading="lazy" src="assets/wallpaper_blog.webp" alt="Customized Mural Wallpapers" style="width:100%; height:220px; object-fit:cover; border-radius:var(--radius-md); box-shadow:0 8px 24px rgba(0,0,0,0.3);" width="1024" height="1024" />
      </div>

      <!-- RELATED BLOG ARTICLES -->
      <div class="subcat-related-blogs">
          <div class="subcat-blogs-header">
              <span class="subcat-blogs-eyebrow">Design Inspiration &amp; Tips</span>
              <h2 class="subcat-blogs-title">Related Wallpapers Guides</h2>
          </div>
          <div class="subcat-blogs-grid">
              
            <a href="blog-floral-office-geometric.html" class="subcat-blog-card">
                <div class="subcat-blog-img-box">
                    <img decoding="async" loading="lazy" src="assets/cat_wallpapers.webp" alt="Floral, Office, and Geometric Wallpapers" class="subcat-blog-img" width="1024" height="1024">
                </div>
                <div class="subcat-blog-content">
                    <span class="subcat-blog-cat">Wallpapers Guide</span>
                    <h3 class="subcat-blog-card-h3"><span>Floral, Office, and Geometric Wallpapers</span></h3>
                    <p class="subcat-blog-desc">Find the perfect balance of aesthetic patterns, workspace wallpaper, and geometric motifs.</p>
                </div>
            </a>
            
            <a href="blog-kids-suede-vinyl.html" class="subcat-blog-card">
                <div class="subcat-blog-img-box">
                    <img decoding="async" loading="lazy" src="assets/wallpaper_blog.webp" alt="Kids Wallpapers, Suede Paper, and Vinyl" class="subcat-blog-img" width="1024" height="1024">
                </div>
                <div class="subcat-blog-content">
                    <span class="subcat-blog-cat">Wallpapers Guide</span>
                    <h3 class="subcat-blog-card-h3"><span>Kids Wallpapers, Suede Paper, and Vinyl</span></h3>
                    <p class="subcat-blog-desc">Explore playful nursery wallpapers, soft tactile suede finishes, and heavy-duty vinyl papers.</p>
                </div>
            </a>
            
            <a href="blog-brick-silk-customized.html" class="subcat-blog-card">
                <div class="subcat-blog-img-box">
                    <img decoding="async" loading="lazy" src="assets/wallpaper_showcase.webp" alt="Brick & Stone Look, Silk Texture, and Murals" class="subcat-blog-img" width="1024" height="1024">
                </div>
                <div class="subcat-blog-content">
                    <span class="subcat-blog-cat">Wallpapers Guide</span>
                    <h3 class="subcat-blog-card-h3"><span>Brick &amp; Stone Look, Silk Texture, and Custom Murals</span></h3>
                    <p class="subcat-blog-desc">Elevate your walls with textured silk fabrics, 3D stone looks, and custom photo wall murals.</p>
                </div>
            </a>
            
          </div>
      </div>

      <!-- CTA BOX -->
      <div style="text-align:center; padding:clamp(1.5rem, 4vw, 2.8rem); background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.2); border-radius:var(--radius-lg); overflow:hidden; position:relative; box-sizing:border-box; margin-top:3.5rem;">
        <h3 style="font-family:var(--font-display); font-weight:500; font-size:1.65rem; color:var(--text-strong); margin:0 0 0.8rem;">Ready to Transform Your Walls?</h3>
        <p style="max-width:60ch; margin:0 auto 1.8rem; color:var(--text-dim); line-height:1.65;">Contact our interior design team today for a free home sample consultation in Rawalpindi &amp; Islamabad.</p>
        <a href="https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20want%20to%20view%20wallpaper%20samples." target="_blank" rel="noopener" class="wf-btn wf-btn--primary" style="padding:0.9rem 1.8rem; font-size:1rem; display:inline-flex;">Get a Free Quote on WhatsApp</a>
      </div>

    </div>
  </section>

''' + tail_scripts

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(html_code)

print("Rebuilt wallpapers.html content with ultra-premium styling!")
