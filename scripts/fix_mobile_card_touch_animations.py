import glob
import re

mobile_card_animation_css = '''  /* Universal Blog Card & Interactive Element Mobile Touch Animations */
  .blog-post-card:hover .blog-card-content h2 span,
  .blog-post-card:active .blog-card-content h2 span,
  .blog-post-card:focus .blog-card-content h2 span,
  .blog-post-card:focus-within .blog-card-content h2 span {
    background-size: 100% 2px !important;
  }

  .blog-post-card:hover .blog-card-img-wrapper img,
  .blog-post-card:active .blog-card-img-wrapper img,
  .blog-post-card:focus .blog-card-img-wrapper img {
    transform: scale(1.08) !important;
  }

  .blog-post-card:hover,
  .blog-post-card:active,
  .blog-post-card:focus {
    transform: translateY(-4px) !important;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4) !important;
    border-color: rgba(212, 163, 74, 0.4) !important;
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
        
        # Inject mobile card animation CSS before </style>
        if '</style>' in content:
            content = content.replace('</style>', f'\n{mobile_card_animation_css}\n</style>', 1)

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Activated red line and zoom touch animations for mobile in {count} HTML files.")

if __name__ == '__main__':
    main()
