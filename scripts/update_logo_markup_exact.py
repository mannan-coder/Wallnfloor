import glob
import re

def update_logo_html_wrapper():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files to update logo subtitle wrapper markup.")
    
    new_logo_markup = '''<a href="index.html" class="wf-logo" aria-label="Wall & Floor home">
        <img decoding="async" loading="eager" fetchpriority="high" src="assets/mark-dark.webp" alt="Wall & Floor Logo" width="150" height="151" />
        <span class="wf-logo-text">
          <span class="wf-logo-title">WALL <span class="wf-amp">&amp;</span> FLOOR</span>
          <span class="wf-logo-sub"><span class="wf-logo-sub-text">Home <span class="wf-red-text">Interior</span></span></span>
        </span>
      </a>'''

    count = 0
    pattern = re.compile(
        r'<a\s+href="index\.html"\s+class="wf-logo"[^>]*>.*?</a>',
        re.DOTALL
    )
    
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # Replace header logo markup with grouped subtitle wrapper
        content = pattern.sub(new_logo_markup, content)
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully updated logo markup with clean subtitle wrapper in {count} HTML files!")

if __name__ == "__main__":
    update_logo_html_wrapper()
