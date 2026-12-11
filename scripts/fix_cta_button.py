import glob

old_button = '<a href="{{ waLinkSpecific }}" target="_blank" rel="noopener" class="wf-btn wf-btn--primary" style="padding:1rem 2rem; font-size:1.1rem; display:inline-flex;">Request a Consultation</a>'

new_button = '<a href="{{ waLinkSpecific }}" target="_blank" rel="noopener" class="wf-btn wf-btn--primary" style="padding:clamp(0.8rem, 2vw, 1rem) clamp(1rem, 4vw, 2rem); font-size:clamp(0.85rem, 3vw, 1.1rem); display:inline-flex; max-width:100%; box-sizing:border-box; text-align:center; justify-content:center; white-space:normal; line-height:1.2;">Request a Consultation</a>'

count = 0
for file in glob.glob('*.html'):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if old_button in content:
        content = content.replace(old_button, new_button)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1
        print(f"Updated {file}")

print(f"Fixed CTA button in {count} files.")
