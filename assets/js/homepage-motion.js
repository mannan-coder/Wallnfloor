/* Poster-first, viewport-aware homepage motion; never fetch video until allowed. */
(function(){
'use strict';
const motion=matchMedia('(prefers-reduced-motion: reduce)');
const compact=matchMedia('(max-width: 767px)');
let override=null,ready=false,scheduled=false;
const observed=new Set(),visible=new Set(),attempted=new WeakSet();
const permitted=()=>override!==null?override:!motion.matches&&!compact.matches&&!navigator.connection?.saveData&&!/^(slow-2g|2g)$/.test(navigator.connection?.effectiveType||'');
function updateButton(){
  const btn=document.querySelector('#wf-motion-toggle');
  if(btn){const text=permitted()?'Pause background motion':'Play background motion';if(btn.textContent!==text)btn.textContent=text;const pressed=String(permitted());if(btn.getAttribute('aria-pressed')!==pressed)btn.setAttribute('aria-pressed',pressed);}
}
function sync(){
  updateButton();
  for(const video of observed){
    if(!video.isConnected){observed.delete(video);visible.delete(video);io?.unobserve(video);continue;}
    const allowed=ready&&permitted()&&!document.hidden&&visible.has(video);
    if(!allowed){if(!video.paused)video.pause();attempted.delete(video);continue;}
    if(attempted.has(video))continue;
    attempted.add(video);
    const src=video.querySelector('source[data-wf-src]');
    if(!src)continue;
    if(!src.getAttribute('src')){src.src=src.dataset.wfSrc;video.load();}
    video.muted=true;video.defaultMuted=true;
    const play=video.play();if(play?.catch)play.catch(()=>{});
  }
}
const io='IntersectionObserver' in window?new IntersectionObserver(entries=>{
  for(const e of entries){if(e.isIntersecting&&e.intersectionRatio>=.15)visible.add(e.target);else visible.delete(e.target);}
  sync();
},{threshold:[0,.15]}):null;
function scan(){
  scheduled=false;
  for(const v of document.querySelectorAll('video[data-wf-motion]')){
    if(v.closest('x-dc')||observed.has(v))continue;
    observed.add(v);v.preload='none';if(io)io.observe(v);
  }
  sync();
}
function queue(){if(!scheduled){scheduled=true;requestAnimationFrame(scan);}}
function init(){
  new MutationObserver(queue).observe(document.body,{childList:true,subtree:true});
  document.addEventListener('click',e=>{if(!e.target.closest('#wf-motion-toggle'))return;override=!permitted();ready=true;if(!io&&override){for(const v of observed)visible.add(v);}sync();});
  document.addEventListener('visibilitychange',sync);
  motion.addEventListener?.('change',sync);compact.addEventListener?.('change',sync);
  navigator.connection?.addEventListener?.('change',sync);
  const start=()=>{setTimeout(()=>{ready=true;sync();},700);};
  if(document.readyState==='complete')start();else window.addEventListener('load',start,{once:true});
  setTimeout(()=>{ready=true;sync();},3000);
  scan();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
