import re

def fix_turnkey_chip():
    with open('blog.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Update .wf-hero-grid .wf-hero-chip typography & padding to fit TURNKEY INTERIOR cleanly on 1 line
    new_chip_css = '''.wf-hero-grid .wf-hero-chip {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  font-size: 0.55rem !important;
  padding: 0.45rem 0.25rem !important;
  height: auto !important;
  min-height: 0 !important;
  line-height: 1.2 !important;
  border-radius: 0 !important;
  text-decoration: none !important;
  font-family: var(--font-body) !important;
  font-weight: 700 !important;
  letter-spacing: 0.04em !important;
  text-transform: uppercase !important;
}'''

    content = re.sub(
        r'\.wf-hero-grid\s+\.wf-hero-chip\s*\{[^}]*\}',
        new_chip_css,
        content
    )

    with open('blog.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully updated .wf-hero-chip typography so TURNKEY INTERIOR fits cleanly on 1 line.")

if __name__ == '__main__':
    fix_turnkey_chip()
