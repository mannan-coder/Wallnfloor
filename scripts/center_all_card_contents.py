import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Subtype Card CSS to center everything
subtype_card_css_old = '''.subtype-card {
    background: rgba(22, 19, 16, 0.9);
    border: 1px solid rgba(212, 163, 74, 0.22);
    border-radius: 12px;
    padding: 1.6rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    transition: transform 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease;
}'''

subtype_card_css_new = '''.subtype-card {
    background: rgba(22, 19, 16, 0.9);
    border: 1px solid rgba(212, 163, 74, 0.22);
    border-radius: 14px;
    padding: 1.8rem 1.5rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: transform 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease;
}
.subtype-card-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    width: 100%;
}'''

content = content.replace(subtype_card_css_old, subtype_card_css_new)

# 2. Update Subtype Card Footer CSS to center price and button
footer_css_old = '''.subtype-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.8rem;
    margin-top: auto;
    padding-top: 1rem;
    border-top: 1px solid rgba(212, 163, 74, 0.12);
}'''

footer_css_new = '''.subtype-card-footer {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.8rem;
    margin-top: auto;
    padding-top: 1.2rem;
    border-top: 1px solid rgba(212, 163, 74, 0.15);
    width: 100%;
    text-align: center;
}'''

content = content.replace(footer_css_old, footer_css_new)

# 3. Update Subtype Card Button CSS to be full width centered
btn_css_old = '''.subtype-card-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #ffffff;
    text-decoration: none;
    background: rgba(212, 163, 74, 0.15);
    padding: 0.5rem 0.9rem;
    border-radius: 4px;
    border: 1px solid rgba(212, 163, 74, 0.35);
    transition: all 0.25s ease;
}'''

btn_css_new = '''.subtype-card-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #ffffff;
    text-decoration: none;
    background: rgba(212, 163, 74, 0.15);
    padding: 0.6rem 1.2rem;
    width: 100%;
    box-sizing: border-box;
    border-radius: 6px;
    border: 1px solid rgba(212, 163, 74, 0.35);
    transition: all 0.25s ease;
}'''

content = content.replace(btn_css_old, btn_css_new)

# 4. Update Subcat Blog Card content CSS to center text
blog_css_old = '''.subcat-blog-content {
    padding: 1.3rem;
    display: flex;
    flex-direction: column;
    flex-grow: 1;
}'''

blog_css_new = '''.subcat-blog-content {
    padding: 1.4rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    flex-grow: 1;
}'''

content = content.replace(blog_css_old, blog_css_new)

# 5. In all 14 subtype-cards HTML, wrap inner contents in subtype-card-content div and ensure text-align center
content = content.replace('<div class="subtype-card">\n          <div>', '<div class="subtype-card">\n          <div class="subtype-card-content">')
content = content.replace('<div class="subtype-card">\n          <div style="text-align:center;">', '<div class="subtype-card">\n          <div class="subtype-card-content">')

# 6. Update Price Table headers and cells to center alignment
content = content.replace('<th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:left; font-weight:600;">', '<th style="padding:0.9rem 1rem; color:var(--accent-gold); text-align:center; font-weight:600;">')
content = content.replace('<td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff;">', '<td style="padding:0.8rem 1rem; font-weight:500; color:#ffffff; text-align:center;">')
content = content.replace('<td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600;">', '<td style="padding:0.8rem 1rem; color:var(--accent-gold); font-weight:600; text-align:center;">')
content = content.replace('<td style="padding:0.8rem 1rem; color:var(--text-dim);">', '<td style="padding:0.8rem 1rem; color:var(--text-dim); text-align:center;">')

# 7. Update Ideal Applications items to be centered
content = content.replace('<div style="display:flex; align-items:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px;">', '<div style="display:flex; align-items:center; justify-content:center; gap:0.7rem; padding:0.75rem 1rem; background:rgba(212,163,74,0.06); border:1px solid rgba(212,163,74,0.15); border-radius:6px; text-align:center;">')

# 8. Update Installation Process to centered list container
content = content.replace('<ol style="margin-bottom:2.8rem; padding-left:1.4rem;">', '<ol style="margin-bottom:2.8rem; max-width:850px; margin-inline:auto; padding-left:1.4rem; text-align:left;">')

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated wallpapers.html with 100% centered card content, centered footers, and centered table cells!")
