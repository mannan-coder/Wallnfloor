import glob
import os

def main():
    html_files = glob.glob('*.html')
    count = 0
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # We need to replace the style attributes of the back button
        if 'class="wf-global-back-btn"' in content:
            # Replace bottom:20px; left:20px; with top:82px; left:74px;
            content = content.replace('bottom:20px; left:20px;', 'top:82px; left:74px;')
            # Replace width:54px; height:54px; with width:40px; height:40px;
            content = content.replace('width:54px; height:54px;', 'width:40px; height:40px;')
            # Replace SVG size width="26" height="26" with width="18" height="18"
            # specifically within the back button context
            # A simple way: find the block and replace
            start = content.find('class="wf-global-back-btn"')
            end = content.find('</a>', start)
            if start != -1 and end != -1:
                block = content[start:end]
                new_block = block.replace('width="26" height="26"', 'width="18" height="18"')
                content = content[:start] + new_block + content[end:]
                
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Updated back button position and size in {count} files.")

if __name__ == '__main__':
    main()
