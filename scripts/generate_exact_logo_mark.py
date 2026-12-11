import os
from PIL import Image, ImageDraw

def create_exact_red_white_mark(size=512, is_favicon=False):
    """
    Creates the exact Red (bottom-left) & White (top-right) double-square logo icon.
    - 100% IDENTICAL to website header logo mark.
    - If is_favicon=True: optimized padding & crisp stroke for tiny 16x16 and 32x32 tab icons.
    """
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    w = canvas_size
    h = canvas_size
    
    if is_favicon:
        pad = int(canvas_size * 0.04) # tighter padding for browser tab clarity
    else:
        pad = int(canvas_size * 0.08)
        
    content_box = [pad, pad, w - pad, h - pad]
        
    cx = (content_box[0] + content_box[2]) / 2
    cy = (content_box[1] + content_box[3]) / 2
    box_w = (content_box[2] - content_box[0]) * 0.54
    
    # Crisp stroke width calculation
    if is_favicon:
        stroke_w = int(canvas_size * 0.065) # bolder lines for tiny tab icons
    else:
        stroke_w = int(canvas_size * 0.050)
    
    # Colors
    red_color = (224, 35, 28, 255)         # Brand Red #E0231C
    white_color = (255, 255, 255, 255)     # Solid Pure White #FFFFFF
    edge_shadow = (15, 12, 10, 180)        # Dark edge contrast for white box visibility
    
    # Equal dx and dy offset so central overlap is a PERFECT SQUARE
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
    
    # Draw dark edge contour for white box (so white box is sharp on white backgrounds)
    shadow_offset = max(2, int(canvas_size * 0.008))
    draw.rectangle(
        [w_left - shadow_offset, w_top - shadow_offset, w_right + shadow_offset, w_bottom + shadow_offset],
        outline=edge_shadow,
        width=stroke_w + shadow_offset * 2
    )
    
    # Draw Top-Right Pure WHITE Square (100% IDENTICAL dimension & stroke_w to Red box)
    draw.rectangle([w_left, w_top, w_right, w_bottom], outline=white_color, width=stroke_w)
    
    # Draw Bottom-Left RED Square (100% IDENTICAL dimension & stroke_w to White box)
    draw.rectangle([r_left, r_top, r_right, r_bottom], outline=red_color, width=stroke_w)
    
    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    return final_img

# Create directories
os.makedirs("assets", exist_ok=True)

# 1. High-Res Transparent PNG & WEBP for Header
mark_nav = create_exact_red_white_mark(size=512, is_favicon=False)
mark_nav.save("assets/mark-dark.png", "PNG")
mark_nav.save("assets/mark-dark.webp", "WEBP", quality=95)
mark_nav.save("assets/mark-light.png", "PNG")
mark_nav.save("assets/mark-light.webp", "WEBP", quality=95)

# 2. Multi-resolution ICO file generated from high-res master for maximum sharpness in browser tab
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
master_fav = create_exact_red_white_mark(size=512, is_favicon=True)
ico_images = [master_fav.resize(s, Image.Resampling.LANCZOS) for s in ico_sizes]
ico_images[0].save("favicon.ico", format="ICO", sizes=ico_sizes, append_images=ico_images[1:])

print("Successfully generated high-precision matching favicon.ico and logo assets!")
