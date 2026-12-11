#!/usr/bin/env python3
"""
update_gtm_id.py
Updates the Google Tag Manager (GTM) container ID across all HTML files in the project.
Usage:
    python update_gtm_id.py                  # Defaults to GTM-MC8M8FPG
    python update_gtm_id.py GTM-YOURNEWID    # Updates to any new GTM ID in future
"""

import sys
import os
import glob
import re

DEFAULT_GTM_ID = "GTM-MC8M8FPG"
PROJECT_DIR = r"f:\Wallnfloor\project"

def update_gtm(filepath, target_gtm_id):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace any GTM-XXXXXXX or old GTM ID pattern
    # Pattern 1: JS snippet 'GTM-XXXXXXX' or 'GTM-...' inside gtm.js?id= or dataLayer
    # Pattern 2: Noscript snippet ns.html?id=GTM-...
    
    # Simple regex replacing all GTM-[A-Za-z0-9_-]+ with target_gtm_id
    new_content, count = re.subn(r'GTM-[A-Za-z0-9_-]+', target_gtm_id, content)

    if count > 0 and new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True, count

    return False, 0

def main():
    gtm_id = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_GTM_ID
    
    # Ensure format GTM-XXXXXX
    if not gtm_id.startswith("GTM-"):
        gtm_id = "GTM-" + gtm_id

    html_files = sorted(glob.glob(os.path.join(PROJECT_DIR, "*.html")))
    
    print("\n============================================================")
    print(f"  Google Tag Manager (GTM) Update Utility")
    print(f"  Target GTM ID: {gtm_id}")
    print("============================================================")
    
    updated_count = 0
    total_replacements = 0

    for filepath in html_files:
        filename = os.path.basename(filepath)
        updated, count = update_gtm(filepath, gtm_id)
        if updated:
            updated_count += 1
            total_replacements += count
            print(f"  [OK] {filename} ({count} instances updated)")
        else:
            print(f"  [--] {filename} (already up to date or no placeholder found)")

    print("============================================================")
    print(f"  Done! Updated {updated_count} / {len(html_files)} HTML files ({total_replacements} replacements).")
    print(f"  Future change command: python update_gtm_id.py GTM-NEWID")
    print("============================================================\n")

if __name__ == "__main__":
    main()
