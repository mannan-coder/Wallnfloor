/* Wall & Floor — compact, accessible page navigation and opt-in background audio. */
(function(){
'use strict';
function init(){
 if(document.getElementById('wf-utility-dock'))return;
 const oldBack=document.querySelector('.wf-global-back-btn');
 const oldToggle=document.getElementById('bgMusicToggle'),oldAudio=document.getElementById('bgMusic');
 if(!oldBack&&!(oldToggle&&oldAudio))return;
 const dock=document.createElement('div');dock.id='wf-utility-dock';dock.setAttribute('role','group');dock.setAttribute('aria-label','Page controls');
 const svg=(body)=>'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+body+'</svg>';
 const samePage=(a,b)=>a.origin===b.origin&&a.pathname.replace(/\/index\.html$/,'/')===b.pathname.replace(/\/index\.html$/,'/');
 const current=new URL(location.href);
 function internal(raw){try{if(!raw)return null;const u=new URL(raw,current);return u.origin===current.origin&&/^https?:$/.test(u.protocol)&&!samePage(u,current)?u:null;}catch{return null;}}
 if(oldBack){
  const back=oldBack.cloneNode(false);back.removeAttribute('style');back.className='wf-utility-back';back.setAttribute('aria-label','Back to previous page');back.title='Back';
  back.innerHTML=svg('<path d="M19 12H5m7-7-7 7 7 7"/>')+'<span>Back</span>';
  function destination(){
   const ref=internal(document.referrer);if(ref)return ref;
   if(/\/blog-[^/]+\.html$/.test(current.pathname))return new URL('blog.html',current);
   if(/\/interior-cost-calculator\.html$/.test(current.pathname))return new URL('index.html',current);
   if(/-calculator\.html$/.test(current.pathname))return new URL('interior-cost-calculator.html',current);
   const crumbs=[...document.querySelectorAll('nav[aria-label="Breadcrumb"] a[href]')].filter(a=>!a.closest('x-dc')&&a.getClientRects().length);
   for(const a of crumbs.reverse()){const url=internal(a.href);if(url)return url;}
   return internal(oldBack.getAttribute('href'))||new URL('index.html',current);
  }
  function updateBack(){back.href=destination().href;}
  updateBack();back.addEventListener('click',e=>{
   updateBack();
   if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   try{const nav=window.navigation,entries=nav?.entries?.(),i=nav?.currentEntry?.index,prev=entries?.[i-1];if(nav?.canGoBack&&prev&&internal(prev.url)?.href===back.href){e.preventDefault();history.back();}}catch{}
  });
  window.addEventListener('pageshow',updateBack);oldBack.replaceWith(back);dock.appendChild(back);
 }
 if(oldToggle&&oldAudio){
  // Replace legacy per-page listeners, leaving the original media source intact.
  oldAudio.pause();const music=oldAudio.cloneNode(true),toggle=oldToggle.cloneNode(false);
  oldAudio.replaceWith(music);oldToggle.replaceWith(toggle);
  toggle.removeAttribute('style');toggle.className='wf-utility-sound';toggle.type='button';
  const status=document.createElement('span');status.className='wf-utility-status';status.setAttribute('role','status');status.hidden=true;
  const speaker='<path d="M11 5 6 9H3v6h3l5 4V5z"/>';
  let requested=false,serial=0,lastSaved=0,restorePending=true;
  const read=k=>{try{return sessionStorage.getItem(k);}catch{return null;}};
  const write=(k,v)=>{try{sessionStorage.setItem(k,String(v));}catch{}};
  function restore(){if(!restorePending)return;restorePending=false;const raw=read('bgMusicTime'),time=Number(raw);if(raw!==null&&Number.isFinite(time)&&time>0){try{music.currentTime=Number.isFinite(music.duration)?time%music.duration:time;}catch{}}}
  function save(){if(Number.isFinite(music.currentTime))write('bgMusicTime',music.currentTime);}
  function render(){
   const playing=!music.paused&&!music.ended&&!music.error;
   toggle.setAttribute('aria-pressed',String(playing));toggle.setAttribute('aria-label',playing?'Pause background music':'Play background music');
   toggle.title=playing?'Pause background music':'Play background music';
   toggle.innerHTML=svg(speaker+(playing?'<path d="M15 9a5 5 0 0 1 0 6m3-9a9 9 0 0 1 0 12"/>':'<path d="m16 9 5 6m0-6-5 6"/>'))+'<span>Sound '+(playing?'on':'off')+'</span>';
   write('bgMusicPlaying',playing);
  }
  music.addEventListener('loadedmetadata',restore,{once:true});if(music.readyState>=1)restore();
  music.addEventListener('play',render);music.addEventListener('playing',()=>{status.hidden=true;render();});
  music.addEventListener('pause',()=>{save();render();});
  music.addEventListener('ended',()=>{requested=false;render();});
  music.addEventListener('error',()=>{requested=false;render();status.textContent='Sound unavailable';status.hidden=false;});
  music.addEventListener('timeupdate',()=>{if(Date.now()-lastSaved>1000){lastSaved=Date.now();save();}});
  toggle.addEventListener('click',async()=>{
   const ticket=++serial;status.hidden=true;
   if(requested||!music.paused){requested=false;music.pause();render();return;}
   requested=true;
   try{await music.play();if(ticket===serial){requested=!music.paused;render();}}
   catch{if(ticket===serial){requested=false;render();status.textContent='Unable to play sound';status.hidden=false;}}
  });
  window.addEventListener('pagehide',()=>{save();requested=false;++serial;music.pause();render();});
  window.addEventListener('pageshow',()=>{requested=false;music.pause();render();});
  // Never autoplay; the visitor opts in explicitly on each page.
  render();dock.append(toggle,status);
 }
 document.body.appendChild(dock);
 // Avoid covering footer links when the footer is in view.
 let queued=false;
 function position(){queued=false;const footer=[...document.querySelectorAll('footer.wf-footer')].find(f=>f.getClientRects().length&&!f.closest('x-dc'));const top=footer?.getBoundingClientRect().top??innerHeight;const lift=Math.max(0,Math.min(innerHeight*.45,innerHeight-top));dock.style.setProperty('--wf-utility-lift',Math.round(lift)+'px');}
 function queue(){if(!queued){queued=true;requestAnimationFrame(position);}}
 addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue,{passive:true});position();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(init,0),{once:true});else setTimeout(init,0);
})();
