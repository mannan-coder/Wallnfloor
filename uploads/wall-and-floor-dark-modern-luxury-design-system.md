# Wall & Floor — Website Design System

## 1. Design Direction

**Brand:** Wall & Floor  
**Website Type:** Premium interior products and turnkey interior solutions website  
**Visual Style:** Dark modern luxury with warm gold accents

This design system is based on the website mockups and section images. The website should look premium, cinematic, modern, and elegant, but it should remain easy to use.

### Main Feeling

- Modern luxury
- Warm premium interior mood
- Dark elegant website UI
- Gold accents
- Cream/beige interiors
- Walnut wood tones
- Glass-style overlays
- Cinematic hero video
- Smooth scroll sections
- Clean category popups

### Important UX Rule

The website should not feel like a game.  
It should feel like a premium showroom where users can quickly browse categories and contact on WhatsApp.

---

## 2. Website Structure

```text
01. Header over video
02. Hero video section
03. Category icon strip
04. Wallpapers section
05. Wall Panels section
06. Wall Blinds section
07. Ceiling section
08. Moulding section
09. Flooring section
10. Motorized Curtains section
11. Turnkey Works section
12. Featured Projects
13. Why Choose Wall & Floor
14. Contact / Showroom / Map
15. Footer
```

---

## 3. Color System

### Core Colors

| Use | Color Name | Hex |
|---|---|---|
| Main dark background | Deep black-blue | `#070B12` |
| Secondary dark background | Luxury charcoal | `#0D1118` |
| Card / section panel | Soft dark panel | `#11161F` |
| Transparent overlay | Dark glass | `rgba(7, 11, 18, 0.72)` |
| Main gold accent | Premium gold | `#D4A34A` |
| Light gold | Soft gold | `#F0C36B` |
| Dark gold | Antique gold | `#A97826` |
| Main text | Warm white | `#F5F1E8` |
| Secondary text | Muted cream | `#CFC6B8` |
| Dim text | Soft gray cream | `#A9A29A` |
| Beige interior tone | Warm beige | `#DCCCB6` |
| Wood accent | Walnut brown | `#6B4B2A` |
| Gold border | Transparent gold | `rgba(212, 163, 74, 0.35)` |

### CSS Variables

```css
:root {
  --bg-main: #070B12;
  --bg-soft: #0D1118;
  --panel: #11161F;
  --panel-glass: rgba(7, 11, 18, 0.72);
  --panel-glass-strong: rgba(7, 11, 18, 0.88);

  --gold: #D4A34A;
  --gold-light: #F0C36B;
  --gold-dark: #A97826;

  --text-main: #F5F1E8;
  --text-soft: #CFC6B8;
  --text-dim: #A9A29A;

  --beige: #DCCCB6;
  --walnut: #6B4B2A;

  --border-gold: rgba(212, 163, 74, 0.35);
  --border-soft: rgba(255, 255, 255, 0.08);

  --shadow-soft: 0 20px 60px rgba(0, 0, 0, 0.35);
  --shadow-gold: 0 0 30px rgba(212, 163, 74, 0.18);
}
```

---

## 4. Typography System

### Heading Font

Use a luxury serif font:

```css
font-family: "Cormorant Garamond", "Playfair Display", Georgia, serif;
```

### Body Font

Use a clean modern sans-serif font:

```css
font-family: "Inter", "Manrope", "Segoe UI", Arial, sans-serif;
```

### Type Scale

```css
.hero-title {
  font-size: clamp(54px, 7vw, 110px);
  font-weight: 500;
  line-height: 0.95;
  letter-spacing: -0.03em;
}

.section-title {
  font-size: clamp(40px, 5vw, 72px);
  font-weight: 500;
  line-height: 1;
  letter-spacing: -0.02em;
}

.card-title {
  font-size: clamp(24px, 2.8vw, 36px);
  font-weight: 500;
}

.body-text {
  font-size: 18px;
  line-height: 1.7;
  color: var(--text-soft);
}

.nav-text {
  font-size: 16px;
  font-weight: 500;
}
```

### Text Tone

Use premium but simple wording.

Examples:

```text
Transform Your Walls & Floors
Premium Wallpapers, Wall Panels, Flooring, Blinds, Curtains & Complete Interior Solutions
Explore Collection
Real Spaces. Real Transformations.
Why Choose Wall & Floor?
Visit Our Showroom
```

Avoid very long text on homepage sections.

---

## 5. Layout System

### Container Widths

```css
.container {
  width: min(1280px, calc(100% - 80px));
  margin: 0 auto;
}

.container-wide {
  width: min(1440px, calc(100% - 48px));
  margin: 0 auto;
}
```

### Section Heights

| Section | Height |
|---|---|
| Hero | `100vh` |
| Category product sections | `88vh` to `100vh` |
| Category strip | `220px` to `280px` |
| Featured projects | auto |
| Contact | auto |

### Spacing Variables

```css
:root {
  --space-1: 8px;
  --space-2: 12px;
  --space-3: 16px;
  --space-4: 24px;
  --space-5: 32px;
  --space-6: 48px;
  --space-7: 72px;
  --space-8: 96px;
}
```

---

## 6. Border Radius

```css
:root {
  --radius-sm: 12px;
  --radius-md: 18px;
  --radius-lg: 24px;
  --radius-xl: 30px;
  --radius-pill: 999px;
}
```

Usage:

| Component | Radius |
|---|---|
| Buttons | `14px` or `--radius-pill` |
| Cards | `18px` |
| Modals | `24px` to `30px` |
| Image cards | `16px` to `20px` |
| Header button | `12px` |

---

## 7. Header Design

The header should sit **over the hero video**.

### Header Behavior

- Fixed on top
- Transparent glass effect
- Slight blur
- Gold hover state
- Active navigation underline
- On scroll, background becomes darker
- Mobile hamburger menu

### Header Layout

```text
Left: Wall & Floor logo
Center: Navigation links
Right: Get Quote on WhatsApp
```

### Navigation Links

```text
Home
Wallpapers
Wall Panels
Wall Blinds
Ceiling
Moulding
Flooring
Motorized Curtains
Turnkey Works
Contact
```

### Header CSS

```css
.site-header {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000;
  background: rgba(7, 11, 18, 0.55);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(212, 163, 74, 0.18);
  transition: background 0.3s ease, box-shadow 0.3s ease;
}

.site-header.scrolled {
  background: rgba(7, 11, 18, 0.88);
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.35);
}

.nav-link {
  color: var(--text-main);
  text-decoration: none;
  position: relative;
}

.nav-link:hover,
.nav-link.active {
  color: var(--gold-light);
}

.nav-link.active::after,
.nav-link:hover::after {
  content: "";
  position: absolute;
  left: 0;
  bottom: -8px;
  width: 100%;
  height: 2px;
  background: var(--gold);
}
```

---

## 8. Hero Video Section

### Purpose

The hero is the first premium impression.

### Background

Use a loop video of a modern luxury house.

**Video behavior:**

- Autoplay
- Muted
- Loop
- Plays inline
- Poster image fallback
- Static camera preferred
- Subtle environment motion
- Warm lights
- Glowing `WALL & FLOOR` name plate

### Hero Layout

Left aligned content over video:

```text
Transform Your
Walls & Floors

Premium Wallpapers, Wall Panels, Flooring, Blinds,
Curtains & Complete Interior Solutions

[Explore Collections] [Get Quote on WhatsApp]
```

### Hero Overlay

```css
.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      90deg,
      rgba(7, 11, 18, 0.82) 0%,
      rgba(7, 11, 18, 0.62) 35%,
      rgba(7, 11, 18, 0.22) 65%,
      rgba(7, 11, 18, 0.55) 100%
    );
}
```

### Hero Video HTML

```html
<section class="hero" id="home">
  <video class="hero-video" autoplay muted loop playsinline poster="assets/hero-poster.jpg">
    <source src="assets/hero-video.mp4" type="video/mp4" />
  </video>

  <div class="hero-overlay"></div>

  <div class="hero-content">
    <h1>Transform Your<br><span>Walls & Floors</span></h1>
    <p>Premium Wallpapers, Wall Panels, Flooring, Blinds, Curtains & Complete Interior Solutions</p>
    <div class="hero-actions">
      <a href="#categories" class="btn btn-primary">Explore Collections</a>
      <a href="https://wa.me/" class="btn btn-secondary">Get Quote on WhatsApp</a>
    </div>
  </div>
</section>
```

---

## 9. Button System

### Primary Button

Gold filled button.

```css
.btn-primary {
  background: linear-gradient(135deg, var(--gold), var(--gold-light));
  color: #111;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 14px;
  padding: 16px 28px;
  font-weight: 700;
  box-shadow: var(--shadow-gold);
}
```

### Secondary Button

Dark transparent button with gold border.

```css
.btn-secondary {
  background: rgba(0, 0, 0, 0.25);
  color: var(--text-main);
  border: 1px solid var(--border-gold);
  border-radius: 14px;
  padding: 16px 28px;
  backdrop-filter: blur(10px);
}
```

### Button Hover

```css
.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 50px rgba(212, 163, 74, 0.25);
}
```

---

## 10. Category Icon Strip

This appears below the hero section.

### Purpose

Give users quick access to all main categories.

### Categories

```text
Wallpapers
Wall Panels
Wall Blinds
Ceiling
Moulding
Flooring
Motorized Curtains
Turnkey Works
```

### Style

- Dark black/charcoal background
- Gold line icons
- Cream titles
- Muted gold subtitles
- Thin vertical separators
- Gold top/bottom border

### CSS

```css
.category-strip {
  background: linear-gradient(180deg, #080B10, #05070B);
  border-top: 1px solid var(--border-gold);
  border-bottom: 1px solid var(--border-gold);
  padding: 42px 0;
}

.category-strip-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
}

.category-strip-item {
  text-align: center;
  padding: 0 22px;
  border-right: 1px solid rgba(212, 163, 74, 0.22);
}

.category-strip-item:last-child {
  border-right: none;
}

.category-icon {
  color: var(--gold);
  font-size: 36px;
  margin-bottom: 12px;
}
```

---

## 11. Product Section Template

Each product section should use this pattern:

```text
Full-width background image/video
Dark gradient overlay from left
Left content block
Large heading
Short description
Explore Collection button
```

### Section CSS

```css
.product-section {
  min-height: 92vh;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  background-size: cover;
  background-position: center;
}

.product-section::before {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    rgba(7, 11, 18, 0.92) 0%,
    rgba(7, 11, 18, 0.78) 30%,
    rgba(7, 11, 18, 0.20) 70%
  );
}

.product-content {
  position: relative;
  z-index: 2;
  width: min(560px, 90%);
  margin-left: clamp(24px, 6vw, 110px);
}
```

---

## 12. Section-wise Visual Rules

### Wallpapers

**Visual:** Bright warm luxury living room with botanical wallpaper feature wall.

**Text:**
```text
Wallpapers
Premium textures & stunning designs for every space.
Explore Collection
```

**Subcategories:**
- Premium Metallic
- Non Woven
- Vinyl Paper
- Suede Paper
- Silk / Texture
- Grass Cloth / Jute
- Wall Murals
- Fabric Wallpaper
- Customized Pictures
- Kids Wallpapers
- Floral Wallpapers
- Geometric Wallpapers
- Brick / Stone Look Wallpapers
- Office Wallpapers

---

### Wall Panels

**Visual:** TV wall with fluted wood panels and marble feature panel.

**Text:**
```text
Wall Panels
Beautiful panels for TV walls, bedrooms & feature walls.
Explore Collection
```

**Subcategories:**
- PVC Panel
- WPC Panel
- PS Solid Panel
- 3D Wall Panel
- PU Panel
- Marble Sheet
- Bamboo Charcoal Sheets
- Composite Cladding Sheet
- Wall Panel Accessories
- Fluted Wall Panels
- Wooden Wall Panels
- Charcoal Panels
- TV Wall Panels
- Waterproof Wall Panels

---

### Wall Blinds

**Visual:** Living room / bedroom with large windows and blinds.

**Text:**
```text
Wall Blinds
Perfect blend of style, privacy & light control.
Explore Collection
```

**Subcategories:**
- Roller Blinds
- Zebra Blinds
- Wooden Blinds
- Vertical Blinds
- Roman Blinds
- Blackout Blinds
- Office Blinds
- Printed Blinds
- Motorized Blinds
- Outdoor Blinds

---

### Ceiling

**Visual:** Modern living room with false ceiling and warm cove lights.

**Text:**
```text
Ceiling
Elegant ceiling designs with modern lighting solutions.
Explore Collection
```

**Subcategories:**
- PVC Ceiling Panels
- False Ceiling
- Wooden Ceiling
- Gypsum Ceiling
- 3D Ceiling Designs
- LED Ceiling Designs
- Ceiling Borders
- Ceiling Panels
- Cove Lighting Designs
- Modern Ceiling Concepts

---

### Moulding

**Visual:** Cream wall with decorative moulding and gold/wood accents.

**Text:**
```text
Moulding
Decorative trims that add character & elegance.
Explore Collection
```

**Subcategories:**
- Wall Moulding
- Ceiling Moulding
- Decorative Trims
- Panel Moulding
- Classic Wall Frames
- Modern Wall Frames
- Corner Moulding
- Skirting
- Border Strips
- Gold Accent Trims

---

### Flooring

**Visual:** Open-plan interior with wide visible wooden flooring.

**Text:**
```text
Flooring
Premium flooring for a beautiful foundation. Durable, elegant, and crafted for every space.
Explore Collection
```

**Subcategories:**
- Wooden Flooring
- Vinyl Flooring
- SPC Flooring
- Laminate Flooring
- PVC Flooring
- Herringbone Flooring
- Carpet Flooring
- Artificial Grass Flooring
- Gym / Rubber Flooring
- Outdoor Flooring
- Waterproof Flooring
- Office Flooring

---

### Motorized Curtains

**Visual:** Room with large window, sheer curtains, side curtains, smart control mood.

**Text:**
```text
Motorized Curtains
Smart, quiet, & effortless curtain experience.
Explore Collection
```

**Subcategories:**
- Motorized Sheer Curtains
- Motorized Blackout Curtains
- Motorized Ripple Fold Curtains
- Motorized Pleated Curtains
- Smart Curtain Tracks
- Remote Control Curtains
- App Controlled Curtains
- Voice Controlled Curtains
- Hotel Curtains
- Bedroom Curtains
- Living Room Curtains

---

### Turnkey Works

**Visual:** Complete luxury open-plan interior.

**Text:**
```text
Turnkey Works
From concept to completion, we handle everything. One team, one vision, a seamless experience.
Explore Collection
```

**Subcategories:**
- Complete Home Interior
- Apartment Interior
- Villa Interior
- Office Interior
- Commercial Interior
- Bedroom Interior
- Living Room Interior
- TV Lounge Interior
- Kitchen Finishing
- Full Renovation
- Interior Consultation
- Installation Services

---

## 13. Popup / Modal Design System

### Purpose

Each category button opens a popup showing its subcategories.

### Popup Behavior

- Opens on `Explore Collection` click
- Closes on X
- Closes on outside click
- Closes on Escape key
- Mobile popup should become full-screen or near full-screen

### Popup Overlay CSS

```css
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 2000;
  background: rgba(0, 0, 0, 0.62);
  backdrop-filter: blur(5px);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.modal-overlay.active {
  display: flex;
}
```

### Popup Panel CSS

```css
.modal-panel {
  width: min(1040px, 100%);
  max-height: 86vh;
  overflow-y: auto;
  background: rgba(11, 15, 22, 0.92);
  border: 1px solid rgba(212, 163, 74, 0.28);
  border-radius: 28px;
  backdrop-filter: blur(18px);
  box-shadow: 0 20px 80px rgba(0, 0, 0, 0.45);
  padding: 34px;
  transform: scale(0.96);
  opacity: 0;
  transition: transform 0.35s ease, opacity 0.35s ease;
}

.modal-overlay.active .modal-panel {
  transform: scale(1);
  opacity: 1;
}
```

### Popup Header

```css
.modal-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 26px;
}

.modal-title {
  font-family: "Cormorant Garamond", Georgia, serif;
  font-size: clamp(34px, 4vw, 56px);
  color: var(--gold-light);
  margin: 0;
}

.modal-description {
  color: var(--text-soft);
  max-width: 620px;
}
```

### Close Button

```css
.modal-close {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid var(--border-gold);
  background: rgba(255, 255, 255, 0.04);
  color: var(--gold-light);
  cursor: pointer;
}

.modal-close:hover {
  background: rgba(212, 163, 74, 0.14);
  box-shadow: var(--shadow-gold);
}
```

### Subcategory Grid

```css
.subcategory-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
}

.subcategory-card {
  background: rgba(255, 255, 255, 0.055);
  border: 1px solid rgba(212, 163, 74, 0.20);
  border-radius: 18px;
  overflow: hidden;
  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

.subcategory-card:hover {
  transform: translateY(-4px);
  border-color: var(--gold);
  box-shadow: var(--shadow-gold);
}

.subcategory-thumb {
  height: 130px;
  background: linear-gradient(135deg, #2b2118, #7a5630);
  background-size: cover;
  background-position: center;
}

.subcategory-body {
  padding: 16px;
}

.subcategory-title {
  color: var(--text-main);
  font-weight: 600;
  margin-bottom: 10px;
}

.subcategory-link {
  color: var(--gold-light);
  font-size: 14px;
}
```

---

## 14. Featured Projects Section

### Style

- Dark background
- Project cards with warm images
- Gold labels
- Minimal text

### Cards

```text
Luxury Bedroom Wall Panel
Living Room Wallpaper
Modern Ceiling Design
Premium Flooring Project
Motorized Curtain Installations
Commercial Office Turnkey Project
```

### CSS

```css
.projects {
  background: var(--bg-main);
  padding: 80px 0;
  border-top: 1px solid rgba(212, 163, 74, 0.18);
}

.project-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 18px;
}

.project-card {
  background: #0E131B;
  border: 1px solid rgba(212, 163, 74, 0.14);
  border-radius: 18px;
  overflow: hidden;
}
```

---

## 15. Why Choose Us Section

### Benefits

```text
Premium Quality
Wide Range of Designs
Expert Installation
Custom Interior Solutions
Fast Delivery
WhatsApp Support
Turnkey Service
```

### Style

- Dark section
- Center heading
- Gold line icons
- Vertical separators

---

## 16. Contact / Showroom Section

### Layout

Two columns:

```text
Left:
Visit Our Showroom
Phone
WhatsApp
Address
Opening Hours
Buttons

Right:
Map card
```

### Buttons

```text
Get Quote on WhatsApp
View Location
```

### Style

- Dark background
- Gold icons
- White text
- Map in rounded rectangle
- Gold border buttons

---

## 17. Footer

### Columns

```text
Column 1:
Logo + brand text + social icons

Column 2:
Quick Links

Column 3:
Categories

Column 4:
Support
```

### Footer Style

```css
.footer {
  background: #05070B;
  border-top: 1px solid rgba(212, 163, 74, 0.18);
  padding: 70px 0 24px;
}
```

---

## 18. Image Style Rules

For all website visuals:

### Must Have

- Modern luxury
- Warm golden lights
- Cream/beige interiors
- Walnut wood
- Black/dark accents
- Clean composition
- Product clearly visible

### Avoid

- Too dark images
- Overly black overlays
- Random colors
- People
- Clutter
- Cartoon / fake CGI look
- Overloaded furniture
- Unreadable text on images

### Better Brightness Direction

The latest mockups became too dark. Use:

```text
Modern luxury bright-warm look, not dark moody. Keep the UI elegant with dark overlays only on text side, but keep product and room visuals clear, warm, and bright.
```

---

## 19. Video Style Rules

### Hero Video

- Looping background video
- Static camera or very subtle motion
- Glowing name plate
- Moving trees/plants
- Warm lights
- No harsh effects
- No zoom into door unless needed

### Category Videos

For each product section:

- Room mostly static
- Very subtle light movement
- Curtains/blinds can move slightly
- Ceiling lights can glow softly
- Flooring can have subtle reflection
- No furniture distortion
- No camera shake

---

## 20. Animation System

### Recommended Animations

```text
Hero text fade-in
Button fade-up
Category icons fade-up
Section reveal on scroll
Popup fade + scale
Card hover lift
Gold glow on buttons
Smooth scroll navigation
```

### CSS Animation Examples

```css
.reveal {
  opacity: 0;
  transform: translateY(28px);
  transition: opacity 0.8s ease, transform 0.8s ease;
}

.reveal.visible {
  opacity: 1;
  transform: translateY(0);
}

.gold-glow {
  animation: goldPulse 2.8s ease-in-out infinite;
}

@keyframes goldPulse {
  0%, 100% {
    box-shadow: 0 0 18px rgba(212, 163, 74, 0.18);
  }
  50% {
    box-shadow: 0 0 34px rgba(212, 163, 74, 0.35);
  }
}
```

---

## 21. Responsive Rules

### Desktop

- Full header nav visible
- Hero 100vh
- Category strip 8 columns
- Modal grid 4 columns
- Project cards 6 columns

### Tablet

- Header nav can reduce spacing
- Category strip 4 columns
- Modal grid 3 columns
- Project cards 3 columns

### Mobile

- Hamburger menu
- Hero text smaller
- Category strip 2 columns
- Product sections height auto
- Modal near full-screen
- Modal grid 1 column
- CTA buttons full width

### Mobile CSS

```css
@media (max-width: 768px) {
  .desktop-nav {
    display: none;
  }

  .mobile-menu-button {
    display: block;
  }

  .hero-content {
    width: calc(100% - 36px);
    margin: 0 18px;
  }

  .category-strip-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .subcategory-grid {
    grid-template-columns: 1fr;
  }

  .modal-panel {
    max-height: 92vh;
    padding: 24px;
    border-radius: 22px;
  }
}
```

---

## 22. Implementation Notes

### Recommended Stack

For a custom website:

```text
Next.js
React
Framer Motion
GSAP ScrollTrigger
Video backgrounds
CMS later if product catalog needed
```

For no-code/AI builder:

```text
Framer
Dora AI
Webflow
Spline for optional 3D scene
```

### Minimum Launch Version

```text
Header
Hero video
Category strip
8 category sections
Popups with subcategories
Projects
Contact
Footer
```

---

## 23. Full Developer Prompt

Use this prompt for Claude / Cursor / Lovable / Bolt:

```text
Create a responsive single-page website for “Wall & Floor” using this design system.

The website must have a fixed transparent glass header over a looping video hero section. The hero section should show a modern luxury house video with warm lighting and a glowing “WALL & FLOOR” name plate. Overlay the headline “Transform Your Walls & Floors”, subtitle, and two CTA buttons.

Below the hero, create a black/gold category icon strip with eight categories: Wallpapers, Wall Panels, Wall Blinds, Ceiling, Moulding, Flooring, Motorized Curtains, Turnkey Works.

Create a full visual section for each category. Each section should use a large background image/video, a dark gradient overlay only on the text side, a luxury serif heading, short description, and an Explore Collection button.

When the Explore Collection button is clicked, open a glassmorphism popup modal with subcategory cards for that category. The popup must have dark transparent background, gold border, rounded corners, close button, card grid, and smooth fade/scale animation. It should close on X, outside click, and Escape.

Add Featured Projects, Why Choose Wall & Floor, Contact/Showroom with map, and Footer.

Use this visual theme:
Deep black-blue background, premium gold accents, warm cream text, walnut wood tones, modern luxury interiors, cinematic warm lighting. Do not make the website too dark; keep the product images bright and clear while using dark overlays only for readability.

Make it responsive for desktop, tablet, and mobile. Use semantic HTML, CSS variables, vanilla JavaScript or React components depending on the environment.
```

---

## 24. Final Visual Balance

Use this balance:

```text
50% bright modern luxury interiors
30% dark elegant UI panels
20% gold premium accents
```

Do not make every section too dark.  
The header, category strip, popup, and footer can be dark.  
The product images should stay bright, warm, and clear.
