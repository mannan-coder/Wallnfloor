import glob
import re
import os

def main():
    html_files = glob.glob('*.html')
    count = 0
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # We need to find the desktop nav block
        nav_match = re.search(r'<nav[^>]*header-nav-desktop[^>]*>.*?</nav>', content, re.DOTALL)
        if nav_match:
            nav_block = nav_match.group(0)
            
            # Step 1: Make ALL links inactive first
            # Change color:var(--accent-gold) to color:var(--text-dim)
            nav_block = re.sub(r'color:var\(--accent-gold\);', 'color:var(--text-dim);', nav_block)
            
            # Ensure every link has style-hover="color:var(--accent-gold);"
            # If it doesn't have it, inject it.
            def ensure_hover(m):
                a_tag = m.group(0)
                if 'style-hover' not in a_tag:
                    return a_tag.replace('>', ' style-hover="color:var(--accent-gold);">', 1)
                return a_tag
            
            nav_block = re.sub(r'<a[^>]+>', ensure_hover, nav_block)
            
            # Step 2: Make the correct link active based on the filename
            filename = os.path.basename(filepath)
            
            active_href = None
            if filename.startswith('index'):
                active_href = 'index.html#top'
            elif filename.startswith('about'):
                active_href = 'about-us.html'
            elif filename.startswith('contact'):
                active_href = 'contact-us.html'
            elif filename.startswith('blog'):
                active_href = 'blog.html'
                
            if active_href:
                # Find the a tag with this href
                pattern = f'<a href="{re.escape(active_href)}"[^>]*>'
                
                def make_active(m):
                    a_tag = m.group(0)
                    a_tag = a_tag.replace('color:var(--text-dim);', 'color:var(--accent-gold);')
                    a_tag = re.sub(r'\s*style-hover="[^"]+"', '', a_tag)
                    return a_tag
                    
                nav_block = re.sub(pattern, make_active, nav_block)
                
            content = content[:nav_match.start()] + nav_block + content[nav_match.end():]
            
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Fixed active nav states in {count} files.")

if __name__ == '__main__':
    main()
