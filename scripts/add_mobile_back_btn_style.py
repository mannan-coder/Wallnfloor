import glob
import re

def ensure_mobile_back_style():
    html_files = glob.glob("*.html")
    updated = 0

    css_rule = """
  @media (max-width: 640px) {
    .wf-global-back-btn {
      display: flex !important;
      top: 76px !important;
      left: 14px !important;
      width: 36px !important;
      height: 36px !important;
      background: rgba(16, 13, 11, 0.85) !important;
      border: 1px solid rgba(212, 163, 74, 0.5) !important;
      z-index: 9998 !important;
      box-shadow: 0 4px 12px rgba(0,0,0,0.4) !important;
    }
  }
</style>"""

    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        if 'wf-global-back-btn' in content and 'top: 76px !important;' not in content:
            # Replace closing </style> before </head> or </helmet> with css_rule
            new_content = content.replace("</style>", css_rule, 1)
            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                updated += 1

    print(f"Added mobile back button CSS rule to {updated} HTML files.")

if __name__ == '__main__':
    ensure_mobile_back_style()
