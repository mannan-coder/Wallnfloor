import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

page_loader_css = '''
    @keyframes wfPageFade { from { opacity: 1; visibility: visible; } to { opacity: 0; visibility: hidden; } }
    @keyframes wfPulse { 0% { transform: scale(0.95); opacity: 0.3; } 50% { transform: scale(1.05); opacity: 0.7; } 100% { transform: scale(0.95); opacity: 0.3; } }
    .wf-page-loader { position: fixed; inset: 0; background: var(--bg); z-index: 38; display: flex; align-items: center; justify-content: center; pointer-events: none; animation: wfPageFade 0.6s ease-out 0.2s forwards; }
    .wf-page-loader.wf-navigating { animation: none; opacity: 1; visibility: visible; transition: opacity 0.3s ease; }
'''

# Add CSS rules right before </style> in helmet
if 'wf-page-loader' not in content:
    content = content.replace('</style>\n</helmet>', page_loader_css + '\n</style>\n</helmet>')

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Added page-loader CSS and keyframes to wallpapers.html successfully!")
