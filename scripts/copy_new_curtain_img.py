import shutil
import os

src = r"C:\Users\PC-1\.gemini\antigravity-ide\brain\da64c00a-7955-44b2-a020-e609e9e64215\blog_smart_motorized_curtains_luxury_1784821219457.png"
dst = r"f:\Wallnfloor\project\assets\blog_smart_motorized_curtains.png"

shutil.copy2(src, dst)
print(f"Successfully copied new photorealistic image to {dst}")
