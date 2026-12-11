import glob
import re

css_hover_rule = '''  /* Desktop Header Nav Hover Animation (Signature Brand Red Underline) */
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
  }
  .header-nav-desktop a:hover {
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
  .header-nav-desktop a:hover::after {
    transform: scaleX(1);
    transform-origin: left;
  }'''

clean_nav_html = '''<nav style="display:flex; align-items:center; gap:1.6rem; flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; justify-self:center;" class="header-nav-desktop">
        <a href="index.html">Home</a>
        <a href="about-us.html">About</a>
        <a href="contact-us.html">Contact Us</a>
        <a href="blog.html">Blog</a>
      </nav>'''

def main():
    html_files = glob.glob("*.html")
    count = 0
    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Replace existing .header-nav-desktop a rules
        content = re.sub(
            r'/\*\s*Desktop Header Nav Hover Animation.*?\*/\s*\.header-nav-desktop\s+a.*?(?=\n\n|\n  /\*|\n  @media|\n</style>)',
            '',
            content,
            flags=re.DOTALL
        )
        
        # Inject brand red hover rule before </style>
        if '</style>' in content:
            content = content.replace('</style>', f'\n{css_hover_rule}\n</style>', 1)

        # Clean desktop nav HTML
        content = re.sub(
            r'<nav[^>]*class="header-nav-desktop"[^>]*>.*?</nav>',
            clean_nav_html,
            content,
            flags=re.DOTALL | re.IGNORECASE
        )

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Updated header nav hover animation to Brand Red (#C4141B) in {count} HTML files.")

if __name__ == '__main__':
    main()
