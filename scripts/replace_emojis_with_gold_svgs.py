import re

with open('f:/Wallnfloor/project/wallpapers.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the 4 feature cards section with sleek gold SVG icons inside gold glowing badge containers

old_features = '''      <!-- Features Cards Grid -->
      <div class="wf-features-grid">
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🎨</span>
          <h4 class="wf-feature-h4">Rich Textures &amp; Relieves</h4>
          <p class="wf-feature-p">From 3D relief embossing to silk sheen and velvet flocking—textures that cannot be replicated with paint.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🛡️</span>
          <h4 class="wf-feature-h4">10+ Years Durability</h4>
          <p class="wf-feature-p">Washable vinyl and tear-resistant non-woven substrates resist moisture, scuffs, and fading over a decade.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">⚡</span>
          <h4 class="wf-feature-h4">Zero Fumes &amp; Fast Setup</h4>
          <p class="wf-feature-p">Clean 1-day installation without chemical fumes, mess, or long drying times. Ready to use immediately.</p>
        </div>
        <div class="wf-feature-card">
          <span class="wf-feature-icon">🌡️</span>
          <h4 class="wf-feature-h4">Thermal &amp; Sound Insulation</h4>
          <p class="wf-feature-p">Textile and woven backing absorbs room echo while dampening wall temperature loss.</p>
        </div>
      </div>'''

new_features = '''      <!-- Features Cards Grid -->
      <div class="wf-features-grid">
        <div class="wf-feature-card">
          <div style="width:48px; height:48px; border-radius:10px; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.28); display:flex; align-items:center; justify-content:center; margin-bottom:1rem; box-shadow:0 4px 12px rgba(212,163,74,0.15);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
          </div>
          <h4 class="wf-feature-h4">Rich Textures &amp; Relieves</h4>
          <p class="wf-feature-p">From 3D relief embossing to silk sheen and velvet flocking—textures that cannot be replicated with paint.</p>
        </div>
        <div class="wf-feature-card">
          <div style="width:48px; height:48px; border-radius:10px; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.28); display:flex; align-items:center; justify-content:center; margin-bottom:1rem; box-shadow:0 4px 12px rgba(212,163,74,0.15);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
          </div>
          <h4 class="wf-feature-h4">10+ Years Durability</h4>
          <p class="wf-feature-p">Washable vinyl and tear-resistant non-woven substrates resist moisture, scuffs, and fading over a decade.</p>
        </div>
        <div class="wf-feature-card">
          <div style="width:48px; height:48px; border-radius:10px; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.28); display:flex; align-items:center; justify-content:center; margin-bottom:1rem; box-shadow:0 4px 12px rgba(212,163,74,0.15);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
          </div>
          <h4 class="wf-feature-h4">Zero Fumes &amp; Fast Setup</h4>
          <p class="wf-feature-p">Clean 1-day installation without chemical fumes, mess, or long drying times. Ready to use immediately.</p>
        </div>
        <div class="wf-feature-card">
          <div style="width:48px; height:48px; border-radius:10px; background:rgba(212,163,74,0.1); border:1px solid rgba(212,163,74,0.28); display:flex; align-items:center; justify-content:center; margin-bottom:1rem; box-shadow:0 4px 12px rgba(212,163,74,0.15);">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 10v4"/><path d="M6 6v12"/><path d="M10 3v18"/><path d="M14 8v8"/><path d="M18 5v14"/><path d="M22 10v4"/></svg>
          </div>
          <h4 class="wf-feature-h4">Thermal &amp; Sound Insulation</h4>
          <p class="wf-feature-p">Textile and woven backing absorbs room echo while dampening wall temperature loss.</p>
        </div>
      </div>'''

if old_features in content:
    content = content.replace(old_features, new_features)
    print("Replaced emoji icons with gold SVG icons in wallpapers.html!")
else:
    print("Pattern not found, using regex replacement...")
    # Regex fallback
    content = re.sub(r'<span class="wf-feature-icon">.*?</span>', '', content)

with open('f:/Wallnfloor/project/wallpapers.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated wallpapers.html with gold theme SVG icons successfully!")
