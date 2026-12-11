import glob
import re

helmet_block = '''<helmet>
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/fonts.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/colors.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/spacing.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/borders.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/typography.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/tokens/utilities.css">
  <link rel="stylesheet" href="_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/styles.css?v=9">
</helmet>'''

new_blog_files = [
    "blog-best-interior-designer-islamabad-rawalpindi.html",
    "blog-spc-vs-laminate-vs-vinyl-flooring.html",
    "blog-customized-3d-wallpapers-living-room-bedroom.html",
    "blog-pvc-wpc-ps-fluted-wall-panel-cost-guide.html",
    "blog-smart-motorized-curtains-home-automation.html",
    "blog-modern-false-ceiling-led-cove-lighting.html",
    "blog-zebra-roller-motorized-office-blinds.html",
    "blog-pu-moulding-classic-wall-frames-wainscoting.html",
    "blog-apartment-renovation-dha-bahria-islamabad.html",
    "blog-commercial-office-interior-fitouts.html"
]

def fix_helmets():
    count = 0
    for filename in new_blog_files:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if '<helmet>' not in content:
                content = content.replace('<x-dc>', f'<x-dc>\n\n{helmet_block}')
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                count += 1
    print(f"Injected <helmet> design system links into {count} new blog post files.")

if __name__ == '__main__':
    import os
    fix_helmets()
