import glob
import re
import os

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
        console.log('Autoplay prevented by browser');
        isPlaying = false;
        icon.innerHTML = muteSvg;
      });
    };

    if (isPlaying) {
      attemptPlay();
    }

    // Visibility logic: pause music when user switches tabs or minimizes browser
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        if (!music.paused) {
          music.pause();
        }
      } else {
        // If it was supposed to be playing, resume it when returning
        if (isPlaying && sessionStorage.getItem('bgMusicPlaying') === 'true') {
          attemptPlay();
        }
      }
    });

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

back_button_block = """
<!-- Global Back Button -->
<a href="index.html" aria-label="Go Back to Main Page" class="wf-global-back-btn" style="position:fixed; bottom:20px; left:20px; z-index:9998; display:flex; align-items:center; justify-content:center; width:54px; height:54px; border-radius:50%; background:var(--accent-gold); color:var(--bg-deep); box-shadow:0 4px 12px rgba(0,0,0,0.4); transition:transform 0.3s ease, background 0.3s ease; text-decoration:none;" onmouseover="this.style.transform='scale(1.08)'; this.style.background='#fff';" onmouseout="this.style.transform='scale(1)'; this.style.background='var(--accent-gold)';">
  <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <line x1="19" y1="12" x2="5" y2="12"></line>
    <polyline points="12 19 5 12 12 5"></polyline>
  </svg>
</a>
"""

def main():
    html_files = glob.glob('*.html')
    count = 0
    
    for filepath in html_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        original_content = content
        
        # 1. Update the background music logic
        if '<!-- Background Music Player -->' in content:
            # Replace the old music block and script with the new one
            content = re.sub(r'<!-- Background Music Player -->.*?</body>', new_music_block, content, flags=re.DOTALL)
            
        # 2. Inject back button if it's not the home page
        filename = os.path.basename(filepath)
        if filename != 'index.html' and filename != 'index-print.html':
            if '<!-- Global Back Button -->' not in content:
                # Insert it right before the music block, or before </body>
                if '<!-- Background Music Player -->' in content:
                    content = content.replace('<!-- Background Music Player -->', back_button_block + '\n<!-- Background Music Player -->')
                else:
                    content = content.replace('</body>', back_button_block + '\n</body>')
                    
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            
    print(f"Updated music logic and added back buttons in {count} files.")

if __name__ == '__main__':
    main()
