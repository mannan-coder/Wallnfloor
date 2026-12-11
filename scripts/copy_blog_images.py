import os
import shutil
import glob
import re

# Source image directory
brain_dir = r"C:\Users\PC-1\.gemini\antigravity-ide\brain\da64c00a-7955-44b2-a020-e609e9e64215"

image_mappings = {
    "blog_best_interior_designer_islamabad": "assets/blog_best_interior_designer_islamabad.png",
    "blog_spc_flooring_comparison": "assets/blog_spc_flooring_comparison.png",
    "blog_custom_3d_wallpapers": "assets/blog_custom_3d_wallpapers.png",
    "blog_pvc_wpc_wall_panels": "assets/blog_pvc_wpc_wall_panels.png",
    "blog_smart_motorized_curtains": "assets/blog_smart_motorized_curtains.png",
    "blog_modern_false_ceiling": "assets/blog_modern_false_ceiling.png",
    "blog_zebra_roller_blinds": "assets/blog_zebra_roller_blinds.png",
    "blog_pu_moulding_wainscoting": "assets/blog_pu_moulding_wainscoting.png",
    "blog_apartment_renovation_dha": "assets/blog_apartment_renovation_dha.png",
    "blog_commercial_office_fitout": "assets/blog_commercial_office_fitout.png"
}

def copy_images():
    os.makedirs("assets", exist_ok=True)
    for key, target_path in image_mappings.items():
        # Find matching generated image in brain_dir
        matches = glob.glob(os.path.join(brain_dir, f"{key}_*.png"))
        if matches:
            latest_match = max(matches, key=os.path.getctime)
            shutil.copy(latest_match, target_path)
            print(f"Copied {latest_match} to {target_path}")

copy_images()
