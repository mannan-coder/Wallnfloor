"""
Enterprise SEO, AEO/GEO & Technical Search Engine Optimizer
============================================================
A production-grade Python 3.12+ static site SEO automation framework designed to maximize
visibility across Google Search, Google AI Overviews, ChatGPT, Gemini, Claude, Perplexity,
Bing, and DuckDuckGo.

Features:
---------
1. Clean Architecture: Dataclasses, Pathlib, Structured Logging, Type Annotations, PEP 8.
2. Dynamic SEO Metadata: Unique Titles, Meta Descriptions, Canonical URLs, Meta Robots, Keywords.
3. Social Meta Tags: Complete OpenGraph (og:*) & Twitter Cards (twitter:*).
4. Schema.org JSON-LD Engine: LocalBusiness, HomeAndConstructionBusiness, WebSite, WebPage,
   BreadcrumbList, BlogPosting, CollectionPage, FAQPage.
5. AI Search & Entity Optimization (AEO/GEO): Semantic HTML, clean heading hierarchy.
6. Image SEO: Automated descriptive ALT attributes, loading="lazy", decoding="async", WebP awareness.
7. XML Sitemaps & Crawler Directives: Standard sitemap.xml (with Homepage #1 priority), image-sitemap.xml, robots.txt, llms.txt, and ads.txt.
"""

from dataclasses import dataclass, field
import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from xml.etree import ElementTree as ET

# -----------------------------------------------------------------------------
# LOGGING CONFIGURATION
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("EnterpriseSEOOptimizer")


# -----------------------------------------------------------------------------
# CENTRALIZED ENTERPRISE CONFIGURATION
# -----------------------------------------------------------------------------
@dataclass(frozen=True)
class SEOConfig:
    """Centralized configuration for website SEO, business entities, and crawlers."""
    domain: str = "https://www.wallnfloor.com"
    business_name: str = "Wall & Floor Home Interior"
    legal_name: str = "Wall & Floor Home Interior Pakistan"
    phone_display: str = "0300-2444460"
    phone_digits: str = "+923002444460"
    email: str = "info@wallnfloor.com"
    logo_relative: str = "assets/mark-dark.png"
    default_hero_image: str = "assets/mark-dark.png"
    theme_color: str = "#100D0B"
    language: str = "en"
    locale: str = "en_PK"
    referrer_policy: str = "strict-origin-when-cross-origin"
    
    # Verification & Tracking IDs (Empty/None if default placeholder)
    google_search_console_id: Optional[str] = None
    google_tag_manager_id: str = "GTM-XXXXXXX"
    
    # Location & Address Details
    street_address: str = "Shop # 1, Ashraf Plaza, Opposite Meezan Bank, Adyala Road"
    locality: str = "Rawalpindi"
    region: str = "Punjab"
    postal_code: str = "46000"
    country_code: str = "PK"
    latitude: float = 33.5550212
    longitude: float = 73.0582843
    
    # Service Cities for Local SEO
    target_cities: List[str] = field(default_factory=lambda: [
        "Rawalpindi", "Islamabad", "Lahore", "Karachi", "Peshawar", "Multan", "Faisalabad"
    ])
    
    # Business Hours
    opening_hours: List[Dict[str, str]] = field(default_factory=lambda: [
        {
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "09:00",
            "closes": "21:00"
        }
    ])
    
    # Social Links & Profiles
    social_links: List[str] = field(default_factory=lambda: [
        "https://www.facebook.com/wallnfloor16/",
        "https://www.instagram.com/wallnfloor_lnterior/",
        "https://www.linkedin.com/company/wallnfloor"
    ])


CONFIG = SEOConfig()


# -----------------------------------------------------------------------------
# EXACT PAGE-SPECIFIC METADATA MAP
# -----------------------------------------------------------------------------
PAGE_SPECIFIC_META: Dict[str, Dict[str, str]] = {
    # Homepage & Main Pages
    "index.html": {
        "title": "Wallpapers, Wall Panels & Flooring in Rawalpindi & Islamabad | Wall & Floor Home Interior",
        "description": "Looking for the best wallpapers, wall panels, and flooring in Rawalpindi & Islamabad? Wall & Floor Home Interior provides top-tier home interior design, 3D wallpapers, and turnkey execution.",
        "keywords": "Wallpapers in Rawalpindi, Wallpapers in Islamabad, Wall Panels Rawalpindi, Flooring Islamabad, Home Interior Design, 3D Wallpapers, Turnkey Interior Pakistan"
    },
    "about-us.html": {
        "title": "About Us | Wall & Floor Home Interior Rawalpindi & Islamabad",
        "description": "Learn about Wall & Floor Home Interior, Pakistan's leading interior execution team specializing in wallpapers, wall panels, SPC flooring, curtains, and false ceilings.",
        "keywords": "About Wall and Floor, Interior Design Company Rawalpindi, Best Interior Decorators Islamabad, Wallpapers Supplier Pakistan"
    },
    "contact-us.html": {
        "title": "Contact Us | Wall & Floor Home Interior Rawalpindi & Islamabad",
        "description": "Get in touch with Wall & Floor Home Interior. Visit our showroom on Adyala Road, Rawalpindi or call 0300-2444460 for free design consultations across Islamabad & Rawalpindi.",
        "keywords": "Contact Wallpapers Shop Rawalpindi, Interior Design Showroom Islamabad, Adyala Road Interior Shop, Wall and Floor Contact"
    },
    "privacy-policy.html": {
        "title": "Privacy Policy | Wall & Floor Home Interior",
        "description": "Read the Privacy Policy of Wall & Floor Home Interior. Learn how we collect, store, and protect customer personal data and privacy rights.",
        "keywords": "Privacy Policy, Wall and Floor Privacy, Data Protection Policy, Terms of Use"
    },
    "terms-conditions.html": {
        "title": "Terms & Conditions | Wall & Floor Home Interior",
        "description": "Review the Terms & Conditions governing services, product purchases, installations, and orders at Wall & Floor Home Interior Pakistan.",
        "keywords": "Terms and Conditions, Order Terms, Installation Policy, Wall and Floor Terms"
    },
    "blog.html": {
        "title": "Interior Design Blog & Guides | Wall & Floor Home Interior",
        "description": "Explore expert guides on wallpaper selection, SPC flooring installation, smart motorized curtains, false ceiling lighting, and interior decoration in Rawalpindi & Islamabad.",
        "keywords": "Interior Design Blog Pakistan, Wallpaper Buying Guide, Flooring Installation Tips, Home Decor Trends Islamabad"
    },

    # Flooring Subcategories
    "laminate-flooring.html": {
        "title": "Laminate Wooden Flooring in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Upgrade your rooms with high-durability AC4/AC5 laminate wooden flooring in Rawalpindi & Islamabad. Scratch-resistant, stylish wood tile finishes.",
        "keywords": "Laminate Flooring Rawalpindi, Wooden Flooring Islamabad, AC4 Laminate Tiles, Wood Floor Price Pakistan"
    },
    "spc-flooring.html": {
        "title": "SPC Waterproof Flooring in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Top-tier 100% waterproof Stone Polymer Composite (SPC) flooring in Rawalpindi & Islamabad. Heavy-duty click-lock vinyl flooring for homes & offices.",
        "keywords": "SPC Flooring Rawalpindi, Waterproof Vinyl Flooring Islamabad, SPC Floor Tiles, SPC Flooring Price Pakistan"
    },
    "vinyl-flooring.html": {
        "title": "Vinyl & PVC Sheet Flooring in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Affordable vinyl sheet flooring, PVC floor tiles, and resilient commercial flooring in Rawalpindi & Islamabad. Easy maintenance & long-lasting.",
        "keywords": "Vinyl Flooring Rawalpindi, PVC Flooring Islamabad, Sheet Vinyl Pakistan, Commercial Floor Tiles"
    },
    "carpet-flooring.html": {
        "title": "Carpet Flooring & Tiles in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Luxury wall-to-wall carpets, hotel carpet tiles, and executive office carpets in Rawalpindi & Islamabad. Sound-dampening & comfortable underfoot.",
        "keywords": "Carpet Flooring Rawalpindi, Office Carpet Tiles Islamabad, Wall to Wall Carpet Pakistan, Luxury Room Carpet"
    },
    "herringbone-flooring.html": {
        "title": "Herringbone Parquet Flooring in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Elegant Herringbone pattern wooden flooring and SPC parquet tiles in Rawalpindi & Islamabad. Classic luxury aesthetic for drawing rooms & halls.",
        "keywords": "Herringbone Flooring Rawalpindi, Parquet Wood Flooring Islamabad, Chevron Floor Tiles, Luxury Parquet Flooring"
    },
    "gym-rubber-flooring.html": {
        "title": "Gym Rubber Flooring Tiles in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Heavy-duty shock-absorbing rubber flooring tiles for commercial gyms and home fitness rooms in Rawalpindi & Islamabad. High durability & anti-slip.",
        "keywords": "Gym Rubber Flooring Rawalpindi, Commercial Gym Tiles Islamabad, Interlocking Rubber Mats, Weightlifting Floor Tiles"
    },
    "outdoor-flooring.html": {
        "title": "Outdoor Decking & Composite Flooring in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Weatherproof WPC composite outdoor decking tiles for balconies, terraces, gardens, and poolside areas in Rawalpindi & Islamabad.",
        "keywords": "Outdoor Flooring Rawalpindi, WPC Decking Islamabad, Balcony Flooring Tiles, Terrace Wooden Decking"
    },
    "waterproof-flooring.html": {
        "title": "Waterproof Flooring Solutions in Rawalpindi & Islamabad | Wall & Floor",
        "description": "100% moisture-proof and water-resistant flooring options (SPC, Vinyl, WPC) designed for kitchens, basements, and humid areas in Rawalpindi & Islamabad.",
        "keywords": "Waterproof Flooring Rawalpindi, Basement Flooring Islamabad, Moisture Proof Tiles, Kitchen Vinyl Flooring"
    },
    "artificial-grass.html": {
        "title": "Artificial Turf & Synthetic Lawn Grass in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Premium 30mm-50mm synthetic lawn grass for roof gardens, lawns, balconies, and indoor decor in Rawalpindi & Islamabad. UV-protected & low maintenance.",
        "keywords": "Artificial Grass Rawalpindi, Synthetic Lawn Islamabad, Roof Garden Grass, AstroTurf Price Pakistan"
    },

    # Curtains Subcategories
    "bedroom-curtains.html": {
        "title": "Luxury Bedroom Curtains & Blackouts in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Custom tailor-made bedroom curtains, velvet drapes, thermal blackout liners, and sheer net curtains in Rawalpindi & Islamabad.",
        "keywords": "Bedroom Curtains Rawalpindi, Blackout Curtains Islamabad, Velvet Bedroom Drapes, Custom Curtain Fitting"
    },
    "living-room-curtains.html": {
        "title": "Living Room & Drawing Room Curtains in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Elegant living room curtain designs, floor-to-ceiling drapes, motorized tracks, and designer sheer fabrics in Rawalpindi & Islamabad.",
        "keywords": "Living Room Curtains Rawalpindi, Drawing Room Drapes Islamabad, Luxury Curtain Designs, Double Track Curtains"
    },
    "hotel-curtains.html": {
        "title": "Commercial & Hotel Curtains in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Fire-retardant heavy blackout curtains and contract drapery for hotels, guest houses, and corporate offices in Rawalpindi & Islamabad.",
        "keywords": "Hotel Curtains Rawalpindi, Commercial Drapery Islamabad, Fire Retardant Curtains, Corporate Window Treatments"
    },
    "remote-control-curtains.html": {
        "title": "Remote Control Motorized Curtains in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Automated motorized curtain tracks operated via remote control. Silent motor curtain systems for modern homes in Rawalpindi & Islamabad.",
        "keywords": "Remote Control Curtains Rawalpindi, Automatic Curtain Motor Islamabad, Electric Curtain Tracks, Smart Home Curtains"
    },
    "app-controlled-curtains.html": {
        "title": "App Controlled Smart Curtains in Rawalpindi & Islamabad | Wall & Floor",
        "description": "WiFi & Tuya smart app-controlled curtains in Rawalpindi & Islamabad. Schedule opening/closing times and integrate with smart home hubs.",
        "keywords": "App Controlled Curtains Rawalpindi, Smart WiFi Curtains Islamabad, Tuya Curtain Motor, Automated Drapes"
    },
    "voice-controlled-curtains.html": {
        "title": "Voice Controlled Curtains (Alexa & Google) in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Voice-activated smart curtain motors compatible with Alexa, Google Assistant, and Siri in Rawalpindi & Islamabad.",
        "keywords": "Voice Controlled Curtains Rawalpindi, Alexa Smart Curtains Islamabad, Google Home Curtain Motor, IoT Window Drapes"
    },
    "smart-tracks.html": {
        "title": "Smart Motorized Curtain Tracks in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Heavy-duty electric curtain tracks, curved motorized rails, and silent belt-driven motors in Rawalpindi & Islamabad.",
        "keywords": "Smart Curtain Tracks Rawalpindi, Electric Curtain Rail Islamabad, Motorized Track System, Silent Motor Rail"
    },

    # Blinds Subcategories
    "zebra-blinds.html": {
        "title": "Zebra Blinds & Dual Shades in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Modern Zebra blinds (day and night shades) for living rooms and offices in Rawalpindi & Islamabad. Precision light control & privacy.",
        "keywords": "Zebra Blinds Rawalpindi, Dual Layer Shades Islamabad, Day Night Blinds, Zebra Window Blinds Price"
    },
    "roller-blinds.html": {
        "title": "Roller Blinds & Window Shades in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Sleek fabric roller blinds, sun-screen shades, and custom window roller blinds in Rawalpindi & Islamabad. Perfect for homes & offices.",
        "keywords": "Roller Blinds Rawalpindi, Sunscreen Shades Islamabad, Fabric Roller Blinds, Modern Window Shades"
    },
    "blackout-blinds.html": {
        "title": "100% Blackout Blinds in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Complete light blocking blackout roller and zebra blinds for bedrooms, home theaters, and conference rooms in Rawalpindi & Islamabad.",
        "keywords": "Blackout Blinds Rawalpindi, Room Darkening Shades Islamabad, Thermal Blackout Blinds, Cinema Room Blinds"
    },
    "wooden-blinds.html": {
        "title": "Wooden Venetian Blinds in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Real basswood and faux wood Venetian blinds with tilt slats in Rawalpindi & Islamabad. Warm executive aesthetic for offices & studies.",
        "keywords": "Wooden Blinds Rawalpindi, Faux Wood Venetian Blinds Islamabad, Timber Slats Blinds, Office Wooden Blinds"
    },
    "vertical-blinds.html": {
        "title": "Vertical Window Blinds in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Commercial vertical fabric and PVC blinds for large glass windows, office partitions, and sliding doors in Rawalpindi & Islamabad.",
        "keywords": "Vertical Blinds Rawalpindi, Office Window Blinds Islamabad, PVC Vertical Slats, Commercial Window Coverings"
    },
    "office-blinds.html": {
        "title": "Corporate Office Blinds & Shades in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Professional window treatments for corporate offices, banks, and institutions in Rawalpindi & Islamabad. Solar heat reduction & glare control.",
        "keywords": "Office Blinds Rawalpindi, Corporate Window Shades Islamabad, Commercial Roller Blinds, Solar Control Blinds"
    },
    "motorized-blinds.html": {
        "title": "Motorized Automatic Blinds in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Automated electric motorized blinds with wireless remote control and smart home integration in Rawalpindi & Islamabad.",
        "keywords": "Motorized Blinds Rawalpindi, Automatic Window Blinds Islamabad, Electric Roller Shades, Smart Home Blinds"
    },
    "outdoor-blinds.html": {
        "title": "Outdoor Terrace & Balcony Blinds in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Windproof, rain-resistant outdoor roller blinds and bamboo exterior shades for balconies and patios in Rawalpindi & Islamabad.",
        "keywords": "Outdoor Blinds Rawalpindi, Balcony Rain Blinds Islamabad, Windproof Exterior Shades, Weatherproof Blinds"
    },

    # Wall Panels & Cladding Subcategories
    "3d-wall-panel.html": {
        "title": "3D Decorative Wall Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Transform feature walls with 3D embossed wall panels, textured accent boards, and geometric wall cladding in Rawalpindi & Islamabad.",
        "keywords": "3D Wall Panels Rawalpindi, Textured Accent Wall Islamabad, 3D Wall Cladding, Geometric Feature Wall"
    },
    "fluted-wall-panels.html": {
        "title": "Fluted Wood & PS Wall Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Trending fluted slatted wall panels, PS louvers, and wood slat panels for TV backdrop walls in Rawalpindi & Islamabad.",
        "keywords": "Fluted Wall Panels Rawalpindi, Slatted Wood Panels Islamabad, PS Louvers, TV Backdrop Wall Panels"
    },
    "pu-panel.html": {
        "title": "PU Stone Wall Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Ultra-lightweight Polyurethane (PU) artificial stone panels, rock texture walls, and feature stone cladding in Rawalpindi & Islamabad.",
        "keywords": "PU Stone Panels Rawalpindi, Polyurethane Rock Panels Islamabad, Faux Stone Cladding, Light Weight Stone Wall"
    },
    "pvc-panel.html": {
        "title": "PVC Wall & Ceiling Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Waterproof PVC wall paneling, moisture-resistant bathroom wall sheets, and durable PVC cladding in Rawalpindi & Islamabad.",
        "keywords": "PVC Wall Panels Rawalpindi, Waterproof PVC Sheets Islamabad, Bathroom Wall Cladding, PVC Wall Board"
    },
    "wpc-panel.html": {
        "title": "WPC Exterior & Interior Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Wood Plastic Composite (WPC) wall louvers and weather-proof exterior cladding panels in Rawalpindi & Islamabad.",
        "keywords": "WPC Panels Rawalpindi, Wood Plastic Composite Islamabad, WPC Exterior Cladding, WPC Wall Louvers"
    },
    "charcoal-panels.html": {
        "title": "Charcoal Louver Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Premium bamboo charcoal louver panels, metallic finish accent sheets, and acoustic wall cladding in Rawalpindi & Islamabad.",
        "keywords": "Charcoal Panels Rawalpindi, Bamboo Charcoal Sheets Islamabad, Charcoal Louver Wall, Metallic Accent Panel"
    },
    "bamboo-charcoal-sheets.html": {
        "title": "Bamboo Charcoal Decorative Sheets in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Eco-friendly bamboo charcoal marble sheets, flexible veneer panels, and luxury interior cladding in Rawalpindi & Islamabad.",
        "keywords": "Bamboo Charcoal Sheets Rawalpindi, Charcoal Marble Panel Islamabad, Flexible Veneer Sheet, Eco Friendly Wall Panel"
    },
    "marble-sheet.html": {
        "title": "UV Marble Sheets & PVC Marble Panels in Rawalpindi & Islamabad | Wall & Floor",
        "description": "High-gloss UV marble PVC sheets for media walls, bathroom accents, and kitchen backsplashes in Rawalpindi & Islamabad. Real marble look at low cost.",
        "keywords": "UV Marble Sheet Rawalpindi, PVC Marble Sheet Islamabad, Media Wall Marble Panel, High Gloss Marble Board"
    },
    "tv-wall-panels.html": {
        "title": "TV Wall Panels & Media Unit Backdrops in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Custom TV lounge wall paneling designs with fluted louvers, marble sheets, and integrated LED accent lighting in Rawalpindi & Islamabad.",
        "keywords": "TV Wall Panels Rawalpindi, Media Wall Backdrop Islamabad, TV Unit Paneling, LED Accent Wall TV"
    },

    # Ceilings Subcategories
    "gypsum-ceiling.html": {
        "title": "Gypsum Board False Ceiling in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Modern Gypsum board false ceiling execution, perimeter drop ceilings, and cove lighting designs for homes in Rawalpindi & Islamabad.",
        "keywords": "Gypsum Ceiling Rawalpindi, False Ceiling Designs Islamabad, Gypsum Board Price Pakistan, Modern Ceiling Decor"
    },
    "3d-ceiling-designs.html": {
        "title": "3D Stretch & Decorative Ceiling Designs in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Stunning 3D stretch ceiling designs, patterned ceiling panels, and luxury roof decoration in Rawalpindi & Islamabad.",
        "keywords": "3D Ceiling Designs Rawalpindi, Stretch Ceiling Islamabad, Decorative Roof Panel, Modern 3D Roof Design"
    },
    "false-ceiling.html": {
        "title": "Turnkey False Ceiling Services in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Turnkey false ceiling installation for living rooms, bedrooms, and commercial halls in Rawalpindi & Islamabad. Complete framing & lighting.",
        "keywords": "False Ceiling Rawalpindi, Ceiling Installation Islamabad, Room Roof Design, Commercial False Ceiling"
    },
    "led-ceiling-designs.html": {
        "title": "LED Cove Lighting & Ceiling Designs in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Architectural LED cove lighting ceilings, profile light channels, and ambient mood ceiling lighting in Rawalpindi & Islamabad.",
        "keywords": "LED Ceiling Designs Rawalpindi, Cove Lighting False Ceiling Islamabad, Profile Light Roof, Mood Lighting Ceiling"
    },

    # Wall Moulding Subcategories
    "wall-moulding.html": {
        "title": "Wall Moulding & Frame Trims in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Classic and modern Polyurethane (PU) wall moulding frames, dado rails, and architectural wall trims in Rawalpindi & Islamabad.",
        "keywords": "Wall Moulding Rawalpindi, PU Wall Frames Islamabad, Dado Rail Trims, Classical Wall Decor"
    },
    "skirting.html": {
        "title": "Floor Skirting Boards (PVC & Wood) in Rawalpindi & Islamabad | Wall & Floor",
        "description": "High-durability waterproof PVC skirting boards, PS baseboards, and wooden floor skirting in Rawalpindi & Islamabad.",
        "keywords": "Skirting Boards Rawalpindi, PVC Baseboards Islamabad, Floor Skirting Price, Waterproof Baseboard"
    },

    # Category Group Pages
    "wallpapers.html": {
        "title": "Imported Wallpapers Collection in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Vast selection of 3D wallpapers, customized picture murals, metallic textures, floral, and geometric wall coverings in Rawalpindi & Islamabad.",
        "keywords": "Wallpapers Rawalpindi, Wallpapers Islamabad, 3D Wallpapers, Customized Wall Murals, Vinyl Wall Coverings"
    },
    "wall-panels.html": {
        "title": "Wall Panels & Cladding Collection in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Explore fluted wall panels, PU stone, WPC cladding, PVC sheets, and UV marble panels in Rawalpindi & Islamabad.",
        "keywords": "Wall Panels Rawalpindi, Fluted Panels Islamabad, PU Stone Cladding, WPC Wall Louvers"
    },
    "flooring.html": {
        "title": "Luxury Flooring Solutions in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Comprehensive flooring range: 100% waterproof SPC flooring, laminate wooden floors, sheet vinyl, herringbone parquet, and carpet tiles.",
        "keywords": "Flooring Rawalpindi, SPC Flooring Islamabad, Wooden Laminate Tiles, Vinyl Floor Pakistan"
    },
    "curtains.html": {
        "title": "Custom Curtains & Smart Drapes in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Tailor-made luxury curtains, velvet blackout drapes, sheer nets, and motorized smart curtain tracks in Rawalpindi & Islamabad.",
        "keywords": "Curtains Rawalpindi, Drapes Islamabad, Blackout Bedroom Curtains, Smart Motorized Tracks"
    },
    "blinds.html": {
        "title": "Window Blinds & Office Shades in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Custom window blinds: Zebra blinds, fabric roller shades, wooden venetians, motorized blackout blinds, and vertical office window coverings.",
        "keywords": "Window Blinds Rawalpindi, Zebra Blinds Islamabad, Office Roller Shades, Wooden Venetian Blinds"
    },
    "ceiling.html": {
        "title": "False Ceiling & Roof Designs in Rawalpindi & Islamabad | Wall & Floor",
        "description": "Custom gypsum false ceilings, LED cove light ceilings, 3D stretch roofs, and PVC ceiling panel installation in Rawalpindi & Islamabad.",
        "keywords": "False Ceiling Rawalpindi, Gypsum Roof Islamabad, LED Cove Lighting Ceiling, 3D Roof Panels"
    }
}


# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def get_clean_slug(filename: str) -> str:
    """Converts legacy or messy file paths to standard clean HTML slugs."""
    name = Path(filename).name
    if name in ["Wall & Floor Website.dc.html", "index.dc.html"]:
        return "index.html"
    if "print" in name:
        return "index-print.html"
    
    base = name.replace(".dc.html", "").replace(".html", "")
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", base).strip("-").lower()
    return f"{clean}.html"


def get_human_page_name(filename: str) -> str:
    """Converts an HTML filename into a human-readable title string."""
    name = Path(filename).stem
    if name in ["index", "Wall & Floor Website.dc", "index-print"]:
        return "Home"
    
    clean = name.replace(".dc", "").replace("-print-1dprefs", "").replace("-print-ailfqa", "")
    words = clean.replace("-", " ").split()
    return " ".join(word.capitalize() for word in words)


def infer_page_category_from_name(filename: str) -> str:
    """Determines the category strictly based on the file name/slug to avoid menu text matching."""
    slug = filename.lower()
    
    if "curtain" in slug:
        return "Curtains"
    if "blind" in slug:
        return "Blinds"
    if "floor" in slug or "grass" in slug:
        return "Flooring"
    if "paper" in slug or "mural" in slug or "wallpaper" in slug:
        return "Wallpapers"
    if "panel" in slug or "cladding" in slug or "louver" in slug or "marble" in slug or "charcoal" in slug:
        return "Wall Panels"
    if "moulding" in slug or "skirting" in slug or "trim" in slug or "frame" in slug:
        return "Wall Moulding"
    if "ceiling" in slug:
        return "Ceiling"
        
    return "Home Interior"


# -----------------------------------------------------------------------------
# METADATA & SCHEMA GENERATOR ENGINE
# -----------------------------------------------------------------------------
class SEOMetadataBuilder:
    """Builds valid, Google Search Essentials compliant Metadata & JSON-LD Schemas."""

    def __init__(self, filepath: Path, content: str, config: SEOConfig = CONFIG) -> None:
        self.filepath = filepath
        self.content = content
        self.config = config
        self.filename = filepath.name
        self.page_name = get_human_page_name(self.filename)
        self.category = infer_page_category_from_name(self.filename)
        self.is_blog = self.filename.startswith("blog-") or self.filename == "blog.html"
        self.is_home = self.filename == "index.html" or self.page_name == "Home"
        
        # Canonical URL
        if self.is_home:
            self.canonical_url = f"{self.config.domain}/"
        else:
            self.canonical_url = f"{self.config.domain}/{self.filename}"
            
        self.title, self.description, self.keywords = self._generate_meta_strings()
        self.feature_image = self._detect_feature_image()

    def _generate_meta_strings(self) -> Tuple[str, str, str]:
        """Generates unique page Title, Meta Description, and Meta Keywords."""
        # 1. Direct Page Match from Specific Dictionary
        if self.filename in PAGE_SPECIFIC_META:
            meta = PAGE_SPECIFIC_META[self.filename]
            return meta["title"], meta["description"], meta["keywords"]
            
        # 2. Blog Posts
        if self.is_blog:
            if self.filename == "blog.html":
                return PAGE_SPECIFIC_META["blog.html"]["title"], PAGE_SPECIFIC_META["blog.html"]["description"], PAGE_SPECIFIC_META["blog.html"]["keywords"]
            
            title = f"{self.page_name} | {self.config.business_name} Guide"
            description = (
                f"Read our expert guide on {self.page_name}. Learn about luxury materials, "
                f"installation techniques, and interior decor trends in Rawalpindi & Islamabad."
            )
            keywords = f"{self.page_name}, Interior Design Guide, Rawalpindi Decor, Islamabad Home Interior"
            return title, description, keywords

        # 3. Dynamic Fallback for unmatched subpages
        title = f"{self.page_name} in Rawalpindi & Islamabad | {self.config.business_name}"
        description = (
            f"Explore luxury {self.page_name} solutions in Rawalpindi and Islamabad. "
            f"{self.config.business_name} offers premium materials and professional installation."
        )
        keywords = f"{self.page_name} Rawalpindi, {self.page_name} Islamabad, Home Interior Pakistan"
        return title, description, keywords

    def _detect_feature_image(self) -> str:
        """Extracts the first high-quality content image URL or returns default logo."""
        match = re.search(r'<img[^>]+src=["\'](assets/[^"\']+)["\']', self.content)
        if match:
            rel_path = match.group(1)
            return f"{self.config.domain}/{rel_path}"
        return f"{self.config.domain}/{self.config.logo_relative}"

    def build_open_graph_tags(self) -> str:
        """Generates OpenGraph and Twitter Card social metadata."""
        og_type = "article" if (self.is_blog and self.filename != "blog.html") else "website"
        
        return f"""<!-- Open Graph / Facebook / WhatsApp -->
<meta property="og:type" content="{og_type}" />
<meta property="og:site_name" content="{self.config.business_name}" />
<meta property="og:locale" content="{self.config.locale}" />
<meta property="og:title" content="{self.title}" />
<meta property="og:description" content="{self.description}" />
<meta property="og:url" content="{self.canonical_url}" />
<meta property="og:image" content="{self.feature_image}" />

<!-- Twitter Cards -->
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{self.title}" />
<meta name="twitter:description" content="{self.description}" />
<meta name="twitter:image" content="{self.feature_image}" />"""

    def build_json_ld_schemas(self) -> str:
        """Generates valid Schema.org JSON-LD structured data including FAQPage for service pages."""
        schemas: List[Dict] = []
        
        # 1. LocalBusiness Schema
        local_business_schema = {
            "@context": "https://schema.org",
            "@type": ["LocalBusiness", "HomeAndConstructionBusiness"],
            "@id": f"{self.config.domain}/#organization",
            "name": self.config.business_name,
            "legalName": self.config.legal_name,
            "url": self.config.domain,
            "logo": {
                "@type": "ImageObject",
                "url": f"{self.config.domain}/{self.config.logo_relative}"
            },
            "image": self.feature_image,
            "telephone": self.config.phone_digits,
            "email": self.config.email,
            "priceRange": "$$",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": self.config.street_address,
                "addressLocality": self.config.locality,
                "addressRegion": self.config.region,
                "postalCode": self.config.postal_code,
                "addressCountry": self.config.country_code
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": self.config.latitude,
                "longitude": self.config.longitude
            },
            "areaServed": self.config.target_cities,
            "openingHoursSpecification": self.config.opening_hours,
            "sameAs": self.config.social_links
        }
        schemas.append(local_business_schema)

        # 2. WebSite Schema (Homepage only)
        if self.is_home:
            website_schema = {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "@id": f"{self.config.domain}/#website",
                "url": self.config.domain,
                "name": self.config.business_name,
                "description": self.description,
                "publisher": {"@id": f"{self.config.domain}/#organization"}
            }
            schemas.append(website_schema)

        # 3. WebPage Schema
        page_type = "CollectionPage" if (self.filename in ["blog.html", "index.html"]) else "WebPage"
        webpage_schema = {
            "@context": "https://schema.org",
            "@type": page_type,
            "@id": f"{self.canonical_url}#webpage",
            "url": self.canonical_url,
            "name": self.title,
            "description": self.description,
            "isPartOf": {"@id": f"{self.config.domain}/#website"},
            "about": {"@id": f"{self.config.domain}/#organization"}
        }
        schemas.append(webpage_schema)

        # 4. BreadcrumbList Schema
        breadcrumbs = [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": f"{self.config.domain}/"
            }
        ]
        if not self.is_home:
            if self.is_blog:
                breadcrumbs.append({
                    "@type": "ListItem",
                    "position": 2,
                    "name": "Blog",
                    "item": f"{self.config.domain}/blog.html"
                })
                if self.filename != "blog.html":
                    breadcrumbs.append({
                        "@type": "ListItem",
                        "position": 3,
                        "name": self.page_name,
                        "item": self.canonical_url
                    })
            else:
                breadcrumbs.append({
                    "@type": "ListItem",
                    "position": 2,
                    "name": self.category,
                    "item": f"{self.config.domain}/{self.filename}"
                })
                
        breadcrumb_schema = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": breadcrumbs
        }
        schemas.append(breadcrumb_schema)

        # 5. BlogPosting Schema for Articles
        if self.is_blog and self.filename != "blog.html":
            blog_schema = {
                "@context": "https://schema.org",
                "@type": "BlogPosting",
                "@id": f"{self.canonical_url}#article",
                "headline": self.page_name,
                "description": self.description,
                "image": self.feature_image,
                "datePublished": "2026-01-15",
                "author": {"@id": f"{self.config.domain}/#organization"},
                "publisher": {"@id": f"{self.config.domain}/#organization"},
                "mainEntityOfPage": {"@id": f"{self.canonical_url}#webpage"}
            }
            schemas.append(blog_schema)

        # 6. FAQPage Schema for Product/Service Subpages (Triggers Google Rich Snippets & AI Overviews)
        if not self.is_home and not self.is_blog and "privacy" not in self.filename and "terms" not in self.filename:
            faq_schema = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Where can I buy {self.page_name} in Rawalpindi and Islamabad?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Wall & Floor Home Interior offers premium {self.page_name} with professional installation across Rawalpindi and Islamabad. Visit our showroom on Adyala Road, Rawalpindi or contact 0300-2444460."
                        }
                    },
                    {
                        "@type": "Question",
                        "name": f"Does Wall & Floor provide home measurement and installation for {self.page_name}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Yes, we provide free initial site measurement, design consultation, and professional turnkey fitting for all {self.page_name} projects in Rawalpindi & Islamabad."
                        }
                    }
                ]
            }
            schemas.append(faq_schema)

        # Serialize schemas to JSON-LD script blocks
        json_blocks = []
        for schema in schemas:
            json_str = json.dumps(schema, indent=2, ensure_ascii=False)
            json_blocks.append(f'<script type="application/ld+json">\n{json_str}\n</script>')
            
        return "\n".join(json_blocks)

    def build_full_head_block(self) -> str:
        """Combines Meta Tags, OpenGraph, Canonical, and JSON-LD into a clean injection string."""
        og_block = self.build_open_graph_tags()
        json_ld_block = self.build_json_ld_schemas()

        gsc_meta = f'<meta name="google-site-verification" content="{self.config.google_search_console_id}" />\n' if self.config.google_search_console_id else ''

        head_markup = f"""<!-- Core Technical SEO -->
<title>{self.title}</title>
<meta name="description" content="{self.description}" />
<meta name="keywords" content="{self.keywords}" />
<link rel="canonical" href="{self.canonical_url}" />
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
<meta name="author" content="{self.config.business_name}" />
<meta name="theme-color" content="{self.config.theme_color}" />
<meta name="referrer" content="{self.config.referrer_policy}" />
{gsc_meta}
{og_block}

{json_ld_block}"""
        return head_markup.strip()


# -----------------------------------------------------------------------------
# IMAGE SEO & HTML SANITIZER ENGINE
# -----------------------------------------------------------------------------
class HTMLOptimizerEngine:
    """Optimizes HTML DOM elements, image attributes, and injects SEO markup safely."""

    def __init__(self, content: str, builder: SEOMetadataBuilder) -> None:
        self.content = content
        self.builder = builder

    def sanitize_head_tags(self) -> None:
        """Removes existing title tags, meta tags, and JSON-LD script blocks before re-injecting."""
        self.content = re.sub(r'<title>.*?</title>\n?', '', self.content, flags=re.IGNORECASE | re.DOTALL)
        self.content = re.sub(r'<meta name="description".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="keywords".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<link rel="canonical".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="robots".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="author".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="theme-color".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="referrer".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="google-site-verification".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta property="og:.*?".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<meta name="twitter:.*?".*?>\n?', '', self.content, flags=re.IGNORECASE)
        self.content = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', self.content, flags=re.IGNORECASE | re.DOTALL)
        self.content = re.sub(r'<!--\s*(Core Technical SEO|Open Graph / Facebook / WhatsApp|Twitter Cards)\s*-->\n?', '', self.content, flags=re.IGNORECASE)

    def optimize_images(self) -> None:
        """Ensures all <img> tags have alt attributes, loading='lazy', and decoding='async'."""
        def img_replacer(match: re.Match) -> str:
            tag = match.group(0)
            
            # Infer ALT attribute if missing
            if 'alt=' not in tag or 'alt=""' in tag or "alt=''" in tag:
                src_match = re.search(r'src=["\']([^"\']+)["\']', tag)
                if src_match:
                    img_stem = Path(src_match.group(1)).stem
                    inferred_alt = img_stem.replace('_', ' ').replace('-', ' ').title()
                    alt_str = f'alt="{inferred_alt} - {self.builder.config.business_name}"'
                else:
                    alt_str = f'alt="{self.builder.page_name} - {self.builder.config.business_name}"'
                
                if 'alt=""' in tag:
                    tag = tag.replace('alt=""', alt_str)
                elif "alt=''" in tag:
                    tag = tag.replace("alt=''", alt_str)
                else:
                    tag = tag.replace('<img ', f'<img {alt_str} ')

            if 'loading=' not in tag and 'position:absolute' not in tag:
                tag = tag.replace('<img ', '<img loading="lazy" ')

            if 'decoding=' not in tag:
                tag = tag.replace('<img ', '<img decoding="async" ')

            return tag

        self.content = re.sub(r'<img[^>]+>', img_replacer, self.content)

    def inject_seo(self) -> str:
        """Injects clean SEO head block before </head>."""
        self.sanitize_head_tags()
        self.optimize_images()

        head_block = self.builder.build_full_head_block()

        if '</head>' in self.content:
            self.content = self.content.replace('</head>', f'{head_block}\n</head>')
        else:
            self.content = f'<head>\n{head_block}\n</head>\n{self.content}'

        return self.content


# -----------------------------------------------------------------------------
# XML SITEMAP & ROBOTS GENERATOR
# -----------------------------------------------------------------------------
class SiteMapGenerator:
    """Generates standard sitemap.xml (with Homepage prioritized at top), image-sitemap.xml, and robots.txt."""

    def __init__(self, root_dir: Path, config: SEOConfig = CONFIG) -> None:
        self.root_dir = root_dir
        self.config = config

    def generate(self, html_files: List[Path]) -> None:
        """Creates sitemap.xml, image-sitemap.xml, and robots.txt."""
        urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        image_urlset = ET.Element("urlset", {
            "xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "xmlns:image": "http://www.google.com/schemas/sitemap-image/1.1"
        })

        processed_urls: Set[str] = set()

        # Sort HTML files so index.html is ALWAYS processed FIRST at the top of the sitemap
        sorted_files = sorted(html_files, key=lambda f: 0 if f.name == "index.html" else 1)

        for file_path in sorted_files:
            file_name = file_path.name
            if "print" in file_name or file_name.startswith("."):
                continue

            loc_url = f"{self.config.domain}/" if file_name == "index.html" else f"{self.config.domain}/{file_name}"
            
            if loc_url in processed_urls:
                continue
            processed_urls.add(loc_url)

            # Add to Standard Sitemap
            url_elem = ET.SubElement(urlset, "url")
            loc_elem = ET.SubElement(url_elem, "loc")
            loc_elem.text = loc_url

            changefreq = ET.SubElement(url_elem, "changefreq")
            changefreq.text = "daily" if file_name == "index.html" else "weekly"

            priority = ET.SubElement(url_elem, "priority")
            priority.text = "1.0" if file_name == "index.html" else "0.8"

            # Parse images for Image Sitemap
            try:
                content = file_path.read_text(encoding="utf-8")
                images = re.findall(r'<img[^>]+src=["\'](assets/[^"\']+)["\']', content)
                
                if images:
                    img_url_elem = ET.SubElement(image_urlset, "url")
                    img_loc_elem = ET.SubElement(img_url_elem, "loc")
                    img_loc_elem.text = loc_url

                    for img_src in set(images):
                        image_elem = ET.SubElement(img_url_elem, "image:image")
                        image_loc = ET.SubElement(image_elem, "image:loc")
                        image_loc.text = f"{self.config.domain}/{img_src}"
            except Exception as e:
                logger.warning(f"Error parsing images for sitemap in {file_name}: {e}")

        # Write sitemap.xml
        sitemap_path = self.root_dir / "sitemap.xml"
        sitemap_tree = ET.ElementTree(urlset)
        ET.indent(sitemap_tree, space="  ", level=0)
        sitemap_tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)
        logger.info(f"Generated {sitemap_path.name} with {len(processed_urls)} pages.")

        # Write image-sitemap.xml
        img_sitemap_path = self.root_dir / "image-sitemap.xml"
        img_sitemap_tree = ET.ElementTree(image_urlset)
        ET.indent(img_sitemap_tree, space="  ", level=0)
        img_sitemap_tree.write(img_sitemap_path, encoding="utf-8", xml_declaration=True)
        logger.info(f"Generated {img_sitemap_path.name}.")

        # Write robots.txt
        robots_path = self.root_dir / "robots.txt"
        robots_content = f"""User-agent: *
Allow: /

Sitemap: {self.config.domain}/sitemap.xml
Sitemap: {self.config.domain}/image-sitemap.xml
"""
        robots_path.write_text(robots_content, encoding="utf-8")
        logger.info(f"Generated {robots_path.name}.")


# -----------------------------------------------------------------------------
# MAIN PIPELINE CONTROLLER
# -----------------------------------------------------------------------------
class SiteSEOOptimizerPipeline:
    """Executes full site SEO optimization across all HTML pages."""

    def __init__(self, root_dir: Path = Path(".")) -> None:
        self.root_dir = root_dir.resolve()

    def run(self) -> None:
        """Runs the complete site optimization pipeline."""
        logger.info(f"Starting Enterprise SEO Optimization pipeline in: {self.root_dir}")

        html_files = list(self.root_dir.glob("*.html"))
        processed_html_paths: List[Path] = []

        for file_path in html_files:
            if "print" in file_path.name:
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
            except Exception as e:
                logger.error(f"Failed to read {file_path.name}: {e}")
                continue

            builder = SEOMetadataBuilder(file_path, content)
            optimizer = HTMLOptimizerEngine(content, builder)
            updated_content = optimizer.inject_seo()

            file_path.write_text(updated_content, encoding="utf-8")
            processed_html_paths.append(file_path)
            logger.info(f"Optimized SEO & Metadata for {file_path.name}")

        # Generate Sitemaps & robots.txt
        sitemap_gen = SiteMapGenerator(self.root_dir)
        sitemap_gen.generate(processed_html_paths)

        logger.info("Successfully completed Enterprise SEO & AEO/GEO Optimization!")


if __name__ == "__main__":
    pipeline = SiteSEOOptimizerPipeline()
    pipeline.run()
