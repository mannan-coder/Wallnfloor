/* Wall & Floor: basic analytics consent; advertising deliberately disabled. */
(function(){
'use strict';
const production=location.protocol==='https:'&&location.hostname==='www.wallnfloor.com';
const key='wf_consent_v3', lifetime=180*86400000, GTM_ID='GTM-MC8M8FPG';
const denied={ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'};
const allowedEvents=new Set(['whatsapp_click','phone_click','email_click','consultation_whatsapp_open','calculator_estimate_generated','calculator_quote_click','maps_open']);
const cleanPath=location.pathname==='/'?'/':location.pathname.replace(/[^a-zA-Z0-9/_.-]/g,'').slice(0,160);
const pageType=cleanPath.endsWith('-calculator.html')?'calculator':cleanPath.startsWith('/blog-')?'article':cleanPath==='/blog.html'?'journal':cleanPath==='/contact-us.html'?'contact':cleanPath==='/'||cleanPath==='/index.html'?'home':'other';
let choice=null,loaded=false;
window.dataLayer=window.dataLayer||[];
window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
window.gtag('consent','default',denied);
function readChoice(){
 try{const x=JSON.parse(localStorage.getItem(key)||'null');return x&&['essential','analytics'].includes(x.choice)&&Number.isFinite(x.at)&&x.at<=Date.now()&&Date.now()-x.at<lifetime?x.choice:null;}catch{return null;}
}
function save(value){try{localStorage.setItem(key,JSON.stringify({choice:value,at:Date.now()}));localStorage.removeItem('wf_consent_v2');}catch{}}
function apply(value){
 choice=value;
 const granted=production&&value==='analytics';
 window.gtag('consent','update',{...denied,analytics_storage:granted?'granted':'denied'});
 if(granted&&!loaded){
  loaded=true;
  window.gtag('set',{page_location:location.origin+cleanPath,page_referrer:''});
  window.dataLayer.push({wf_page_path:cleanPath,wf_page_type:pageType,'gtm.start':Date.now(),event:'gtm.js'});
  const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtm.js?id='+GTM_ID;document.head.appendChild(s);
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
choice=readChoice();if(choice)apply(choice);
window.addEventListener('storage',e=>{if(e.key!==key&&e.key!==null)return;const next=readChoice();if(next===choice)return;const reload=loaded&&next!=='analytics';if(next==='essential'||!next)clearAnalytics();apply(next);if(reload)location.reload();else if(!next)openBanner(false);});
let settings=null;
function make(tag,text,cls){const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e;}
function openBanner(manual){
 if(document.getElementById('wf-cookie-banner'))return;
 const box=make('section','','wf-cookie-banner');box.id='wf-cookie-banner';box.setAttribute('aria-labelledby','wf-cookie-title');box.setAttribute('role','region');
 const title=make('h2','Your privacy choices');title.id='wf-cookie-title';box.append(title);
 box.append(make('p','Essential features work without analytics. Optional analytics help us understand which articles and tools are useful. Advertising is not active. Choose either option; you can change your choice at any time.'));
 const a=make('a','Privacy policy');a.href='privacy-policy.html';box.append(a);
 const actions=make('div','','wf-cookie-actions');
 for(const [label,value] of [['Essential only','essential'],['Allow analytics','analytics']]){
  const btn=make('button',label,'wf-cookie-choice');btn.type='button';
  btn.addEventListener('click',()=>{
   const reload=loaded&&value==='essential';
   save(value);if(value==='essential')clearAnalytics();apply(value);box.remove();if(manual&&settings?.isConnected)settings.focus();if(reload)location.reload();
  });
  actions.append(btn);
 }
 box.append(actions);document.body.append(box);
 if(manual)actions.querySelector('button')?.focus();
}
function init(){
 if(!document.getElementById('wf-cookie-settings')){
  const wrap=make('div','','wf-cookie-footer');settings=make('button','Cookie settings','wf-cookie-settings');settings.id='wf-cookie-settings';settings.type='button';
  settings.addEventListener('click',()=>openBanner(true));wrap.append(settings);
  // The design runtime mounts its actual footer asynchronously after DOMContentLoaded.
  const place=()=>{
   const footer=[...document.querySelectorAll('footer')].find(f=>!f.closest('x-dc'));
   const parent=footer?.querySelector('.wf-footer-nav, .footer-links, .wf-footer-container')||footer||document.body;
   if(wrap.parentElement!==parent)parent.append(wrap);
   wrap.classList.toggle('wf-cookie-fallback',!footer);
  };
  new MutationObserver(place).observe(document.body,{childList:true,subtree:true});
  place();
 }
 if(!choice)openBanner(false);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
document.addEventListener('click',e=>{
 const el=e.target instanceof Element?e.target:null;if(!el)return;
 const map=el.closest('[data-wf-load-map]');
 if(map){
  const host=map.closest('.wf-map-preview');if(!host)return;
  const frame=document.createElement('iframe');frame.src='https://maps.google.com/maps?q=Wallnfloor%20Interiors,%20Rawalpindi&t=&z=17&ie=UTF8&iwloc=&output=embed';frame.title='Wall & Floor showroom map';frame.loading='lazy';frame.referrerPolicy='no-referrer';frame.allowFullscreen=true;frame.className='wf-map-frame';
  host.replaceChildren(frame);window.WFTrack('maps_open');return;
 }
 const link=el.closest('a[href]');if(!link)return;
 const raw=link.getAttribute('href')||'';
 if(raw.startsWith('tel:')){window.WFTrack('phone_click');return;}
 if(raw.startsWith('mailto:')){window.WFTrack('email_click');return;}
 let url;try{url=new URL(raw,location.href);}catch{return;}
 if(url.protocol!=='https:')return;
 if(url.hostname==='wa.me'&&url.pathname==='/923002444460'){
  window.WFTrack(pageType==='calculator'&&link.classList.contains('calc-wa-btn')?'calculator_quote_click':'whatsapp_click');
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
