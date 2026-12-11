import os
from PIL import Image, ImageDraw

def create_optically_balanced_mark(size=512, top_box_color="white"):
    """
    Creates the Red (bottom-left) & White/Silver (top-right) double-square logo icon.
    Optically balanced so the Red box border and White box border appear 100% identical to the human eye.
    """
    scale = 4
    canvas_size = size * scale
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    w = canvas_size
    h = canvas_size
    pad = int(canvas_size * 0.08)
    content_box = [pad, pad, w - pad, h - pad]
        
    cx = (content_box[0] + content_box[2]) / 2
    cy = (content_box[1] + content_box[3]) / 2
    box_w = (content_box[2] - content_box[0]) * 0.54
    
    # OPTICAL STROKE BALANCE:
    # Red stroke is made bolder (~26px) so it matches the visual weight of the high-luminance White stroke (~21px)
    stroke_red = int(canvas_size * 0.052)   # Bolder red stroke (~26px)
    stroke_white = int(canvas_size * 0.042) # Refined white stroke (~21px)
    
    # Colors
    red_color = (224, 35, 28, 255) # Brand Red #E0231C
    
    if top_box_color == "white":
        target_color = (255, 255, 255, 255) # Pure White #FFFFFF for header
    else:
        target_color = (203, 213, 225, 255) # Bright Silver #CBD5E1 for favicon
        
    # Equal dx and dy offset so central overlap is a PERFECT SQUARE
    off_x = box_w * 0.44
    off_y = box_w * 0.44
    
    # 1. Top-Right Square coordinates
    s_left = cx - box_w * 0.5 + off_x * 0.5
    s_top = cy - box_w * 0.5 - off_y * 0.5
    s_right = s_left + box_w
    s_bottom = s_top + box_w
    
    # 2. Bottom-Left RED Square coordinates
    r_left = cx - box_w * 0.5 - off_x * 0.5
    r_top = cy - box_w * 0.5 + off_y * 0.5
    r_right = r_left + box_w
    r_bottom = r_top + box_w
    
    # Draw Top-Right Square (White/Silver) with refined stroke_white
    draw.rectangle([s_left, s_top, s_right, s_bottom], outline=target_color, width=stroke_white)
    
    # Draw Bottom-Left RED Square with bolder stroke_red
    draw.rectangle([r_left, r_top, r_right, r_bottom], outline=red_color, width=stroke_red)
    
    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    return final_img

# Create directories
os.makedirs("assets", exist_ok=True)

# 1. Header Logo Mark: Pure White top-right box + Bolder Red bottom-left box
mark_header = create_optically_balanced_mark(size=512, top_box_color="white")
mark_header.save("assets/mark-dark.png", "PNG")
mark_header.save("assets/mark-dark.webp", "WEBP", quality=95)

# 2. Favicon Mark: Bright Silver top-right box + Bolder Red bottom-left box
mark_fav = create_optically_balanced_mark(size=512, top_box_color="silver")
mark_fav.save("assets/mark-light.png", "PNG")
mark_fav.save("assets/mark-light.webp", "WEBP", quality=95)

# 3. Multi-resolution ICO file
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
ico_images = [mark_fav.resize(s, Image.Resampling.LANCZOS) for s in ico_sizes]
ico_images[0].save("favicon.ico", format="ICO", sizes=ico_sizes, append_images=ico_images[1:])

print("Successfully generated optically balanced Red & White logo mark and favicon!")
