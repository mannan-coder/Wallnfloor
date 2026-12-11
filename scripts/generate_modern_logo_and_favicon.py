import os
from PIL import Image, ImageDraw

def create_red_grey_logo_mark(size=512, bg_type="transparent"):
    """
    Creates the original Wall & Floor RED + GREY double-square logo mark.
    bg_type: 'transparent', 'light_grey', or 'dark'
    """
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    pad = int(canvas_size * 0.05)
    w = canvas_size
    h = canvas_size
    
    if bg_type == "light_grey":
        # Light Grey badge for Google Search white background visibility
        badge_box = [pad, pad, w - pad, h - pad]
        radius = int(canvas_size * 0.22)
        
        # Slate 300 subtle border
        border_pad = pad - int(canvas_size * 0.008)
        draw.rounded_rectangle(
            [border_pad, border_pad, w - border_pad, h - border_pad],
            radius=radius + 6,
            fill=(203, 213, 225, 255) # Slate 300
        )
        
        # Light grey background (#F1F5F9 Slate 100)
        draw.rounded_rectangle(
            badge_box,
            radius=radius,
            fill=(241, 245, 249, 255)
        )
        
        # Dark charcoal inner card for maximum contrast of Red & Grey lines
        card_pad = pad + int(canvas_size * 0.08)
        draw.rounded_rectangle(
            [card_pad, card_pad, w - card_pad, h - card_pad],
            radius=int(radius * 0.65),
            fill=(16, 13, 11, 255) # #100D0B obsidian dark
        )
        
        content_box = [card_pad, card_pad, w - card_pad, h - card_pad]
    elif bg_type == "dark":
        badge_box = [pad, pad, w - pad, h - pad]
        radius = int(canvas_size * 0.22)
        draw.rounded_rectangle(
            badge_box,
            radius=radius,
            fill=(16, 13, 11, 255)
        )
        content_box = badge_box
    else:
        content_box = [pad, pad, w - pad, h - pad]
        
    # Geometric Double-Square: RED & GREY
    cx = (content_box[0] + content_box[2]) / 2
    cy = (content_box[1] + content_box[3]) / 2
    box_w = (content_box[2] - content_box[0]) * 0.56
    
    stroke_w = max(4, int(canvas_size * 0.048))
    
    # RED & GREY Palette
    red_bright = (224, 35, 28, 255)   # Vibrant Brand Red #E0231C
    red_deep = (196, 20, 27, 255)     # Brand Red #C4141B
    
    grey_bright = (148, 163, 184, 255) # Slate 400 Grey #94A3B8
    grey_deep = (100, 116, 139, 255)   # Slate 500 Grey #64748B
    
    off = box_w * 0.26
    
    # Square 1: Top-Left RED Square
    s1_left = cx - box_w * 0.5 - off * 0.5
    s1_top = cy - box_w * 0.5 - off * 0.5
    s1_right = s1_left + box_w
    s1_bottom = s1_top + box_w
    
    # Square 2: Bottom-Right GREY Square
    s2_left = cx - box_w * 0.5 + off * 0.5
    s2_top = cy - box_w * 0.5 + off * 0.5
    s2_right = s2_left + box_w
    s2_bottom = s2_top + box_w
    
    # Draw Square 2 (Bottom-Right GREY)
    draw.rectangle([s2_left, s2_top, s2_right, s2_bottom], outline=grey_deep, width=stroke_w + 4)
    draw.rectangle([s2_left, s2_top, s2_right, s2_bottom], outline=grey_bright, width=stroke_w)
    
    # Draw Square 1 (Top-Left RED)
    draw.rectangle([s1_left, s1_top, s1_right, s1_bottom], outline=red_deep, width=stroke_w + 4)
    draw.rectangle([s1_left, s1_top, s1_right, s1_bottom], outline=red_bright, width=stroke_w)
    
    # Overlapping intersection accent diamond / square
    is_left = max(s1_left, s2_left)
    is_top = max(s1_top, s2_top)
    is_right = min(s1_right, s2_right)
    is_bottom = min(s1_bottom, s2_bottom)
    
    icx = (is_left + is_right) / 2
    icy = (is_top + is_bottom) / 2
    i_size = (is_right - is_left) * 0.35
    
    draw.rectangle(
        [icx - i_size, icy - i_size, icx + i_size, icy + i_size],
        fill=red_bright
    )
    
    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    return final_img

# Create directories
os.makedirs("assets", exist_ok=True)

# 1. Generate navbar RED & GREY logo mark
mark_nav = create_red_grey_logo_mark(size=512, bg_type="transparent")
mark_nav.save("assets/mark-dark.png", "PNG")
mark_nav.save("assets/mark-dark.webp", "WEBP", quality=95)

# 2. Generate light-grey badge mark for favicon & Google Search
mark_light = create_red_grey_logo_mark(size=512, bg_type="light_grey")
mark_light.save("assets/mark-light.webp", "WEBP", quality=95)
mark_light.save("assets/mark-light.png", "PNG")

# 3. Generate multi-size ICO
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
ico_images = [create_red_grey_logo_mark(size=s[0], bg_type="light_grey") for s in ico_sizes]
ico_images[0].save("favicon.ico", format="ICO", sizes=ico_sizes, append_images=ico_images[1:])

print("Successfully regenerated original RED & GREY logo mark and favicon assets!")
