/* Wall & Floor — compact, accessible page navigation and opt-in background audio. */
(function(){
'use strict';
function init(){
 if(window.__wfUtilityControlsV3)return;
 const legacyBack=document.querySelector('.wf-global-back-btn');
 const fallback=document.querySelector('meta[name="wf-back-target"]')?.content||legacyBack?.getAttribute('href');
 const oldToggle=document.getElementById('bgMusicToggle'),oldAudio=document.getElementById('bgMusic');
 if(!fallback&&!oldAudio)return;
 window.__wfUtilityControlsV3=true;
 const dock=document.createElement('div');dock.id='wf-menu-utilities';dock.setAttribute('role','group');dock.setAttribute('aria-label','Page controls');
 const svg=(body)=>'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+body+'</svg>';
 let contextBack=null, refreshBack=null, headerSound=null, soundStatus=null;
 const samePage=(a,b)=>a.origin===b.origin&&a.pathname.replace(/\/index\.html$/,'/')===b.pathname.replace(/\/index\.html$/,'/');
 const current=new URL(location.href);
 function internal(raw){try{if(!raw)return null;const u=new URL(raw,current);return u.origin===current.origin&&/^https?:$/.test(u.protocol)&&!samePage(u,current)?u:null;}catch{return null;}}
 if(fallback){
  const back=document.createElement('a');back.className='wf-utility-back';back.setAttribute('aria-label','Back to previous page');back.title='Back';
  back.innerHTML=svg('<path d="M19 12H5m7-7-7 7 7 7"/>')+'<span>Back</span>';
  function destination(){
   const ref=internal(document.referrer);if(ref)return ref;
   if(/\/blog-[^/]+\.html$/.test(current.pathname))return new URL('blog.html',current);
   if(/\/interior-cost-calculator\.html$/.test(current.pathname))return new URL('index.html',current);
   if(/-calculator\.html$/.test(current.pathname))return new URL('interior-cost-calculator.html',current);
   const crumbs=[...document.querySelectorAll('nav[aria-label="Breadcrumb"] a[href]')].filter(a=>!a.matches('.wf-context-back')&&!a.closest('x-dc')&&a.getClientRects().length);
   for(const a of crumbs.reverse()){const url=internal(a.href);if(url)return url;}
   return internal(fallback)||new URL('index.html',current);
  }
  function updateBack(){const url=destination().href;back.href=url;if(contextBack)contextBack.href=url;}
  function handleBack(e){
   updateBack();
   if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   try{const nav=window.navigation,entries=nav?.entries?.(),i=nav?.currentEntry?.index,prev=entries?.[i-1];if(nav?.canGoBack&&prev&&internal(prev.url)?.href===back.href){e.preventDefault();history.back();}}catch{}
  }
  updateBack();back.addEventListener('click',handleBack);refreshBack=updateBack;
  contextBack=back.cloneNode(true);contextBack.className='wf-context-back';contextBack.innerHTML=svg('<path d="M19 12H5m7-7-7 7 7 7"/>')+'<span>Back</span>';contextBack.addEventListener('click',handleBack);
  window.addEventListener('pageshow',updateBack);legacyBack?.remove();dock.appendChild(back);
 }
 if(oldAudio){
  // Replace legacy per-page listeners, leaving the original media source intact.
  oldAudio.pause();const music=oldAudio.cloneNode(true),toggle=document.createElement('button');
  oldAudio.replaceWith(music);oldToggle?.remove();
  toggle.removeAttribute('style');toggle.removeAttribute('id');toggle.className='wf-header-sound wf-utility-sound';toggle.type='button';headerSound=toggle;
  const status=document.createElement('span');status.className='wf-header-sound-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.hidden=true;soundStatus=status;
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
   toggle.innerHTML=svg(speaker+(playing?'<path d="M15 9a5 5 0 0 1 0 6m3-9a9 9 0 0 1 0 12"/>':'<path d="m16 9 5 6m0-6-5 6"/>'));
   write('bgMusicPlaying',playing);
  }
  music.addEventListener('loadedmetadata',restore,{once:true});if(music.readyState>=1)restore();
  music.addEventListener('play',render);music.addEventListener('playing',()=>{status.hidden=true;render();});
  music.addEventListener('pause',()=>{requested=false;save();render();});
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
  render();
 }
 // A normal-flow row inside the menu: never a floating overlay.
 const label=document.createElement('span');label.className='wf-utility-label';label.textContent='Page controls';dock.prepend(label);
 function mount(){
  const drawer=[...document.querySelectorAll('.wf-mobile-drawer')].find(n=>!n.closest('x-dc,template,noscript'));
  // Static calculator drawers previously had no category navigation.
  if(drawer&&!drawer.closest('#dc-root')&&!drawer.querySelector('.wf-drawer-categories-grid')){
   const quote=[...drawer.children].find(n=>n.querySelector(':scope > a.wf-btn--primary'));
   if(quote){
    const section=document.createElement('div');section.className='wf-drawer-categories-static';
    const heading=document.createElement('h2');heading.className='wf-drawer-categories-title';heading.textContent='Categories';
    const grid=document.createElement('div');grid.className='wf-drawer-categories-grid';
    for(const [name,href] of [['Wallpapers','wallpapers.html'],['Wall Panels','wall-panels.html'],['Wall Blinds','wall-blinds.html'],['Ceiling','ceiling.html'],['Moulding','moulding.html'],['Flooring','flooring.html'],['Motorized Curtains','motorized-curtains.html'],['Turnkey Services','turnkey-interior-works.html'],['Turnkey Products','turnkey-products.html']]){
     const link=document.createElement('a');link.href=href;link.textContent=name;grid.append(link);
    }
    section.append(heading,grid);quote.before(section);
   }
  }
  if(drawer&&fallback&&dock.parentElement!==drawer)drawer.appendChild(dock);
  // Put the icon directly after the hamburger, at the right edge in the actual rendered header.
  // React may replace the header; remount the same node, retaining its audio state.
  if(headerSound){
   const menu=[...document.querySelectorAll('header .wf-header-actions button.header-menu-btn,header .wf-header-actions button[aria-label="Open menu"]')].find(n=>!n.closest('x-dc,template,noscript,.wf-mobile-drawer'));
   if(menu&&menu.nextElementSibling!==headerSound){menu.after(headerSound);}
   if(menu&&soundStatus&&!soundStatus.isConnected)document.body.append(soundStatus);
  }
  // A contextual Back shortcut belongs with the existing breadcrumbs, not over the content.
  if(contextBack){
   const crumb=[...document.querySelectorAll('nav[aria-label="Breadcrumb"]')].find(n=>!n.closest('x-dc,template,noscript')&&!n.closest('.wf-mobile-drawer'));
   if(crumb&&contextBack.parentElement!==crumb){crumb.prepend(contextBack);if(refreshBack)refreshBack();}
  }
 }
 mount();
 let queued=false;
 const observer=new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;mount();});});
 observer.observe(document.body,{childList:true,subtree:true});
 window.addEventListener('pageshow',mount);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(init,0),{once:true});else setTimeout(init,0);
})();

/* Footer-only Pinterest profile link, matching the existing Instagram link. */
(function(){
 'use strict';
 const url='https://www.pinterest.com/wallnfloorinteriors/';
 function mountPinterest(){
  document.querySelectorAll('footer a[aria-label="Instagram"]').forEach(instagram=>{
   if(instagram.closest('x-dc,template,noscript')||instagram.parentElement.querySelector('a[data-wf-pinterest]'))return;
   const link=instagram.cloneNode(false);
   link.href=url;
   link.setAttribute('aria-label','Pinterest');
   link.setAttribute('data-wf-pinterest','');
   link.innerHTML='<svg width="14" height="14" fill="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0a12 12 0 0 0-4.37 23.18c-.06-1.02-.01-2.25.25-3.36l1.55-6.56s-.39-.79-.39-1.96c0-1.84 1.07-3.22 2.4-3.22 1.13 0 1.68.85 1.68 1.87 0 1.14-.73 2.84-1.1 4.42-.31 1.32.66 2.4 1.96 2.4 2.35 0 4.16-2.48 4.16-6.06 0-3.17-2.28-5.39-5.54-5.39-3.77 0-5.98 2.83-5.98 5.75 0 1.14.44 2.36.99 3.03.11.13.12.25.09.38l-.37 1.52c-.06.25-.2.3-.46.18-1.71-.8-2.78-3.31-2.78-5.32 0-4.33 3.15-8.31 9.08-8.31 4.77 0 8.48 3.4 8.48 7.94 0 4.74-2.99 8.55-7.14 8.55-1.4 0-2.72-.73-3.17-1.59l-.86 3.27c-.31 1.2-1.15 2.7-1.71 3.62A12 12 0 1 0 12 0z"/></svg> Pinterest';
   instagram.after(link);
  });
 }
 function start(){mountPinterest();let pending=false;new MutationObserver(()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;mountPinterest();});}).observe(document.body,{childList:true,subtree:true});}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
