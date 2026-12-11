#!/usr/bin/env python3
"""
fix_duplicates.py
Removes the duplicate content blocks that were accidentally injected twice.
The script injected content BEFORE the IMAGE GALLERY marker, but the same
content was also injected where the intro paragraph was placed. This removes
the second (duplicate) copy that appears just before <!-- IMAGE GALLERY -->.
"""
import os, re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    # The duplicate block starts with an intro paragraph that was injected
    # It has the pattern: intro paragraph + extra paragraphs + specs table + etc
    # duplicated just before <!-- IMAGE GALLERY -->
    # 
    # The content was injected TWICE:
    # 1. First time: After "Design Styles Available" paragraph (correct position)
    # 2. Second time: Also before IMAGE GALLERY (duplicate)
    #
    # We need to find and remove the second copy.
    # The duplicate starts after the first FAQ </details> block and ends before <!-- IMAGE GALLERY -->
    
    # Strategy: Find the second occurrence of "Technical Specifications" heading
    # and everything from just before it to just before <!-- IMAGE GALLERY -->
    
    marker = '<!-- IMAGE GALLERY -->'
    tech_specs = '<h3 style="font-family:var(--font-display); font-weight:500; font-size:1.4rem; color:var(--text-strong); margin:3rem 0 1rem;">Technical Specifications</h3>'
    
    if marker not in content:
        return False
        
    # Count occurrences of Technical Specifications heading
    specs_count = content.count(tech_specs)
    if specs_count <= 1:
        # No duplicate - but check for intro paragraph duplication
        # Find the intro paragraph that appears twice
        # Look for the pattern of <p> followed by extra_paragraphs that appear twice
        return False
    
    if specs_count == 2:
        # Find the second occurrence and remove everything from the
        # intro paragraph before it to just before IMAGE GALLERY
        
        # Find first occurrence position
        first_pos = content.index(tech_specs)
        # Find everything from after the first FAQ section's last </details>
        # to just before IMAGE GALLERY
        
        # Find second occurrence
        second_start = content.index(tech_specs, first_pos + 1)
        
        # Find the intro paragraph that starts the duplicate block
        # It's the <p> tag that appears before the second Technical Specifications
        # We need to find where the duplicate block starts
        # Look backwards from second_start to find the intro <p> tag
        
        # The duplicate block starts with an intro <p> paragraph
        # Find the newline + whitespace + <p> before the second specs heading
        search_region = content[:second_start]
        
        # Find the last </details> before the second specs heading
        # That marks the end of the first (correct) FAQ section
        last_details = search_region.rfind('</details>')
        if last_details >= 0:
            # The duplicate starts right after this </details> closing tag and its line ending
            dup_start = last_details + len('</details>')
            # Skip whitespace/newlines
            while dup_start < len(content) and content[dup_start] in '\r\n ':
                dup_start += 1
        else:
            # Fallback: start from the intro paragraph
            dup_start = second_start
            # Go back to find the <p> tag
            temp = content[:second_start].rstrip()
            last_p = temp.rfind('<p style="margin-bottom:2rem;">')
            if last_p > first_pos:
                dup_start = last_p
        
        # The duplicate ends just before <!-- IMAGE GALLERY -->
        gallery_pos = content.index(marker)
        dup_end = gallery_pos
        
        # Make sure we're not removing the original content
        if dup_start > first_pos and dup_end > dup_start:
            # Remove the duplicate block
            content = content[:dup_start] + '\n\n      ' + content[dup_end:]
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
    
    return False


def main():
    fixed = 0
    total = 0
    
    print("Fixing duplicate content blocks...")
    print("=" * 50)
    
    for fname in sorted(os.listdir(BASE_DIR)):
        if not fname.endswith('.html'):
            continue
        if fname.startswith('blog') or fname in ('index.html', 'index-print.html', 'about-us.html', 'about-us-print-1dprefs.html', 'contact-us.html', 'privacy-policy.html', 'terms-conditions.html', 'google0dedb0d477b3384b.html'):
            continue
            
        filepath = os.path.join(BASE_DIR, fname)
        total += 1
        
        try:
            if fix_file(filepath):
                print(f"  [FIXED] {fname}")
                fixed += 1
            else:
                print(f"  [OK]    {fname} (no duplicate found)")
        except Exception as e:
            print(f"  [ERR]   {fname} - {e}")
    
    print(f"\n{'='*50}")
    print(f"Fixed {fixed} of {total} files")


if __name__ == "__main__":
    main()
