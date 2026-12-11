import os
from PIL import Image, ImageDraw

def create_google_proof_favicon(size=512, bg_type="badge"):
    """
    Creates a Google Search-proof favicon icon.
    bg_type: 'badge' (dark obsidian rounded badge - BEST for Google Search visibility),
             'contrast_outline' (transparent with dark charcoal outline around white box).
    """
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    w = canvas_size
    h = canvas_size
    pad = int(canvas_size * 0.06)
    
    if bg_type == "badge":
        # Dark Obsidian Rounded Badge (#14110F) with crisp Slate border
        # This guarantees 100% visibility on Google Search's white background!
        radius = int(canvas_size * 0.22)
        
        # Subtle slate outer border
        border_pad = pad - int(canvas_size * 0.01)
        draw.rounded_rectangle(
            [border_pad, border_pad, w - border_pad, h - border_pad],
            radius=radius + 4,
            fill=(51, 65, 85, 255) # Slate 700
        )
        
        # Dark Obsidian background badge
        draw.rounded_rectangle(
            [pad, pad, w - pad, h - pad],
            radius=radius,
            fill=(20, 17, 15, 255) # #14110F obsidian dark
        )
        content_box = [pad + int(canvas_size * 0.08), pad + int(canvas_size * 0.08), 
                       w - pad - int(canvas_size * 0.08), h - pad - int(canvas_size * 0.08)]
    else:
        content_box = [pad, pad, w - pad, h - pad]
        
    cx = (content_box[0] + content_box[2]) / 2
    cy = (content_box[1] + content_box[3]) / 2
    box_w = (content_box[2] - content_box[0]) * 0.54
    
    stroke_w = int(canvas_size * 0.052)
    
    # Colors
    red_color = (224, 35, 28, 255)          # Brand Red #E0231C
    white_color = (255, 255, 255, 255)      # Pure White #FFFFFF
    dark_contrast = (30, 41, 59, 255)       # Dark Slate #1E293B for outline contrast on white
    
    # Offsets
    off_x = box_w * 0.44
    off_y = box_w * 0.44
    
    # 1. Top-Right WHITE Square coordinates
    w_left = cx - box_w * 0.5 + off_x * 0.5
    w_top = cy - box_w * 0.5 - off_y * 0.5
    w_right = w_left + box_w
    w_bottom = w_top + box_w
    
    # 2. Bottom-Left RED Square coordinates
    r_left = cx - box_w * 0.5 - off_x * 0.5
    r_top = cy - box_w * 0.5 + off_y * 0.5
    r_right = r_left + box_w
    r_bottom = r_top + box_w
    
    if bg_type != "badge":
        # Draw Dark Charcoal Outer Line around White box (so it shows on white bg)
        c_offset = int(canvas_size * 0.01)
        draw.rectangle(
            [w_left - c_offset, w_top - c_offset, w_right + c_offset, w_bottom + c_offset],
            outline=dark_contrast,
            width=stroke_w + c_offset * 2
        )
        
    # Draw Top-Right Pure WHITE Square
    draw.rectangle([w_left, w_top, w_right, w_bottom], outline=white_color, width=stroke_w)
    
    # Draw Bottom-Left RED Square
    draw.rectangle([r_left, r_top, r_right, r_bottom], outline=red_color, width=stroke_w)
    
    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    return final_img

# Create directories
os.makedirs("assets", exist_ok=True)

# 1. Generate Badge Favicon (Dark card backdrop - GUARANTEED visibility in Google Search white circle)
fav_badge = create_google_proof_favicon(size=512, bg_type="badge")
fav_badge.save("assets/mark-light.webp", "WEBP", quality=95)
fav_badge.save("assets/mark-light.png", "PNG")

# 2. Multi-size ICO with badge for Google Search & browser tab
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
ico_images = [fav_badge.resize(s, Image.Resampling.LANCZOS) for s in ico_sizes]
ico_images[0].save("favicon.ico", format="ICO", sizes=ico_sizes, append_images=ico_images[1:])

# 3. Transparent version with dark contrast outline for header
fav_contrast = create_google_proof_favicon(size=512, bg_type="contrast_outline")
fav_contrast.save("assets/mark-dark.webp", "WEBP", quality=95)
fav_contrast.save("assets/mark-dark.png", "PNG")

print("Successfully generated Google Search-proof favicon and logo assets!")
