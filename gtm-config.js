/* Wall & Floor: consent-aware measurement; advertising deliberately disabled. */
(function(){
'use strict';
if(window.__wfMeasurementInstalled)return;
window.__wfMeasurementInstalled=true;
const production=location.protocol==='https:'&&location.hostname==='www.wallnfloor.com';
const key='wf_consent_v3', lifetime=180*86400000, GTM_ID='GTM-MC8M8FPG';
const denied={ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'};
// Trusted edge may mark eligible responses after a region and container review.
// Never derive consent from language, timezone or a URL parameter.
let advanced=production && navigator.globalPrivacyControl!==true &&
 document.querySelector('meta[name="wf-measurement"]')?.content==='advanced-reviewed';
const allowedEvents=new Set(['motion_enable_click','calculator_start','gallery_open','get_quote_click','product_view','whatsapp_click','phone_click','email_click','consultation_whatsapp_open','calculator_estimate_generated','calculator_quote_click','maps_open']);
const cleanPath=location.pathname==='/'?'/':location.pathname.replace(/[^a-zA-Z0-9/_.-]/g,'').slice(0,160);
const pageType=cleanPath.endsWith('-calculator.html')?'calculator':cleanPath.startsWith('/blog-')?'article':cleanPath==='/blog.html'?'journal':cleanPath==='/contact-us.html'?'contact':cleanPath==='/'||cleanPath==='/index.html'?'home':'other';
let choice=null,loaded=false;
window.dataLayer=window.dataLayer||[];
window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
window.gtag('consent','default',denied);
window.gtag('set','ads_data_redaction',true);
window.gtag('set','allow_google_signals',false);
window.gtag('set','allow_ad_personalization_signals',false);
function readChoice(){
 try{const x=JSON.parse(localStorage.getItem(key)||'null');return x&&['essential','analytics'].includes(x.choice)&&Number.isFinite(x.at)&&x.at<=Date.now()&&Date.now()-x.at<lifetime?x.choice:null;}catch{return null;}
}
function save(value){try{localStorage.setItem(key,JSON.stringify({choice:value,at:Date.now()}));localStorage.removeItem('wf_consent_v2');}catch{}}
// Only inspect the referrer after opt-in. Never forward its path, query or fragment.
function referringOrigin(){
 try{
  const url=new URL(document.referrer);
  if(!['https:','http:'].includes(url.protocol))return '';
  return url.origin+'/';
 }catch{return '';}
}
function apply(value){
 choice=value;
 const granted=production&&value==='analytics';
 window.gtag('consent','update',{...denied,analytics_storage:granted?'granted':'denied'});
 const limited=advanced && value===null;
 if(granted||limited){
  window.gtag('set',{page_location:location.origin+cleanPath,page_referrer:granted?referringOrigin():''});
 }
 if((granted||limited)&&!loaded){
  loaded=true;
  window.dataLayer.push({wf_page_path:cleanPath,wf_page_type:pageType,'gtm.start':Date.now(),event:'gtm.js'});
  const s=document.createElement('script');s.async=true;s.referrerPolicy='no-referrer';s.src='https://www.googletagmanager.com/gtm.js?id='+GTM_ID;document.head.appendChild(s);
 }
}
function clearAnalytics(){
 try{for(const part of document.cookie.split(';')){
  const name=part.split('=')[0].trim();
  if(!/^(_ga(?:_|$)|_gid$|_gat(?:_|$)|_gac_|_gcl_)/.test(name))continue;
  for(const domain of ['',location.hostname,'.wallnfloor.com'])document.cookie=name+'=; Max-Age=0; path=/; SameSite=Lax'+(domain?'; domain='+domain:'');
 }}catch{}
}
window.WFTrack=function(event){
 if(!production||choice!=='analytics'||!allowedEvents.has(event))return false;
 window.dataLayer.push({event:'wf_'+event,wf_page_path:cleanPath,wf_page_type:pageType});
 return true;
};
choice=location.hash==='#essential-only'?'essential':readChoice();if(choice||advanced)apply(choice);
const limitedNotice='Limited measurement is on without analytics cookies. Allow Google Analytics cookies?';
async function checkRegion(){
 if(!production||choice!==null||advanced||navigator.globalPrivacyControl===true||typeof fetch!=='function')return;
 try{
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),2000);
  let result;
  try{
   const response=await fetch('/wf-region.php',{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',signal:controller.signal});
   if(!response.ok||!response.headers.get('content-type')?.startsWith('application/json'))return;
   result=await response.json();
  }finally{clearTimeout(timer);}
  if(result?.limited!==true||choice!==null||readChoice()||loaded||navigator.globalPrivacyControl===true)return;
  const notice=document.querySelector('#wf-cookie-banner .wf-consent-copy p');
  if(!notice)return;
  notice.textContent=limitedNotice;
  advanced=true;
  apply(null);
 }catch{/* Unavailable region service keeps the opt-in default. */}
}
let started=false,productSent=false;
function productView(){
 if(!productSent && document.querySelector('.wf-detail-flow'))productSent=window.WFTrack('product_view');
}
document.addEventListener('input',e=>{
 if(!started && e.isTrusted && e.target instanceof Element && e.target.closest('.wf-estimator'))started=window.WFTrack('calculator_start');
},true);
window.addEventListener('pageshow',e=>{
 if(e.persisted && readChoice()!==choice)location.reload();
});
window.addEventListener('storage',e=>{if(e.key!==key&&e.key!==null)return;const next=readChoice();if(next===choice)return;const reload=loaded&&next!=='analytics';if(next==='essential'||!next)clearAnalytics();apply(next);if(reload)location.reload();else if(!next)openBanner(false);else document.getElementById('wf-cookie-banner')?.dispatchEvent(new Event('wf-close'));});
/* Optional analytics. Dismissing the prompt leaves consent unchanged. */
function getSettings(){return [...document.querySelectorAll('[data-wf-cookie-settings],.wf-consent-footer-link')].find(n=>!n.closest('x-dc'));}
function make(tag,text,cls){const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e;}
const dismissedKey='wf_banner_hidden';
function openBanner(manual){
 if(!manual){try{if(sessionStorage.getItem(dismissedKey)==='1')return;}catch{}}
 const existing=document.getElementById('wf-cookie-banner');
 if(existing){if(manual)existing.querySelector('.wf-cookie-choice')?.focus();return;}
 const box=make('section','','wf-cookie-banner');box.id='wf-cookie-banner';box.classList.add('wf-compact');box.setAttribute('aria-labelledby','wf-cookie-title');box.setAttribute('role','region');
 const inner=make('div','','wf-consent-inner'),copy=make('div','','wf-consent-copy');
 const title=make('h2','Your privacy matters');title.id='wf-cookie-title';copy.append(title);
 copy.append(make('p',advanced&&choice===null?limitedNotice:'Use Google Analytics cookies to measure visits?'));
 const policy=make('a','Privacy policy');policy.href='/privacy-policy.html';
 const customize=make('button','Preferences','wf-consent-text');customize.type='button';customize.setAttribute('aria-expanded','false');customize.setAttribute('aria-controls','wf-consent-preferences');
 const links=make('div','','wf-consent-links');links.append(policy,customize);copy.append(links);
 const actions=make('div','','wf-cookie-actions');
 function finish(value){
   const reload=loaded&&value==='essential';
   save(value);if(value==='essential')clearAnalytics();apply(value);removeBar();productView();
   if(manual)getSettings()?.focus();if(reload){if(readChoice()!==value)location.replace(location.pathname+"#essential-only");else location.reload();}
 }
 for(const [label,value] of [['Essential only','essential'],['Allow analytics','analytics']]){
  const btn=make('button',label,'wf-cookie-choice');btn.type='button';btn.addEventListener('click',()=>finish(value));actions.append(btn);
 }
 const prefs=make('div','','wf-consent-preferences');prefs.id='wf-consent-preferences';prefs.hidden=true;
 const essential=make('div','','wf-consent-option');essential.append(make('strong','Essential storage'),make('span','Always active'));
 const optional=make('label','','wf-consent-option');
 const checkbox=make('input');checkbox.type='checkbox';checkbox.checked=choice==='analytics';
 optional.append(make('span','Optional analytics'),checkbox);
 const saveBtn=make('button','Save preferences','wf-cookie-choice wf-consent-save');saveBtn.type='button';
 saveBtn.addEventListener('click',()=>finish(checkbox.checked?'analytics':'essential'));
 prefs.append(essential,optional,saveBtn);
 customize.addEventListener('click',()=>{prefs.hidden=!prefs.hidden;customize.setAttribute('aria-expanded',String(!prefs.hidden));});
 const close=make('button','×','wf-dismiss');
 close.type='button';close.setAttribute('aria-label','Close without changing settings');
 function removeBar(){
   observer?.disconnect();box.remove();
   document.documentElement.style.removeProperty('--wf-banner-height');
 }
 function dismiss(){
   try{sessionStorage.setItem(dismissedKey,'1');}catch{}
   removeBar();if(manual)getSettings()?.focus();
 }
 close.addEventListener('click',dismiss);
 box.addEventListener('keydown',e=>{if(e.key==='Escape')dismiss();});
 inner.append(copy,actions,prefs);box.append(inner,close);document.body.append(box);
 const resize=()=>document.documentElement.style.setProperty('--wf-banner-height',box.offsetHeight+'px');
 const observer=window.ResizeObserver?new ResizeObserver(resize):null;
 observer?.observe(box);resize();checkRegion();
 box.addEventListener('wf-close',removeBar);
 if(manual)actions.querySelector('button')?.focus();
}
function init(){
 const settings=make('button','Cookie settings','wf-cookie-settings wf-consent-footer-link');
 settings.type='button';settings.setAttribute('data-wf-cookie-settings','');
 const separator=make('span','•','wf-consent-separator');separator.setAttribute('aria-hidden','true');separator.style.color='rgba(212,163,74,0.35)';
 const fallback=make('div','','wf-cookie-footer wf-cookie-fallback');
 function place(){
  const nav=[...document.querySelectorAll('footer .wf-footer-nav')].find(n=>!n.closest('x-dc'));
  const existing=nav?.querySelector('[data-wf-cookie-settings],.wf-consent-footer-link');
  if(existing&&existing!==settings){settings.remove();separator.remove();fallback.remove();return;}
  if(nav){
   if(separator.parentElement!==nav)nav.append(separator);
   if(settings.parentElement!==nav)nav.append(settings);
   fallback.remove();
  }else{
   separator.remove();
   if(settings.parentElement!==fallback)fallback.append(settings);
   if(!fallback.isConnected)document.body.append(fallback);
  }
 }
 // Observe only until the rendered footer is available.
 const footerObserver=new MutationObserver(()=>{
  place();
  if(getSettings()?.closest('footer'))footerObserver.disconnect();
 });
 if(!getSettings()?.closest('footer'))footerObserver.observe(document.body,{childList:true,subtree:true});
 place();productView();if(!choice)openBanner(false);
}
document.addEventListener('click',e=>{
 const target=e.target instanceof Element?e.target.closest('[data-wf-cookie-settings],.wf-consent-footer-link'):null;
 if(target)openBanner(true);
});
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
document.addEventListener('click',e=>{
 const el=e.target instanceof Element?e.target:null;if(!el)return;
 if(el.closest('#wf-motion-toggle[aria-pressed=false]'))window.WFTrack('motion_enable_click');
 if(el.closest('.wf-info-gallery button,.wf-info-gallery a,.wf-gallery-open'))window.WFTrack('gallery_open');
 const map=el.closest('[data-wf-load-map]');
 if(map){
  const host=map.closest('.wf-map-preview');if(!host)return;
  const frame=document.createElement('iframe');frame.src='https://maps.google.com/maps?q=Wallnfloor%20Interiors,%20Rawalpindi&t=&z=17&ie=UTF8&iwloc=&output=embed';frame.title='Wall & Floor showroom map';frame.loading='lazy';frame.referrerPolicy='no-referrer';frame.allowFullscreen=true;frame.className='wf-map-frame';
  host.textContent='';host.appendChild(frame);window.WFTrack('maps_open');return;
 }
 const link=el.closest('a[href]');if(!link)return;
 const raw=link.getAttribute('href')||'';
 if(raw.startsWith('tel:')){window.WFTrack('phone_click');return;}
 if(raw.startsWith('mailto:')){window.WFTrack('email_click');return;}
 let url;try{url=new URL(raw,location.href);}catch{return;}
 if(url.protocol!=='https:')return;
 if(url.hostname==='wa.me'&&url.pathname==='/923002444460'){
  if(link.classList.contains('wf-get-quote-btn'))window.WFTrack('get_quote_click');
  else if(pageType==='calculator'&&link.classList.contains('calc-wa-btn'))window.WFTrack('calculator_quote_click');
  else window.WFTrack('whatsapp_click');
  if(pageType!=='calculator'&&url.searchParams.has('text')&&!link.dataset.waUpdated){
   const h=[...document.querySelectorAll('h1')].find(n=>n.getClientRects().length&&!n.closest('x-dc'));
   const topic=(h?.textContent||'').replace(/\s+/g,' ').trim().slice(0,120);
   const text=url.searchParams.get('text')||'';
   if(topic&&text&&!text.includes('for '+topic)){
    url.searchParams.set('text',text.replace(/\.$/,'')+' for '+topic+'.');link.href=url.toString();link.dataset.waUpdated='true';
   }
  }
 }else if(['maps.google.com','www.google.com','maps.app.goo.gl'].includes(url.hostname)&&/map/.test(url.pathname))window.WFTrack('maps_open');
},true);
})();
