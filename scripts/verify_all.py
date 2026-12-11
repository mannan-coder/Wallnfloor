import glob
import re

html_files = glob.glob("f:/Wallnfloor/project/*.html")

short_descs = []
long_descs = []
valid_descs = []
missing_lang = []
missing_head_body = []
blog_schema_count = 0

for f in html_files:
    fname = f.replace("\\", "/").split("/")[-1]
    if fname.startswith("google"):
        continue
    with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
        content = fp.read()
    
    if not re.search(r'<html\s+lang=["\']en["\']', content, re.IGNORECASE):
        missing_lang.append(fname)
        
    if "</head>" not in content or "<body>" not in content:
        missing_head_body.append(fname)

    if fname.startswith("blog") and ("BlogPosting" in content or "Article" in content):
        blog_schema_count += 1
        
    match = re.search(r'<meta\s+name=["\']description["\']\s+content="([^"]+)"', content, re.IGNORECASE)
    if not match:
        match = re.search(r"<meta\s+name=['\"]description['\"]\s+content='([^']+)'", content, re.IGNORECASE)
        
    if match:
        desc = match.group(1).strip()
        length = len(desc)
        if length < 100:
            short_descs.append((fname, length, desc))
        elif length > 160:
            long_descs.append((fname, length, desc))
        else:
            valid_descs.append((fname, length, desc))

print("=== VERIFICATION REPORT ===")
print(f"Total HTML Pages Checked: {len(html_files) - 1}")
print(f"Pages with <html lang='en'>: {len(html_files) - 1 - len(missing_lang)} / {len(html_files) - 1}")
print(f"Pages with valid </head> & <body> tags: {len(html_files) - 1 - len(missing_head_body)} / {len(html_files) - 1}")
print(f"Blog Pages with BlogPosting Schema: {blog_schema_count}")
print(f"Optimal Meta Descriptions (100-160 chars): {len(valid_descs)}")
print(f"Too Short (< 100 chars): {len(short_descs)}")
print(f"Too Long (> 160 chars): {len(long_descs)}")

if short_descs:
    print("\nShort descs:")
    for item in short_descs:
        print(" ", item)
if long_descs:
    print("\nLong descs:")
    for item in long_descs:
        print(" ", item)
