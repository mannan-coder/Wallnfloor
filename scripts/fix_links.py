import glob
import re

def get_new_filename(old_name):
    # Remove #hash or query params if any temporarily
    base_name = old_name.split('#')[0].split('?')[0]
    hash_part = old_name[len(base_name):]
    
    if base_name == 'Wall & Floor Website.dc.html' or base_name == 'Wall%20&%20Floor%20Website.dc.html':
        return 'index.html' + hash_part
    if base_name == 'Wall & Floor Website-print-ailfqa.dc.html':
        return 'index-print.html' + hash_part
    
    # Remove .dc.html and URL encoding
    base = base_name.replace('.dc.html', '').replace('%20', ' ').replace('&amp;', '&').replace('&', '')
    # Convert to lowercase and replace spaces and special chars with hyphens
    clean = re.sub(r'[^a-zA-Z0-9]+', '-', base).strip('-').lower()
    return f"{clean}.html{hash_part}"

def main():
    html_files = glob.glob('*.html')
    
    count = 0
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Find all hrefs
        def replacer(match):
            old_link = match.group(1)
            if '.dc.html' in old_link:
                return 'href="' + get_new_filename(old_link) + '"'
            return match.group(0)
            
        content = re.sub(r'href="([^"]+)"', replacer, content)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f"Fixed links in {filepath}")

    print(f"Fixed links in {count} files.")

if __name__ == '__main__':
    main()
