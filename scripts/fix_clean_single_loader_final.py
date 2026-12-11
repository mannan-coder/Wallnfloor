import os
import re

project_dir = 'f:/Wallnfloor/project'

loader_css = '''
/* Robust auto-fading page loader */
@keyframes wfPageFadeOut {
  0% { opacity: 1; visibility: visible; }
  100% { opacity: 0; visibility: hidden; pointer-events: none; }
}
.wf-page-loader {
  position: fixed !important;
  inset: 0 !important;
  background: #100D0B !important;
  z-index: 99999 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  animation: wfPageFadeOut 0.4s ease-out 0.2s forwards !important;
  pointer-events: none !important;
}
.wf-page-loader.wf-hidden {
  opacity: 0 !important;
  visibility: hidden !important;
  pointer-events: none !important;
  display: none !important;
}
'''

loader_body_div = '''<div class="wf-page-loader" id="pageLoader"><img decoding="async" loading="eager" fetchpriority="high" alt="Wall & Floor Home Interior" src="assets/mark-dark.webp?v=10" style="width: 52px; opacity: 0.75; animation: wfPulse 1.8s infinite ease-in-out;" width="150" height="151" /></div>
  <script>
    (function() {
      function dismissLoader() {
        var el = document.getElementById('pageLoader');
        if (el) {
          el.classList.add('wf-hidden');
          el.style.display = 'none';
        }
      }
      if (document.readyState === 'complete' || document.readyState === 'interactive') {
        setTimeout(dismissLoader, 50);
      } else {
        document.addEventListener('DOMContentLoaded', function() { setTimeout(dismissLoader, 50); });
        window.addEventListener('load', dismissLoader);
      }
      setTimeout(dismissLoader, 300);
    })();
  </script>'''

html_files = [f for f in os.listdir(project_dir) if f.endswith('.html')]

for hfile in html_files:
    filepath = os.path.join(project_dir, hfile)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Replace broken loader CSS blocks
    content = re.sub(
        r'/\* Robust auto-fading page loader \*/.*?\n\}',
        '',
        content,
        flags=re.DOTALL
    )
    content = re.sub(
        r'/\* Hide all skeleton box placeholders.*?\n\}',
        '',
        content,
        flags=re.DOTALL
    )
    
    # Insert clean CSS before </style> if style tag exists
    if '</style>' in content:
        content = content.replace('</style>', loader_css + '\n</style>', 1)
    
    # 2. Clean up any existing pageLoader divs/scripts and put a fresh one right after <body>
    content = re.sub(
        r'<div class="wf-page-loader"[^>]*>.*?</div>(\s*<script>.*?</script>)?',
        '',
        content,
        flags=re.DOTALL
    )
    
    if '<body>' in content:
        content = content.replace('<body>', '<body>\n' + loader_body_div, 1)
    elif '<body ' in content:
        content = re.sub(r'(<body\s+[^>]*>)', r'\1\n' + loader_body_div, content, count=1)
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Successfully fixed loader across {len(html_files)} HTML files!")
