import glob
import re

def main():
    html_files = glob.glob('*.html')
    
    count = 0
    pattern = r'(<a href="blog.html"[^>]*>Blog</a>)(\s*)(<a href="contact-us.html"[^>]*>Contact[^<]*</a>)'
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Swap Blog and Contact
        content = re.sub(pattern, r'\3\2\1', content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Swapped Blog and Contact in {count} files.")

if __name__ == '__main__':
    main()
