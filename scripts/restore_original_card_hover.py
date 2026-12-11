import glob
import re

clean_card_hover_css = '''  /* Original Luxury Card Hover & Mobile Touch System (Neutral Gold Border + Red Title Underline) */
  .blog-post-card {
    transition: transform 0.4s cubic-bezier(0.25, 1, 0.5, 1), box-shadow 0.4s ease, border-color 0.4s ease !important;
  }

  .blog-post-card:hover,
  .blog-post-card:active,
  .blog-post-card:focus,
  .blog-post-card.touch-active {
    transform: translateY(-6px) !important;
    box-shadow: 0 16px 32px rgba(0,0,0,0.4) !important;
    border-color: rgba(212, 163, 74, 0.4) !important;
  }

  .blog-post-card:hover .blog-card-content h2 span,
  .blog-post-card:active .blog-card-content h2 span,
  .blog-post-card:focus .blog-card-content h2 span,
  .blog-post-card.touch-active .blog-card-content h2 span {
    background-size: 100% 2px !important;
  }

  .blog-post-card:hover .blog-card-img-wrapper img,
  .blog-post-card:active .blog-card-img-wrapper img,
  .blog-post-card:focus .blog-card-img-wrapper img,
  .blog-post-card.touch-active .blog-card-img-wrapper img {
    transform: scale(1.08) !important;
  }'''

def main():
    html_files = glob.glob("*.html")
    count = 0
    for filepath in html_files:
        if "print" in filepath or filepath.startswith("."):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # Remove any previous Universal Mobile Touch Animation System blocks
        content = re.sub(
            r'/\*\s*Universal Mobile Touch Animation System.*?\*/.*?(?=\n\n|\n  /\*|\n  @media|\n</style>)',
            '',
            content,
            flags=re.DOTALL
        )
        
        # Remove any lingering red card border overrides
        content = content.replace('rgba(196, 20, 27, 0.25)', 'rgba(0,0,0,0.4)')
        content = content.replace('rgba(196, 20, 27, 0.5)', 'rgba(212, 163, 74, 0.4)')

        # Inject updated clean card hover CSS before </style>
        if '</style>' in content:
            content = content.replace('</style>', f'\n{clean_card_hover_css}\n</style>', 1)

        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Restored original neutral gold card hover & clean title red underline in {count} HTML files.")

if __name__ == '__main__':
    main()
