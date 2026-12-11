import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace <div style="{{ drawerStyle }}"> with <div class="wf-mobile-drawer" style="{{ drawerStyle }}">
content = content.replace('<div style="{{ drawerStyle }}">', '<div class="wf-mobile-drawer" style="{{ drawerStyle }}">')

drawer_css = '''
.wf-mobile-drawer {
  position: fixed !important;
  inset: 0 !important;
  z-index: 100 !important;
  background: rgba(16,13,11,0.97) !important;
  backdrop-filter: blur(8px) !important;
  -webkit-backdrop-filter: blur(8px) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  overflow-y: auto !important;
  opacity: 0 !important;
  transform: translateX(100%) !important;
  pointer-events: none !important;
  transition: opacity 0.28s ease, transform 0.28s ease !important;
}
'''

# Add CSS right before </style> in helmet
if '.wf-mobile-drawer' not in content:
    content = content.replace('</style>\n</helmet>', drawer_css + '\n</style>\n</helmet>')

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Added .wf-mobile-drawer class and CSS to wallpapers.html successfully!")
