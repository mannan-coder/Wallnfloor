import os
import re
import struct

PROJECT_DIR = r"f:\Wallnfloor\project"

def get_image_size(file_path):
    try:
        with open(file_path, 'rb') as f:
            head = f.read(32)
            if len(head) < 24: return None
            # PNG
            if head[:8] == b'\x89PNG\r\n\x1a\n':
                check = struct.unpack('>i', head[4:8])[0]
                if check != 0x0d0a1a0a: return None
                return struct.unpack('>ii', head[16:24])
            # GIF
            if head[:6] in (b'GIF87a', b'GIF89a'):
                return struct.unpack('<HH', head[6:10])
            # JPEG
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
            # WEBP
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

def process_scripts(content):
    # Defer Lucide script
    content = re.sub(
        r'<script\s+src=["\'](https://unpkg\.com/lucide@[^"\']+)["\'](?!\s*defer)\s*></script>',
        r'<script src="\1" defer></script>',
        content
    )
    # Defer gtm-config.js
    content = re.sub(
        r'<script\s+src=["\']gtm-config\.js["\'](?!\s*defer)\s*></script>',
        r'<script src="gtm-config.js" defer></script>',
        content
    )
    # Defer support.js
    content = re.sub(
        r'<script\s+src=["\'](?:\./)?support\.js(?:\?v=\d+)?["\'](?!\s*defer)\s*></script>',
        r'<script src="./support.js?v=2" defer></script>',
        content
    )
    return content

def process_preconnects(content):
    preconnects = [
        '<link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>',
        '<link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>',
        '<link rel="preconnect" href="https://unpkg.com" crossorigin>'
    ]
    if '<head>' in content:
        for pc in preconnects:
            domain = re.search(r'href=["\']([^"\']+)["\']', pc).group(1)
            if domain not in content:
                content = content.replace('<head>', '<head>\n' + pc, 1)
    return content

def process_images(content):
    img_counter = [0]
    
    def img_replacer(match):
        img_tag = match.group(0)
        img_counter[0] += 1
        is_first_image = (img_counter[0] == 1)

        # Handle loading / decoding / fetchpriority
        if is_first_image:
            if 'fetchpriority=' not in img_tag:
                if img_tag.endswith('/>'):
                    img_tag = img_tag[:-2] + ' fetchpriority="high" loading="eager" />'
                else:
                    img_tag = img_tag[:-1] + ' fetchpriority="high" loading="eager">'
        else:
            if 'loading=' not in img_tag:
                if img_tag.endswith('/>'):
                    img_tag = img_tag[:-2] + ' loading="lazy" decoding="async" />'
                else:
                    img_tag = img_tag[:-1] + ' loading="lazy" decoding="async">'

        # Handle width and height injection if missing
        if ' width=' not in img_tag or ' height=' not in img_tag:
            src_match = re.search(r'(?:data-src|src)=["\']([^"\']+)["\']', img_tag)
            if src_match:
                src_url = src_match.group(1)
                if src_url.startswith('assets/'):
                    img_path = os.path.join(PROJECT_DIR, src_url.replace('/', os.sep))
                    if os.path.exists(img_path):
                        size = get_image_size(img_path)
                        if size:
                            w, h = size
                            if img_tag.endswith('/>'):
                                img_tag = img_tag[:-2] + f' width="{w}" height="{h}" />'
                            else:
                                img_tag = img_tag[:-1] + f' width="{w}" height="{h}">'

        return img_tag

    return re.sub(r'<img\s+[^>]+>', img_replacer, content)

def process_videos_and_audio(content):
    def video_replacer(match):
        v_tag = match.group(0)
        if 'preload=' not in v_tag:
            if v_tag.endswith('/>'):
                return v_tag[:-2] + ' preload="metadata" />'
            else:
                return v_tag[:-1] + ' preload="metadata">'
        return v_tag
    content = re.sub(r'<video\s+[^>]+>', video_replacer, content)

    content = re.sub(r'<audio\s+([^>]*?)preload=["\'](?:auto|metadata)["\']', r'<audio \1preload="none"', content)
    return content

def optimize_file(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    original = content
    content = process_scripts(content)
    content = process_preconnects(content)
    content = process_images(content)
    content = process_videos_and_audio(content)

    if content != original:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    return False

def main():
    modified = 0
    total = 0
    for fname in os.listdir(PROJECT_DIR):
        if fname.endswith(".html"):
            total += 1
            if optimize_file(os.path.join(PROJECT_DIR, fname)):
                modified += 1
    print(f"Completed! Total HTML files: {total}. Optimized: {modified} files.")

if __name__ == "__main__":
    main()
