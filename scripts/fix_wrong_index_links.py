import glob
import os

def main():
    html_files = glob.glob('*.html')
    
    count = 0
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Replace the incorrectly generated filename with the correct one
        content = content.replace('wall-floor-website.html', 'index.html')
        content = content.replace('wall-floor-website-print-ailfqa.html', 'index-print.html')
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Fixed 'wall-floor-website.html' -> 'index.html' in {count} files.")

if __name__ == '__main__':
    main()
