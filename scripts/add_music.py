import glob

music_block = """
<!-- Background Music Player -->
<button id="bgMusicToggle" aria-label="Toggle Background Music" style="position:fixed; top:80px; left:20px; z-index:9999; display:inline-flex; align-items:center; justify-content:center; width:44px; height:44px; border-radius:50%; border:1px solid rgba(212,163,74,0.5); background:rgba(16,13,11,0.6); color:var(--accent-gold); cursor:pointer; backdrop-filter:blur(8px);">
  <svg id="bgMusicIcon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>
  </svg>
</button>
<audio id="bgMusic" loop preload="auto">
  <source src="assets/music.mp3" type="audio/mpeg">
</audio>
<script>
  document.addEventListener('DOMContentLoaded', () => {
    const music = document.getElementById('bgMusic');
    const toggle = document.getElementById('bgMusicToggle');
    const icon = document.getElementById('bgMusicIcon');
    let isPlaying = false;
    let hasInteracted = false;
    
    const muteSvg = '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>';
    const playSvg = '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>';

    const onInteract = () => {
      if (!hasInteracted && !isPlaying) {
        music.play().then(() => {
          isPlaying = true;
          icon.innerHTML = playSvg;
        }).catch(e => console.log('Autoplay prevented by browser'));
        hasInteracted = true;
      }
      document.body.removeEventListener('click', onInteract);
      window.removeEventListener('scroll', onInteract);
    };
    document.body.addEventListener('click', onInteract);
    window.addEventListener('scroll', onInteract, { once: true });

    toggle.addEventListener('click', (e) => {
      e.stopPropagation();
      hasInteracted = true;
      if (isPlaying) {
        music.pause();
        isPlaying = false;
        icon.innerHTML = muteSvg;
      } else {
        music.play();
        isPlaying = true;
        icon.innerHTML = playSvg;
      }
    });
  });
</script>
</body>
"""

count = 0
for file in glob.glob('*.html'):
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if 'id="bgMusicToggle"' not in content and '</body>' in content:
        content = content.replace('</body>', music_block)
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        count += 1

print(f"Injected background music into {count} files.")
