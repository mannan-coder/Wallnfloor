import os
import re

# Base template builder for blog posts
def get_base_head(title, meta_desc, keywords, canonical):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script src="./support.js"></script>
<link rel="icon" type="image/png" href="assets/mark-dark.png">
<link rel="shortcut icon" href="favicon.ico">
<title>{title}</title>
<meta name="description" content="{meta_desc}">
<meta name="keywords" content="{keywords}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="author" content="Wall & Floor Home Interior">
<meta name="theme-color" content="#100D0B">

<style>
html {{ scroll-behavior: smooth; }}

.blog-post-wrapper {{
    padding-top: 130px;
    padding-bottom: 5rem;
    background: var(--bg);
}}

.blog-post-container {{
    max-width: 780px;
    margin: 0 auto;
    padding: 0 1.5rem;
    box-sizing: border-box;
    width: 100%;
}}

.blog-header {{
    text-align: center;
    margin-bottom: 2.2rem;
    width: 100%;
}}

.blog-title {{
    font-family: var(--font-display);
    font-size: clamp(1.8rem, 4vw, 2.8rem);
    color: #ffffff;
    line-height: 1.25;
    margin-bottom: 1rem;
}}

.blog-intro-text {{
    font-size: 1.05rem;
    color: rgba(255, 255, 255, 0.8);
    line-height: 1.6;
    width: 100%;
    margin: 0 auto;
}}

.blog-main-img-box {{
    width: 100%;
    border-radius: 12px;
    overflow: hidden;
    margin-bottom: 2.5rem;
    border: 1px solid rgba(212, 163, 74, 0.25);
    box-shadow: 0 12px 32px rgba(0,0,0,0.5);
    box-sizing: border-box;
}}
.blog-main-img {{
    width: 100%;
    max-height: 420px;
    object-fit: cover;
    display: block;
}}

.blog-toc-box {{
    background: rgba(20, 17, 15, 0.9);
    border: 1px solid rgba(212, 163, 74, 0.3);
    border-radius: 10px;
    padding: 1.5rem;
    margin-bottom: 2.5rem;
}}
.blog-toc-title {{
    font-family: var(--font-display);
    font-size: 1.1rem;
    color: var(--accent-gold);
    margin-bottom: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}
.blog-toc-list {{
    list-style: none;
    padding: 0;
    margin: 0;
}}
.blog-toc-list li {{
    margin-bottom: 0.5rem;
}}
.blog-toc-list a {{
    color: #ffffff;
    text-decoration: none;
    font-size: 0.92rem;
    transition: color 0.2s;
}}
.blog-toc-list a:hover {{
    color: var(--accent-gold);
    text-decoration: underline;
}}

.blog-highlight-box {{
    background: rgba(196, 20, 27, 0.08);
    border-left: 4px solid #C4141B;
    border-radius: 0 8px 8px 0;
    padding: 1.5rem;
    margin: 2rem 0;
}}
.blog-highlight-box h4 {{
    font-family: var(--font-display);
    color: #ffffff;
    font-size: 1.15rem;
    margin-bottom: 0.8rem;
}}

.blog-body {{
    color: rgba(255, 255, 255, 0.88);
    font-size: 1.05rem;
    line-height: 1.85;
}}
.blog-body h2, .blog-body h3 {{
    font-family: var(--font-display);
    color: #ffffff;
    margin: 2.2rem 0 1rem;
    scroll-margin-top: 100px;
}}
.blog-body h2 {{
    font-size: 1.75rem;
    border-bottom: 1px solid rgba(212, 163, 74, 0.2);
    padding-bottom: 0.4rem;
}}
.blog-body h3 {{
    font-size: 1.35rem;
    color: var(--accent-gold);
}}
.blog-body p {{
    margin-bottom: 1.4rem;
}}
.blog-body ul, .blog-body ol {{
    margin-bottom: 1.5rem;
    padding-left: 1.4rem;
}}
.blog-body li {{
    margin-bottom: 0.5rem;
}}
.blog-body a {{
    color: var(--accent-gold);
    text-decoration: underline;
    font-weight: 600;
    transition: color 0.2s;
}}
.blog-body a:hover {{
    color: #ffffff;
}}

.blog-key-bullets {{
    list-style: none;
    padding: 0;
    margin: 0;
}}
.blog-key-bullets li {{
    position: relative;
    padding-left: 1.5rem;
    margin-bottom: 0.6rem;
    font-size: 0.95rem;
    color: rgba(255,255,255,0.9);
}}
.blog-key-bullets li .red-dash {{
    position: absolute;
    left: 0;
    color: #C4141B;
    font-weight: bold;
}}

.related-blogs-section {{
    margin-top: 4rem;
    padding-top: 2rem;
    border-top: 1px solid rgba(212, 163, 74, 0.2);
}}
.related-blogs-title {{
    font-family: var(--font-display);
    font-size: 1.5rem;
    color: #ffffff;
    margin-bottom: 1.5rem;
    text-align: center;
}}
.related-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1.4rem;
}}

.blog-cta-box {{
    background: linear-gradient(135deg, rgba(20, 17, 15, 0.95) 0%, rgba(35, 25, 20, 0.95) 100%);
    border: 1px solid var(--accent-gold);
    border-radius: 12px;
    padding: 2rem;
    text-align: center;
    margin-top: 3.5rem;
}}
.blog-cta-box h3 {{
    font-family: var(--font-display);
    font-size: 1.6rem;
    color: #ffffff;
    margin-bottom: 0.6rem;
}}
.blog-cta-box p {{
    font-size: 0.95rem;
    color: rgba(255, 255, 255, 0.8);
    margin-bottom: 1.5rem;
}}

.faq-item {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(212, 163, 74, 0.2);
    border-radius: 8px;
    margin-bottom: 1rem;
    overflow: hidden;
}}
.faq-question {{
    width: 100%;
    text-align: left;
    padding: 1.1rem 1.4rem;
    background: transparent;
    border: none;
    color: #ffffff;
    font-family: var(--font-display);
    font-size: 1.05rem;
    font-weight: 600;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
}}
.faq-answer {{
    padding: 0 1.4rem 1.2rem;
    color: rgba(255, 255, 255, 0.8);
    font-size: 0.95rem;
    line-height: 1.6;
}}

/* Universal Mobile Touch Animation System */
.blog-post-card:hover .blog-card-content h2 span,
.blog-post-card:active .blog-card-content h2 span,
.blog-post-card.touch-active .blog-card-content h2 span {{
    background-size: 100% 2px !important;
}}
.blog-post-card:hover .blog-card-img-wrapper img,
.blog-post-card:active .blog-card-img-wrapper img,
.blog-post-card.touch-active .blog-card-img-wrapper img {{
    transform: scale(1.08) !important;
}}
.blog-post-card:hover,
.blog-post-card:active,
.blog-post-card.touch-active {{
    transform: translateY(-6px) !important;
    box-shadow: 0 16px 32px rgba(0,0,0,0.4) !important;
    border-color: rgba(212, 163, 74, 0.4) !important;
}}

/* Native Mobile Tap Highlight */
.blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn {{
    -webkit-tap-highlight-color: rgba(212, 163, 74, 0.4) !important;
}}
</style>
</head>
<body>
<x-dc>
<div style="background:var(--bg); color:var(--text); font-family:var(--font-body); position:relative;">
  <div class="wf-page-loader" id="pageLoader"><img decoding="async" loading="lazy" alt="Wall & Floor" src="assets/mark-dark.png" style="width: 48px; opacity: 0.5; animation: wfPulse 2s infinite;" /></div>

  <header style="{{{{ headerStyle }}}}">
    <div style="width:min(1320px, 100% - 2 * var(--gutter)); margin-inline:auto; display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:1.2rem; padding-block:1rem;">
      <a href="index.html" class="wf-logo" aria-label="Wall & Floor home" style="display:flex; align-items:center; gap:0.7rem; flex:none; justify-self:start; text-decoration:none;">
        <img decoding="async" loading="lazy" src="assets/mark-dark.png" alt="Wall & Floor Logo" style="width:34px; height:34px; object-fit:contain;" />
        <span style="display:flex; flex-direction:column; line-height:1.1;">
          <span style="font-family:var(--font-display); font-weight:700; letter-spacing:0.04em; font-size:1.05rem; color:var(--text-strong);">WALL &amp; FLOOR</span>
          <span style="font-family:var(--font-serif); font-size:0.62rem; letter-spacing:0.22em; text-transform:uppercase; color:var(--accent-gold);">Home Interior</span>
        </span>
      </a>
      <nav style="display:flex; align-items:center; gap:1.6rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html">Home</a>
        <a href="about-us.html">About</a>
        <a href="contact-us.html">Contact Us</a>
        <a href="blog.html" style="color:var(--accent-gold) !important;">Blog</a>
      </nav>
      <div style="display:flex; align-items:center; gap:1rem; flex:none; justify-self:end;">
        <a href="{{{{ waLinkGeneral }}}}" target="_blank" rel="noopener" class="wf-btn wf-btn--primary wf-get-quote-btn" style="white-space:nowrap; padding:0.5rem 0.9rem; font-size:0.68rem;">Get Quote</a>
        <button onClick="{{{{ toggleMenu }}}}" aria-label="Open menu" style="display:inline-flex; align-items:center; justify-content:center; width:2.4rem; height:2.4rem; border-radius:var(--radius-xs); border:1px solid var(--border-strong); background:rgba(255,255,255,0.04); color:var(--text-strong); cursor:pointer;" class="header-menu-btn">
          <svg viewBox="0 0 24 24" width="18" fill="none" stroke="currentColor" stroke-width="1.6"><line x1="3" y1="7" x2="21" y2="7"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="17" x2="21" y2="17"/></svg>
        </button>
      </div>
    </div>
  </header>

  <div style="{{{{ drawerStyle }}}}">
    <div style="display:flex; align-items:center; justify-content:space-between; padding:1.2rem 1.4rem; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0;">
      <span style="font-family:var(--font-display); font-size:0.9rem; font-weight:700; letter-spacing:0.18em; text-transform:uppercase; color:var(--accent-gold);">WALL &amp; FLOOR</span>
      <button onClick="{{{{ closeMenu }}}}" aria-label="Close menu" style="width:2.4rem; height:2.4rem; display:inline-flex; align-items:center; justify-content:center; border:1px solid rgba(212,163,74,0.4); background:rgba(255,255,255,0.06); color:#FFFFFF; cursor:pointer; border-radius:4px;">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>
    <div style="display:flex; align-items:stretch; border-bottom:1px solid rgba(212,163,74,0.25); flex-shrink:0; background:rgba(255,255,255,0.02);">
      <a href="index.html" onClick="{{{{ closeMenu }}}}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">Home</a>
      <a href="about-us.html" onClick="{{{{ closeMenu }}}}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">About</a>
      <a href="contact-us.html" onClick="{{{{ closeMenu }}}}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:#FFFFFF; border-right:1px solid rgba(212,163,74,0.2); text-align:center; text-decoration:none;">Contact</a>
      <a href="blog.html" onClick="{{{{ closeMenu }}}}" style="flex:1; display:flex; align-items:center; justify-content:center; padding:1.1rem 0.5rem; font-family:var(--font-display); font-size:0.85rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; color:var(--accent-gold); text-align:center; text-decoration:none;">Blog</a>
    </div>
    <div style="padding:1.4rem; flex-shrink:0;">
      <a href="{{{{ waLinkGeneral }}}}" target="_blank" rel="noopener" onClick="{{{{ closeMenu }}}}" class="wf-btn wf-btn--primary" style="width:100%; text-align:center; display:block; box-sizing:border-box; padding:0.9rem; font-size:0.85rem; font-weight:700;">Get Quote on WhatsApp</a>
    </div>
  </div>
'''

def get_base_foot():
    return '''
  <footer class="wf-footer" style="background:var(--bg-deep); border-top:1px solid var(--border); padding-block:1.2rem 1.2rem;">
    <div class="wf-footer-container">
      <div class="wf-footer-brand">
        <img decoding="async" loading="lazy" src="assets/mark-dark.png" alt="Wall & Floor Logo" style="width:22px; height:22px; object-fit:contain;" />
        <span style="font-family:var(--font-display); font-weight:700; letter-spacing:0.06em; color:var(--text-strong); font-size:0.88rem; text-transform:uppercase;">WALL &amp; FLOOR</span>
      </div>
      <div class="wf-footer-nav">
        <a href="index.html">Home</a> <span style="color:rgba(212,163,74,0.35);">•</span>
        <a href="about-us.html">About</a> <span style="color:rgba(212,163,74,0.35);">•</span>
        <a href="contact-us.html">Contact</a> <span style="color:rgba(212,163,74,0.35);">•</span>
        <a href="blog.html">Blog</a> <span style="color:rgba(212,163,74,0.35);">•</span>
        <a href="privacy-policy.html">Privacy Policy</a> <span style="color:rgba(212,163,74,0.35);">•</span>
        <a href="terms-conditions.html">Terms &amp; Conditions</a>
      </div>
      <div class="wf-footer-right">
        <div style="display:flex; align-items:center; gap:0.8rem;">
          <a href="https://www.facebook.com/wallnfloor16/" target="_blank" rel="noopener" aria-label="Facebook" style="color:var(--text-dim); text-decoration:none; font-size:0.8rem;">Facebook</a>
          <a href="https://www.instagram.com/wallnfloor_lnterior/" target="_blank" rel="noopener" aria-label="Instagram" style="color:var(--text-dim); text-decoration:none; font-size:0.8rem;">Instagram</a>
        </div>
        <small style="color:var(--text-muted); font-size:0.75rem;">© 2026 Wall &amp; Floor. All rights reserved.</small>
      </div>
    </div>
  </footer>

  <a href="blog.html" aria-label="Go Back to All Blogs" class="wf-global-back-btn" style="position:fixed; top:84px; left:74px; z-index:9998; display:flex; align-items:center; justify-content:center; width:36px; height:36px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 2px 8px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;" onmouseover="this.style.transform='scale(1.08)'; this.style.background='#fff';" onmouseout="this.style.transform='scale(1)'; this.style.background='var(--accent-gold)';">
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
      <line x1="19" y1="12" x2="5" y2="12"></line>
      <polyline points="12 19 5 12 12 5"></polyline>
    </svg>
  </a>

  <button id="bgMusicToggle" aria-label="Toggle Background Music" style="position:fixed; top:80px; left:20px; z-index:38; display:inline-flex; align-items:center; justify-content:center; width:44px; height:44px; border-radius:50%; border:1px solid rgba(212,163,74,0.5); background:rgba(16,13,11,0.6); color:var(--accent-gold); cursor:pointer; backdrop-filter:blur(8px);">
    <svg id="bgMusicIcon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>
    </svg>
  </button>
</div>
</x-dc>
<script>
  (function() {
    if ('ontouchstart' in window || navigator.maxTouchPoints > 0) {
      document.addEventListener('touchstart', function(e) {
        var card = e.target.closest('.blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn');
        if (card) { card.classList.add('touch-active'); }
      }, { passive: true });
      document.addEventListener('touchend', function(e) {
        var card = e.target.closest('.blog-post-card, .header-nav-desktop a, .wf-hero-chip, .wf-btn');
        if (card) { setTimeout(function() { card.classList.remove('touch-active'); }, 400); }
      }, { passive: true });
    }
  })();
</script>
</body>
</html>'''

print("Base builder template setup ready.")
