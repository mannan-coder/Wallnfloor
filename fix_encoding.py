import os
import glob

replacements = {
    'â€¢': '•',
    'Â©': '©',
    'â€”': '—',
    'â€“': '–',
    'â€™': '’',
    'â€œ': '“',
    'â€': '”',
    'â€': '”' # A variant often seen
}

def fix_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        modified = False
        for bad, good in replacements.items():
            if bad in content:
                content = content.replace(bad, good)
                modified = True
                
        if modified:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Fixed: {filepath}")
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

if __name__ == '__main__':
    html_files = glob.glob('*.html')
    for file in html_files:
        fix_file(file)
    print("Done formatting.")
