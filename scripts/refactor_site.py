import glob
import os
import re
import shutil
from collections import defaultdict

PROJECT_DIR = "f:/Wallnfloor/project"
SCRIPTS_DIR = os.path.join(PROJECT_DIR, "scripts")

def organize_python_scripts():
    """Move all helper .py files into scripts/ folder to clean project root."""
    if not os.path.exists(SCRIPTS_DIR):
        os.makedirs(SCRIPTS_DIR)
        
    py_files = glob.glob(os.path.join(PROJECT_DIR, "*.py"))
    moved_count = 0
    for py_file in py_files:
        filename = os.path.basename(py_file)
        target_path = os.path.join(SCRIPTS_DIR, filename)
        try:
            shutil.move(py_file, target_path)
            moved_count += 1
        except Exception as e:
            print(f"Could not move {filename}: {e}")
    print(f"[Workspace Cleanup] Moved {moved_count} .py scripts to scripts/ directory.")

def optimize_meta_description(filename, desc):
    """Trim or refine meta descriptions for optimal SERP display."""
    if filename == "about-us.html":
        return "Discover Wall & Floor Home Interior Pakistan. 10+ years of excellence in 3D wallpapers, wall panels, flooring & turnkey interior execution in Rawalpindi & Islamabad."
    
    if len(desc) <= 160:
        return desc
        
    # Smart trim for blog posts over 160 characters
    # Replace common tail boilerplates
    replacements = [
        (" Get your free consultation and detailed quote today!", " Get a free consultation & quote today!"),
        (" Get your free consultation and quote today!", " Get a free quote today!"),
        (" See designs, prices and book a free consultation today!", " Book your free consultation today!"),
        (" Free consultation in Islamabad and Rawalpindi!", " Book free consultation in Islamabad!"),
        (" Book free site visit today!", " Book your free site visit!"),
        (" Get quote!", " Get a free quote!"),
        (" Get free quote now!", " Get a free quote!"),
        (" Book consultation today!", " Book free consultation!"),
        (" Get your free quote today!", " Get a free quote!"),
        (" Get your free BOQ and site visit today!", " Get your free BOQ today!"),
    ]
    
    new_desc = desc
    for old_txt, new_txt in replacements:
        if old_txt in new_desc:
            new_desc = new_desc.replace(old_txt, new_txt)
            if len(new_desc) <= 158:
                return new_desc
                
    # If still > 158, trim at sentence or last word boundary before 155
    trimmed = new_desc[:155].rsplit(' ', 1)[0]
    if not trimmed.endswith(('.', '!', '?')):
        trimmed += '.'
    return trimmed

def build_blog_schema(title, desc, filename):
    """Generate Schema.org BlogPosting JSON-LD."""
    clean_title = title.replace('"', '\\"') if title else "Blog Article"
    clean_desc = desc.replace('"', '\\"') if desc else ""
    return f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "{clean_title}",
  "description": "{clean_desc}",
  "url": "https://www.wallnfloor.com/{filename}",
  "image": "https://www.wallnfloor.com/assets/mark-dark.png",
  "author": {{
    "@type": "Organization",
    "name": "Wall & Floor Home Interior",
    "url": "https://www.wallnfloor.com"
  }},
  "publisher": {{
    "@type": "Organization",
    "name": "Wall & Floor Home Interior",
    "logo": {{
      "@type": "ImageObject",
      "url": "https://www.wallnfloor.com/assets/mark-dark.png"
    }}
  }},
  "mainEntityOfPage": {{
    "@type": "WebPage",
    "@id": "https://www.wallnfloor.com/{filename}"
  }}
}}
</script>"""

def refactor_html_files():
    html_files = glob.glob(os.path.join(PROJECT_DIR, "*.html"))
    updated_files = 0
    
    for filepath in html_files:
        filename = os.path.basename(filepath)
        if filename.startswith("google"):
            continue
            
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        original_content = content
        
        # 1. HTML Lang Attribute
        content = re.sub(r'<!DOCTYPE html>\s*<html>', '<!DOCTYPE html>\n<html lang="en">', content, flags=re.IGNORECASE)
        content = re.sub(r'^<html>', '<html lang="en">', content, flags=re.IGNORECASE | re.MULTILINE)
        if not re.search(r'<html\s+lang=["\']en["\']', content, re.IGNORECASE):
            content = re.sub(r'<html([^>]*)>', r'<html\1 lang="en">', content, count=1, flags=re.IGNORECASE)
            
        # 2. Fix missing </head> and <body>
        has_head_open = bool(re.search(r'<head>', content, re.IGNORECASE))
        has_head_close = bool(re.search(r'</head>', content, re.IGNORECASE))
        has_body_open = bool(re.search(r'<body[^>]*>', content, re.IGNORECASE))
        
        if has_head_open and not has_head_close:
            # We need to find where <head> section logically ends and insert </head>\n<body>
            # Usually after <style>...</style> block or after scripts/meta in head
            style_matches = list(re.finditer(r'</style>', content, re.IGNORECASE))
            if style_matches:
                last_style_end = style_matches[-1].end()
                content = content[:last_style_end] + "\n</head>\n<body>\n" + content[last_style_end:]
            else:
                # Insert before first element tag after head
                meta_matches = list(re.finditer(r'</script>|<meta[^>]*>|<link[^>]*>', content, re.IGNORECASE))
                if meta_matches:
                    last_meta_end = meta_matches[-1].end()
                    content = content[:last_meta_end] + "\n</head>\n<body>\n" + content[last_meta_end:]

        # 3. Meta Description Optimization & Extraction
        match_desc = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']', content, re.IGNORECASE)
        current_desc = match_desc.group(1) if match_desc else ""
        
        if current_desc:
            optimized_desc = optimize_meta_description(filename, current_desc)
            if optimized_desc != current_desc:
                content = content.replace(f'content="{current_desc}"', f'content="{optimized_desc}"')
                content = content.replace(f"content='{current_desc}'", f"content='{optimized_desc}'")
                current_desc = optimized_desc
                
        # Extract title tag for schema
        match_title = re.search(r'<title>(.*?)</title>', content, re.IGNORECASE | re.DOTALL)
        page_title = match_title.group(1).strip() if match_title else ""
        
        # 4. Inject Blog Schema for blog files
        if filename.startswith("blog"):
            if "BlogPosting" not in content and "Article" not in content:
                schema_code = build_blog_schema(page_title, current_desc, filename)
                if "</head>" in content:
                    content = content.replace("</head>", f"{schema_code}\n</head>", 1)
                elif "<body>" in content:
                    content = content.replace("<body>", f"{schema_code}\n<body>", 1)

        # 5. Remove excessive empty lines (more than 2 consecutive blank lines)
        content = re.sub(r'\n{4,}', '\n\n\n', content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            updated_files += 1
            
    print(f"[HTML Refactoring] Updated and optimized {updated_files} HTML files.")

if __name__ == '__main__':
    refactor_html_files()
    organize_python_scripts()
