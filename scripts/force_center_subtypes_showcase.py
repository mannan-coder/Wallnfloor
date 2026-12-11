import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace subtype card CSS with strict !important centered styles
old_css_block = re.search(r'/\* 14 Types Grid Cards \*/.*?(?=\n\n|\n/\*|\n</style>)', content, re.DOTALL)

new_css = '''/* 14 Types Grid Cards - Centered */
.subtypes-showcase-grid {
    display: grid !important;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)) !important;
    gap: 1.6rem !important;
    margin: 2.5rem 0 4rem !important;
}
.subtype-card {
    background: rgba(22, 19, 16, 0.9) !important;
    border: 1px solid rgba(212, 163, 74, 0.22) !important;
    border-radius: 14px !important;
    padding: 1.8rem 1.5rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: space-between !important;
    align-items: center !important;
    text-align: center !important;
    position: relative !important;
    overflow: hidden !important;
    transition: transform 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease !important;
}
.subtype-card::before {
    content: '' !important;
    position: absolute !important;
    top: 0 !important;
    left: 0 !important;
    width: 100% !important;
    height: 3px !important;
    background: linear-gradient(90deg, transparent, var(--accent-gold), transparent) !important;
    opacity: 0 !important;
    transition: opacity 0.35s ease !important;
}
.subtype-card:hover {
    transform: translateY(-6px) !important;
    border-color: var(--accent-gold) !important;
    box-shadow: 0 14px 30px rgba(0,0,0,0.5) !important;
}
.subtype-card:hover::before {
    opacity: 1 !important;
}
.subtype-card-content {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    text-align: center !important;
    width: 100% !important;
}
.subtype-num-badge {
    font-family: var(--font-display) !important;
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    color: var(--accent-gold) !important;
    background: rgba(212, 163, 74, 0.12) !important;
    border: 1px solid rgba(212, 163, 74, 0.3) !important;
    padding: 0.25rem 0.65rem !important;
    border-radius: 4px !important;
    display: inline-block !important;
    margin: 0 auto 0.8rem !important;
    text-transform: uppercase !important;
    text-align: center !important;
}
.subtype-card-h3 {
    font-family: var(--font-display) !important;
    font-size: 1.25rem !important;
    color: #ffffff !important;
    margin: 0 auto 0.6rem !important;
    font-weight: 600 !important;
    line-height: 1.3 !important;
    text-align: center !important;
}
.subtype-card-h3 a {
    color: #ffffff !important;
    text-decoration: none !important;
    transition: color 0.2s ease !important;
    display: inline-block !important;
    text-align: center !important;
}
.subtype-card-h3 a:hover {
    color: var(--accent-gold) !important;
}
.subtype-card-p {
    font-size: 0.9rem !important;
    color: var(--text-dim) !important;
    line-height: 1.6 !important;
    margin: 0 auto 1.3rem !important;
    text-align: center !important;
}
.subtype-card-footer {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 0.7rem !important;
    margin-top: auto !important;
    padding-top: 1.2rem !important;
    border-top: 1px solid rgba(212, 163, 74, 0.15) !important;
    width: 100% !important;
    text-align: center !important;
}
.subtype-price-badge {
    font-size: 0.78rem !important;
    color: var(--accent-gold) !important;
    font-weight: 500 !important;
    text-align: center !important;
    display: block !important;
}
.subtype-card-btn {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 0.4rem !important;
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    color: #ffffff !important;
    text-decoration: none !important;
    background: rgba(212, 163, 74, 0.15) !important;
    padding: 0.65rem 1.2rem !important;
    width: 100% !important;
    box-sizing: border-box !important;
    border-radius: 6px !important;
    border: 1px solid rgba(212, 163, 74, 0.35) !important;
    transition: all 0.25s ease !important;
    text-align: center !important;
}
.subtype-card-btn:hover {
    background: var(--accent-gold) !important;
    color: #100D0B !important;
    border-color: var(--accent-gold) !important;
}'''

# Replace in style tag
style_pos = content.find('</style>')
if style_pos != -1:
    content = content[:style_pos] + new_css + '\n' + content[style_pos:]

# Update all 14 subtype cards in HTML to use <div class="subtype-card-content">
content = re.sub(r'<div class="subtype-card">\s*<div>', '<div class="subtype-card">\n          <div class="subtype-card-content">', content)
content = re.sub(r'<div class="subtype-card">\s*<div style="text-align:center;">', '<div class="subtype-card">\n          <div class="subtype-card-content">', content)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Enforced strict centered styles on all 14 subtype cards in wallpapers.html!")
