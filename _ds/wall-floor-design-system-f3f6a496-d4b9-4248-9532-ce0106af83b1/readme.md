# Wall & Floor — Design System

Wall & Floor Home Interior is an interior design and home-improvement
company providing both interior finishing **products** (wallpaper, flooring,
wall panels, false ceilings, PU moulding, curtains & blinds) and **turnkey
execution** (renovation, carpentry, BOQ-based project delivery) for
residential and commercial spaces.

**Source material:** `uploads/WallnFloor.pdf` — an 11-page brand brochure
(cover, product-range spreads, interior photography). This is the only
brand asset supplied; no Figma file, codebase, or additional style guide
was attached. All colors, type cues, the logo, and interior photography in
this system were sampled/extracted directly from that PDF.

Reference the user also gave for the marketing site's visual direction:
`https://ultimatewebsolutions.net/mireya/dark/index.html` (a dark,
editorial interior-design template) — used as a structural/tonal
reference for `ui_kits/website/index.html`, not copied verbatim.

---

## Font substitutions ⚠️

The brochure's actual typefaces were not supplied as files (only rendered
in a PDF). The nearest Google Fonts matches are loaded instead:

| Role | Substitute | Stands in for |
|---|---|---|
| Engraved caps / eyebrow / wordmark | **Cinzel** | Trajan-style engraved lettering in the logo |
| Display headlines | **Oswald** | Heavy condensed sans in section headers |
| Body copy & UI | **Barlow** | Thin humanist grotesque body text |

**Please share the real font files** (or their names) if you have them —
I'll swap these out for an exact match.

---

## Content fundamentals

- **Voice:** confident, warm, service-oriented. Short declarative sentences;
  headlines are 2–4 words, uppercase, condensed.
- **Framing:** "we" as the company, "you"/"your space" for the customer —
  never "I". e.g. *"Let's Design Your Space"*, *"Share a few details about
  your space and our design team will be in touch."*
- **Casing:** headlines and nav labels are UPPERCASE with wide tracking;
  body copy is sentence case.
- **Structure:** benefit-led headline → one-sentence value prop → 3–4
  concrete capability bullets (Premium Quality, Stylish Designs, Complete
  Solutions, Trusted Service) → a single clear CTA ("Request a
  Consultation" / "Book a Consultation").
- **No emoji.** No exclamation-heavy copy. No slang.
- **Numbers used sparingly** and only as real credibility markers (years in
  business, projects delivered) — not decorative stats.

---

## Visual foundations

- **Palette:** warm ink-black background (`--wf-ink-900`) as the primary
  surface; **brand red** (`--wf-red` `#C4141B`) for CTAs/accents; **copper /
  gold** hairline metallics (`--wf-copper`, `--wf-gold`) for eyebrow labels,
  dividers, and hover accents. A cream "paper" light theme (`.theme-light`)
  exists for print-style sections. See the **Colors** cards.
- **Type:** condensed uppercase display (Oswald) for headlines; engraved
  wide-tracking serif caps (Cinzel) for eyebrows/wordmark; light-weight
  humanist body (Barlow) at 300 weight for paragraphs. See **Type** cards.
- **Imagery:** full-bleed, warm, naturally-lit interior photography (living
  rooms, bedrooms, lounges) — never illustration or 3D render. Darkened
  with a warm scrim gradient behind text, plus a very light grain overlay
  on the hero. Six real photos extracted from the brochure live in
  `assets/room-*.jpg`.
- **Backgrounds:** solid ink surfaces + full-bleed photography; no
  gradients-as-decoration (only functional scrims), no repeating patterns.
- **Motion:** restrained — 160–280ms ease-out fades/opacity, a slow
  auto-scrolling category marquee, scroll-reveal (fade + rise 28px),
  accordion height transitions. No bounce, no spring, no infinite
  attention-grabbing loops on content.
- **Hover / press states:** buttons darken/fill on hover (red → brighter
  red, gold outline → solid gold fill); cards lift 4px with a soft shadow
  and their image scales 1.05×; press states translate 1px down. No
  opacity-only hovers.
- **Borders & radii:** mostly sharp — 2–8px radii (architectural, not
  bubbly); 1px hairline borders at low opacity; a signature **diagonal
  clip-path** cut is used sparingly as a brand motif (`--diagonal`).
- **Shadows:** soft, warm-black, low-opacity — a card shadow, a deeper
  "lift" shadow on hover, and a red glow reserved for the floating stat
  badge over imagery.
- **Cards:** flat surface (`--surface-card`), 1px low-opacity border, 8px
  radius, image on top / text below, gold-tinted hover border.
- **Transparency / blur:** used only for scrims over photography and the
  mobile nav drawer / dialog backdrop (`backdrop-filter: blur`) — never as
  a decorative glass panel.
- **Layout:** centered content column (`--maxw` 1240px) with fluid gutters;
  fixed header that solidifies (blur + bg) after scrolling past the hero.

## Iconography

The brochure contains **no icon system, icon font, or SVG icon set** —
only photography and typography. No icons were invented for the design
system's components (a checkmark/plus/chevron used inside `Checkbox`,
`Radio`, `Accordion`, `Toast`, `IconButton` etc. are minimal hand-drawn
strokes needed for those controls to function, kept to the barest
geometric shapes — not a styled "icon set").
For a real icon system in production use, the marketing site UI kit links
**Lucide** from CDN (`unpkg.com/lucide`) for the "About" capability list —
flagged here as a **substitution**, not a brochure-sourced asset. No emoji
or unicode-glyph icons are used anywhere.

---

## Index

- **`styles.css`** — global stylesheet entry (imports everything below).
- **`tokens/`** — `colors.css`, `typography.css`, `spacing.css` (radii,
  shadows, motion), `fonts.css` (Google Fonts import), `base.css` (element
  defaults + `.wf-eyebrow` / `.wf-display` / `.wf-rule` / `.wf-diagonal`
  helpers).
- **`components/ui.css`** — shared class-based styles for every component
  below (imported by `styles.css`).
- **`components/`** — reusable React primitives, grouped by concern:
  - `actions/` — **Button**, **IconButton**
  - `forms/` — **Field**, **Input**, **Textarea**, **Select**, **Checkbox**,
    **Radio**, **Switch**
  - `display/` — **Card**, **Badge**, **Tag**, **StatBlock**, **Divider**,
    **Accordion**
  - `brand/` — **Logo**, **Eyebrow**, **SectionHeading**
  - `feedback/` — **Dialog**, **Tooltip**, **Toast**, **Tabs**

  *Intentional additions* (no source component library was supplied, so this
  is an authored standard set sized to the brand's marketing-site needs —
  every component above was added deliberately for that reason, not copied
  from an existing kit.)
- **`ui_kits/website/index.html`** — the marketing homepage: hero, category
  marquee, collections grid, about split, services accordion, CTA band,
  footer. Fully click-through (mobile drawer, accordion, scroll reveal).
- **`guidelines/`** — foundation specimen cards (colors, type, spacing,
  brand/logo/imagery) that populate the Design System tab.
- **`assets/`** — `logo-lockup-{light,dark}.png`, `mark-{light,dark}.png`
  (both extracted from the brochure cover and re-colored for dark/light
  surfaces), `room-*.jpg` (six brochure interior photos).

## Caveats & open questions

- **Fonts are substitutes** (see above) — please share the real files.
- **No Figma / codebase was provided** — everything here is derived solely
  from the one PDF brochure and the Mireya reference URL; there is no
  existing component library to conform to, so the component set above was
  authored from scratch at a standard marketing-site scope.
- The brochure only shows a **cover + product photography spreads** — no
  additional site pages (e.g. a shop, blog, or dashboard) were shown, so
  only one UI kit (the marketing homepage) was built. Tell me if you'd like
  a products/catalog page, a project-gallery page, or a contact page next.
- Icon usage is a **substitution** (Lucide) since the brochure has none —
  flag if you'd like a different icon system.
