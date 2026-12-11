import glob
import re

def main():
    html_files = glob.glob('*.html')
    
    count = 0
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # We need to find the navigation links. From fix_corruption.py, we saw:
        # <a href="About Us.dc.html" ...>About</a> or similar
        # Since seo_optimize.py renamed things, it should now be:
        # <a href="about-us.html" ...>About</a>
        # We'll use regex to find the about link and insert the blog link after it.
        
        # For top nav (if any exist in this format)
        about_link_pattern = r'(<a href="about-us\.html"[^>]*>About</a>)'
        
        # Let's find exactly what the nav link looks like.
        # Since we might not know the exact spacing or style, let's just do a basic string insert if it's there.
        # Actually, let's just use re.sub to duplicate the About link and change it to Blog.
        def repl(match):
            about_link = match.group(1)
            blog_link = about_link.replace('about-us.html', 'blog.html').replace('>About<', '>Blog<')
            return about_link + '\n      ' + blog_link

        content = re.sub(about_link_pattern, repl, content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Added Blog nav link to {count} files.")

if __name__ == '__main__':
    main()
