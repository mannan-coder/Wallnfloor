import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

back_button_html = '''
<!-- Global Back Button -->
<a href="index.html" aria-label="Go back to home" class="wf-global-back-btn" style="position:fixed; top:90px; left:24px; z-index:10001; width:42px; height:42px; border-radius:50%; background:#120E0B; border:1.5px solid #D4A34A; color:#D4A34A; display:flex; align-items:center; justify-content:center; text-decoration:none; backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px); box-shadow:0 4px 16px rgba(0,0,0,0.6), 0 0 12px rgba(212,163,74,0.25); transition:transform 0.28s ease, border-color 0.28s ease, background 0.28s ease;">
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#D4A34A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
</a>
'''

back_button_css = '''
.wf-global-back-btn:hover {
  transform: scale(1.08) !important;
  border-color: #FFFFFF !important;
  background: #1c1612 !important;
}
@media (max-width: 640px) {
  .wf-global-back-btn {
    top: 86px !important;
    left: 14px !important;
    width: 38px !important;
    height: 38px !important;
  }
}
'''

# Add CSS right before </style> in helmet
if '.wf-global-back-btn' not in content:
    content = content.replace('</style>\n</helmet>', back_button_css + '\n</style>\n</helmet>')

# Add HTML right before Background Music Player or </body>
if 'aria-label="Go back to home"' not in content:
    content = content.replace('<!-- Background Music Player -->', back_button_html + '\n\n<!-- Background Music Player -->')

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Added clean gold back button to wallpapers.html successfully!")
