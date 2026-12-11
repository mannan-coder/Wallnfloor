import glob
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fix_all_reveal_classes():
    html_files = glob.glob(os.path.join(BASE_DIR, "*.html"))
    modified_count = 0

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        new_content = content
        
        # Replace opacity: 0 with opacity: 1 for wf-reveal and wf-reveal-child
        new_content = new_content.replace(".wf-reveal { opacity: 0;", ".wf-reveal { opacity: 1;")
        new_content = new_content.replace(".wf-reveal-child { opacity: 0;", ".wf-reveal-child { opacity: 1;")
        
        # Also handle any variation with spaces
        new_content = new_content.replace(".wf-reveal{opacity:0;", ".wf-reveal{opacity:1;")
        new_content = new_content.replace(".wf-reveal-child{opacity:0;", ".wf-reveal-child{opacity:1;")

        if new_content != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            modified_count += 1

    print(f"Fixed opacity: 0 in {modified_count} HTML files across all categories!")

if __name__ == '__main__':
    fix_all_reveal_classes()
