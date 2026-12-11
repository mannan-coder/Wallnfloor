import os
import re

PROJECT_DIR = r"f:\Wallnfloor\project"

WA_LINK_GENERAL = "https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20am%20interested%20in%20your%20interior%20services."
WA_LINK_SPECIFIC = "https://wa.me/923002444460?text=Hi%20Wall%20%26%20Floor%2C%20I%20would%20like%20a%20free%20quote."

def fix_placeholders_in_file(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    original = content

    # Replace unrendered WhatsApp placeholders with hardcoded functional wa.me links
    content = re.sub(
        r'href=["\']\{\{\s*waLinkGeneral\s*\}\}["\']',
        f'href="{WA_LINK_GENERAL}"',
        content
    )
    content = re.sub(
        r'href=["\']\{\{\s*waLinkSpecific\s*\}\}["\']',
        f'href="{WA_LINK_SPECIFIC}"',
        content
    )

    # Also clean up any double-brace escape variants in generated scripts or files
    content = content.replace('href="{{{{ waLinkGeneral }}}}"', f'href="{WA_LINK_GENERAL}"')
    content = content.replace('href="{{{{ waLinkSpecific }}}}"', f'href="{WA_LINK_SPECIFIC}"')

    if content != original:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    return False

def main():
    modified = 0
    total = 0
    for file in os.listdir(PROJECT_DIR):
        if file.endswith(".html"):
            total += 1
            if fix_placeholders_in_file(os.path.join(PROJECT_DIR, file)):
                modified += 1
    print(f"Fixed WhatsApp template placeholders in {modified} out of {total} HTML files.")

if __name__ == "__main__":
    main()
