import glob
import re

new_music_block = """<!-- Background Music Player -->
<button id="bgMusicToggle" aria-label="Toggle Background Music" style="position:fixed; top:80px; left:20px; z-index:9999; display:inline-flex; align-items:center; justify-content:center; width:44px; height:44px; border-radius:50%; border:1px solid rgba(212,163,74,0.5); background:rgba(16,13,11,0.6); color:var(--accent-gold); cursor:pointer; backdrop-filter:blur(8px);">
  <svg id="bgMusicIcon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>
  </svg>
</button>
<audio id="bgMusic" loop preload="auto">
  <source src="assets/the_mountain-design-171609.mp3" type="audio/mpeg">
</audio>
<script>
  document.addEventListener('DOMContentLoaded', () => {
    const music = document.getElementById('bgMusic');
    const toggle = document.getElementById('bgMusicToggle');
    const icon = document.getElementById('bgMusicIcon');
    
    const muteSvg = '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line>';
    const playSvg = '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>';

    let isPlaying = sessionStorage.getItem('bgMusicPlaying') === 'true';
    const savedTime = sessionStorage.getItem('bgMusicTime');
    
    if (savedTime) {
      music.currentTime = parseFloat(savedTime);
    }
    if (isPlaying) {
      icon.innerHTML = playSvg;
    }

    let hasInteracted = false;

    music.addEventListener('timeupdate', () => {
      sessionStorage.setItem('bgMusicTime', music.currentTime);
    });

    const attemptPlay = () => {
      music.play().then(() => {
        isPlaying = true;
        sessionStorage.setItem('bgMusicPlaying', 'true');
        icon.innerHTML = playSvg;
      }).catch(e => {
        console.log('Autoplay prevented by browser on this page load');
        isPlaying = false;
        icon.innerHTML = muteSvg;
      });
    };

    if (isPlaying) {
      attemptPlay();
    }

    const onInteract = () => {
      if (!hasInteracted && !isPlaying && sessionStorage.getItem('bgMusicPlaying') !== 'false') {
        attemptPlay();
      }
      hasInteracted = true;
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
        sessionStorage.setItem('bgMusicPlaying', 'false');
        icon.innerHTML = muteSvg;
      } else {
        attemptPlay();
      }
    });
  });
</script>
</body>"""

def main():
    html_files = glob.glob('*.html')
    count_num = 0
    count_music = 0
    count_hash = 0
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # 1. Remove "{{ cat.num }} · "
        if '{{ cat.num }} · ' in content:
            content = content.replace('{{ cat.num }} · ', '')
            count_num += 1
            
        # 2. Fix 'index.html#top' -> 'index.html'
        if 'index.html#top' in content:
            content = content.replace('index.html#top', 'index.html')
            count_hash += 1
            
        # 3. Inject Music block before </body>
        # First, check if music block is already there
        if 'id="bgMusicToggle"' not in content:
            # Replaces the closing </body> with the new music block that contains </body>
            if '</body>' in content:
                content = content.replace('</body>', new_music_block)
                count_music += 1
                
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
                
    print(f"Removed category numbering in {count_num} files.")
    print(f"Fixed #top hash in {count_hash} files.")
    print(f"Injected background music in {count_music} files.")

if __name__ == '__main__':
    main()
