import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add CSS override for p max-width in wallpapers.html style block
override_css = '''
/* Override base.css p max-width limitation for full grid alignment */
p {
    max-width: 100% !important;
}
.wf-lead-text {
    width: 100% !important;
    max-width: 100% !important;
    text-align: center !important;
    margin-inline: auto !important;
}
'''

if '/* Override base.css p max-width limitation' not in content:
    content = content.replace('</style>\n</helmet>', override_css + '\n</style>\n</helmet>')

# Add class="wf-lead-text" and max-width: 100% !important to intro and subtitle paragraphs
content = content.replace(
    'p style="color:var(--text-dim); font-size:clamp(0.95rem, 0.9rem + 0.3vw, 1.08rem); line-height:1.75; font-weight:300; width:100%; max-width:1040px; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;"',
    'p class="wf-lead-text" style="color:var(--text-dim); font-size:clamp(0.98rem, 0.9rem + 0.35vw, 1.1rem); line-height:1.75; font-weight:300; width:100%; max-width:100% !important; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;"'
)

content = content.replace(
    'p style="color:var(--text-dim); font-size:clamp(0.95rem, 0.9rem + 0.3vw, 1.05rem); line-height:1.75; font-weight:300; width:100%; max-width:1040px; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;"',
    'p class="wf-lead-text" style="color:var(--text-dim); font-size:clamp(0.98rem, 0.9rem + 0.35vw, 1.08rem); line-height:1.75; font-weight:300; width:100%; max-width:100% !important; margin:0 auto; text-align:center; box-sizing:border-box; padding-inline:0.5rem;"'
)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Overrode base.css p max-width rule in wallpapers.html! Paragraphs now expand 100% to match grid boxes perfectly.")
