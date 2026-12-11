import glob
import re

mobile_touch_css = '''  /* Mobile & Desktop Touch / Hover Feedback System */
  .header-nav-desktop a {
    font-size: 0.85rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-weight: 500;
    color: var(--text-dim) !important;
    white-space: nowrap;
    flex: none;
    text-decoration: none !important;
    position: relative;
    padding-block: 0.25rem;
    transition: color 0.25s ease, transform 0.25s ease;
    -webkit-tap-highlight-color: transparent;
  }
  .header-nav-desktop a:hover,
  .header-nav-desktop a:focus,
  .header-nav-desktop a:active {
    color: #FFFFFF !important;
    transform: translateY(-1px);
  }
  .header-nav-desktop a::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    width: 100%;
    height: 2px;
    background: #C4141B;
    transform: scaleX(0);
    transform-origin: right;
    transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .header-nav-desktop a:hover::after,
  .header-nav-desktop a:focus::after,
  .header-nav-desktop a:active::after {
    transform: scaleX(1);
    transform-origin: left;
  }

  /* Mobile Touch Tap Feedback */
  a:active, button:active, .wf-btn:active {
    opacity: 0.88;
    transform: scale(0.97);
    transition: transform 0.12s ease, opacity 0.12s ease;
  }
'''

def main():
    html_files = glob.glob("*.html")
    count = 0
    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Strip older desktop hover CSS block
        content = re.sub(
            r'/\*\s*Desktop Header Nav Hover Animation.*?\*/\s*\.header-nav-desktop\s+a.*?(?=\n\n|\n  /\*|\n  @media|\n</style>)',
            '',
            content,
            flags=re.DOTALL
        )
        
        # Inject updated mobile touch & hover CSS before </style>
        if '</style>' in content:
            content = content.replace('</style>', f'\n{mobile_touch_css}\n</style>', 1)

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Added mobile touch active feedback and hover states in {count} HTML files.")

if __name__ == '__main__':
    main()
