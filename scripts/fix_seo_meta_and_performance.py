import os
import re
import struct

PROJECT_DIR = r"f:\Wallnfloor\project"

def get_image_size(file_path):
    try:
        with open(file_path, 'rb') as f:
            head = f.read(24)
            if len(head) != 24: return None
            if head[:8] == b'\x89PNG\r\n\x1a\n':
                check = struct.unpack('>i', head[4:8])[0]
                if check != 0x0d0a1a0a: return None
                return struct.unpack('>ii', head[16:24])
            if head[:6] in (b'GIF87a', b'GIF89a'):
                return struct.unpack('<HH', head[6:10])
            if head[:2] == b'\xff\xd8':
                f.seek(0)
                size = 2
                ftype = 0
                while not 0xc0 <= ftype <= 0xcf or ftype in [0xc4, 0xc8, 0xcc]:
                    f.seek(size, 1)
                    byte = f.read(1)
                    while ord(byte) == 0xff:
                        byte = f.read(1)
                    ftype = ord(byte)
                    size = struct.unpack('>H', f.read(2))[0] - 2
                f.seek(1, 1)
                height, width = struct.unpack('>HH', f.read(4))
                return width, height
            if head[0:4] == b'RIFF' and head[8:12] == b'WEBP':
                if head[12:16] == b'VP8 ':
                    f.seek(26)
                    width, height = struct.unpack('<HH', f.read(4))
                    return width & 0x3fff, height & 0x3fff
                elif head[12:16] == b'VP8X':
                    f.seek(24)
                    w1, w2, w3, h1, h2, h3 = struct.unpack('<BBBBBB', f.read(6))
                    width = (w1 | (w2 << 8) | (w3 << 16)) + 1
                    height = (h1 | (h2 << 8) | (h3 << 16)) + 1
                    return width, height
                elif head[12:16] == b'VP8L':
                    f.seek(21)
                    b0, b1, b2, b3 = struct.unpack('<BBBB', f.read(4))
                    width = 1 + (((b1 & 0x3F) << 8) | b0)
                    height = 1 + (((b3 & 0xF) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
                    return width, height
    except Exception:
        pass
    return None

def process_img_tags(content):
    def replacer(match):
        img_tag = match.group(0)
        if ' width=' in img_tag or ' height=' in img_tag:
            return img_tag
        
        src_match = re.search(r'(?:data-src|src)=["\']([^"\']+)["\']', img_tag)
        if not src_match:
            return img_tag
        
        src_url = src_match.group(1)
        if src_url.startswith('assets/'):
            img_path = os.path.join(PROJECT_DIR, src_url.replace('/', os.sep))
            if os.path.exists(img_path):
                size = get_image_size(img_path)
                if size:
                    w, h = size
                    if img_tag.endswith('/>'):
                        return img_tag[:-2] + f' width="{w}" height="{h}" />'
                    else:
                        return img_tag[:-1] + f' width="{w}" height="{h}">'
        return img_tag
    return re.sub(r'<img\s+[^>]+>', replacer, content)

def fix_html_file(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    original_content = content
    content = content.replace('interior design,."', 'interior design services."')
    content = content.replace(',."', '."')

    content = re.sub(r'<script\s+src=["\']\./support\.js["\'](?!\s*defer)\s*></script>', '<script src="./support.js" defer></script>', content)
    content = re.sub(r'<script\s+src=["\']support\.js["\'](?!\s*defer)\s*></script>', '<script src="support.js" defer></script>', content)
    content = re.sub(r'<script\s+src=["\']gtm-config\.js["\'](?!\s*defer)\s*></script>', '<script src="gtm-config.js" defer></script>', content)

    if "https://www.googletagmanager.com" not in content and "<head>" in content:
        content = content.replace("<head>", "<head>\n" + '<link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>\n', 1)

    content = process_img_tags(content)

    def css_replacer(match):
        css_url = match.group(1)
        if 'media="print"' in match.group(0): return match.group(0)
        return f'<link rel="stylesheet" href="{css_url}" media="print" onload="this.media=\'all\'">'

    content = re.sub(
        r'<link\s+rel=["\']stylesheet["\']\s+href=["\'](_ds/[^"\']+/tokens/(?:fonts|typography|spacing|colors)\.css)["\']\s*>',
        css_replacer,
        content
    )

    # 6. Fix Image Aspect Ratios (height: auto) when explicit attributes are added
    content = content.replace(
        'img, video { display: block; max-width: 100%; }',
        'img, video { display: block; max-width: 100%; height: auto; }'
    )

    if content != original_content:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    return False

def main():
    modified_count = 0
    total_count = 0
    for file in os.listdir(PROJECT_DIR):
        if file.endswith(".html"):
            total_count += 1
            full_path = os.path.join(PROJECT_DIR, file)
            if fix_html_file(full_path):
                modified_count += 1
    print(f"Done! Checked {total_count} HTML files. Modified {modified_count} files with performance & SEO fixes.")

if __name__ == "__main__":
    main()
