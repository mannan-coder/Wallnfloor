import glob
import re

def fix_broken_headers():
    html_files = glob.glob("*.html")
    fixed = 0
    
    # The broken pattern is:
    #   <span ...>WALL &amp; FLOOR</span>
    # </div>                                    ← WRONG extra </div>
    #   <span ...>Home Interior</span>
    #
    # Should be:
    #   <span ...>WALL &amp; FLOOR</span>
    #   <span ...>Home Interior</span>
    
    broken_pattern = re.compile(
        r"(WALL &amp; FLOOR</span>)\s*\r?\n\s*</div>\s*\r?\n(\s*<span[^>]*>Home Interior</span>)",
        re.IGNORECASE
    )
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if broken_pattern.search(content):
            new_content = broken_pattern.sub(r'\1\n\2', content)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            fixed += 1
            print(f"FIXED broken header in: {filepath}")
    
    print(f"\nDone! Fixed broken header structure in {fixed} files.")

if __name__ == '__main__':
    fix_broken_headers()
