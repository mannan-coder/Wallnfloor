import os
import glob
import re

directory = r"f:\Wallnfloor\project"
files = glob.glob(os.path.join(directory, "*.dc.html"))

count = 0
for filepath in files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # regex to find styles.css or styles.css?v=X and replace it with styles.css?v=6
    new_content = re.sub(r'styles\.css(?:\?v=\d+)?', 'styles.css?v=6', content)
    
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        count += 1

print(f"Cache-busted styles.css in {count} files.")
