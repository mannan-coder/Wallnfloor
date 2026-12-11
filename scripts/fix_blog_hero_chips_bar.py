import re

def fix_hero_chips():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update .wf-hero-grid to 9 columns on desktop so all 9 chips fit on ONE line
    content = re.sub(
        r'grid-template-columns:\s*repeat\(\s*8\s*,\s*1fr\s*\)\s*!important;',
        'grid-template-columns: repeat(9, 1fr) !important;',
        content
    )

    # 2. Put ALL CATEGORIES first in the HTML block
    chips_html = '''                <div class="wf-hero-grid">
                    <a href="#top-of-blog" class="wf-btn wf-btn--gold wf-hero-chip active" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">ALL CATEGORIES</a>
                    <a href="#cat-Turnkey-Interior" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">TURNKEY INTERIOR</a>
                    <a href="#cat-Wall-Panels" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">WALL PANELS</a>
                    <a href="#cat-Wallpapers" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">WALLPAPERS</a>
                    <a href="#cat-Flooring" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">FLOORING</a>
                    <a href="#cat-Curtains" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">CURTAINS</a>
                    <a href="#cat-Blinds" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">BLINDS</a>
                    <a href="#cat-Ceiling" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">CEILING</a>
                    <a href="#cat-Wall-Moulding" class="wf-btn wf-btn--gold wf-hero-chip" onclick="document.querySelectorAll('.wf-hero-chip').forEach(p=>p.classList.remove('active')); this.classList.add('active');">MOULDING</a>
                </div>'''

    content = re.sub(
        r'<div class="wf-hero-grid">.*?</div>',
        chips_html,
        content,
        flags=re.DOTALL
    )

    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully set ALL CATEGORIES first and adjusted hero chips bar to 1 single row on desktop.")

if __name__ == '__main__':
    fix_hero_chips()
