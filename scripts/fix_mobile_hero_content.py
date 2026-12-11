import glob
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OLD_BLOCK = """    /* --- MOBILE HERO & CONTENT VISIBILITY FIX (<= 640px) --- */
    @media (max-width: 640px) {
      .wf-reveal, .wf-reveal-child {
        opacity: 1 !important;
        transform: none !important;
        visibility: visible !important;
      }
      section.wf-reveal[style*="padding-top:140px"], 
      section.wf-reveal[style*="padding-top: 140px"],
      section[style*="padding-top:140px"],
      section[style*="padding-top: 140px"] {
        padding-top: 85px !important;
        min-height: auto !important;
        padding-bottom: 2rem !important;
      }
      .wf-global-back-btn {
        display: flex !important;
        top: 75px !important;
        left: 14px !important;
        width: 34px !important;
        height: 34px !important;
        background: rgba(16, 13, 11, 0.88) !important;
        border: 1px solid rgba(212, 163, 74, 0.6) !important;
        z-index: 10001 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4) !important;
      }
    }"""

NEW_PURE_BLOCK = """    /* --- MOBILE CONTENT VISIBILITY ONLY --- */
    @media (max-width: 640px) {
      .wf-reveal, .wf-reveal-child {
        opacity: 1 !important;
        transform: none !important;
        visibility: visible !important;
      }
    }"""

def replace_exact():
    html_files = glob.glob(os.path.join(BASE_DIR, "*.html"))
    count = 0
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        if OLD_BLOCK in content:
            content = content.replace(OLD_BLOCK, NEW_PURE_BLOCK)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    print(f"Replaced exact block in {count} HTML files.")

if __name__ == '__main__':
    replace_exact()
