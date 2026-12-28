/* Wall & Floor | Analytics only, single GTM container. */
(function(){
'use strict';
if(window.__wfMeasurementInstalled)return;
window.__wfMeasurementInstalled=true;
const production=location.protocol==='https:'&&['www.wallnfloor.com','wallnfloor.com'].includes(location.hostname);
const GTM_ID='GTM-MC8M8FPG';
// Read existing refusals without creating a new consent record.
function optedOut(){
 if(navigator.globalPrivacyControl===true||location.hash==='#essential-only')return true;
 try{
  const saved=localStorage.getItem('wf_consent_v3');
  if(saved===null)return false;
  const choice=JSON.parse(saved)?.choice;
  return choice!=='analytics'&&choice!=='all';
 }
 catch{return true;}
}
const settingsPage=location.pathname==='/cookie-policy.html';
const enabled=production&&!settingsPage&&!optedOut();
function mountPreferences(){
 const panel=[...document.querySelectorAll('#wf-measurement')].find(el=>!el.closest('x-dc,template,noscript'));
 if(!panel||panel.dataset.wfPreferencesMounted==='true')return;
 const status=panel.querySelector('[role="status"]');
 const button=panel.querySelector('button');
 if(!status||!button)return;
 panel.dataset.wfPreferencesMounted='true';
 const key='wf_consent_v3';
 function render(){
  const locked=navigator.globalPrivacyControl===true||location.hash==='#essential-only';
  const off=optedOut();
  status.textContent=locked?'Analytics is off because of your browser or link preference.':off?'Analytics is off in this browser.':'Default measurement settings are active.';
  button.hidden=locked;
  button.textContent=off?'Restore default measurement':'Turn off analytics';
  panel.hidden=false;
 }
 button.addEventListener('click',()=>{
  try{
   if(navigator.globalPrivacyControl===true||location.hash==='#essential-only')return;
   if(optedOut())localStorage.removeItem(key);
   else localStorage.setItem(key,JSON.stringify({choice:'essential'}));
   render();
  }catch{
   status.textContent='Your browser blocked this setting. Enable Global Privacy Control to stop analytics.';
  }
 });
 window.addEventListener('storage',render);
 window.addEventListener('pageshow',render);
 window.addEventListener('hashchange',render);
 render();
}
if(settingsPage){
 const initPreferences=()=>{
  mountPreferences();
  const observer=new MutationObserver(mountPreferences);
  observer.observe(document.body,{childList:true,subtree:true});
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initPreferences,{once:true});
 else initPreferences();
}
const allowedEvents=new Set(['motion_enable_click','calculator_start','gallery_open','get_quote_click','product_view','whatsapp_click','phone_click','email_click','consultation_whatsapp_open','calculator_estimate_generated','calculator_quote_click','maps_open']);
const cleanPath=/^\/[a-z0-9-]+\.html$/i.test(location.pathname)?location.pathname:'/';
const pageType=cleanPath.endsWith('-calculator.html')?'calculator':cleanPath.startsWith('/blog-')?'article':cleanPath==='/blog.html'?'journal':cleanPath==='/contact-us.html'?'contact':cleanPath==='/'||cleanPath==='/index.html'?'home':'other';
function referringOrigin(){
 try{
  const url=new URL(document.referrer);
  if(!['https:','http:'].includes(url.protocol))return '';
  return url.origin+'/';
 }catch{return '';}
}
// Only public campaign labels belong in UTM fields. Drop click IDs, form data and fragments.
function campaignLocation(){
 const page=new URL(location.origin+cleanPath);
 const input=new URL(location.href).searchParams;
 for(const key of ['utm_source','utm_medium','utm_campaign']){
  const value=input.get(key);
  if(value && /^[a-z][a-z0-9_-]{0,63}$/i.test(value) && !/\d{7}/.test(value))page.searchParams.set(key,value);
 }
 return page.href;
}
if(enabled){
 window.dataLayer=window.dataLayer||[];
 window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
 // No advertising, no region lookup service and no synthetic user grant.
 const adsOff={ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'};
 const restricted=['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH'];
 window.gtag('consent','default',{...adsOff,region:restricted,analytics_storage:'denied'});
 window.gtag('consent','default',adsOff);
 window.gtag('set','ads_data_redaction',true);
 window.gtag('set','allow_google_signals',false);
 window.gtag('set','allow_ad_personalization_signals',false);
 window.gtag('set',{page_location:campaignLocation(),page_referrer:referringOrigin()});
 window.dataLayer.push({wf_page_path:cleanPath,wf_page_type:pageType,'gtm.start':Date.now(),event:'gtm.js'});
 const script=document.createElement('script');
 script.async=true;
 script.referrerPolicy='no-referrer';
 script.src='https://www.googletagmanager.com/gtm.js?id='+GTM_ID;
 document.head.appendChild(script);
}
function stopMeasurementIfOptedOut(){
 if(!enabled||!optedOut())return;
 // Revoke storage permissions before reloading an already measured page.
 window.gtag('consent','update',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
 location.reload();
}
window.addEventListener('hashchange',stopMeasurementIfOptedOut);
window.addEventListener('storage',e=>{if(e.key==='wf_consent_v3'||e.key===null)stopMeasurementIfOptedOut();});
window.addEventListener('pageshow',e=>{if(e.persisted)stopMeasurementIfOptedOut();});
window.WFTrack=function(event){
 if(!enabled||optedOut()||!allowedEvents.has(event))return false;
 window.dataLayer.push({event:'wf_'+event,wf_page_path:cleanPath,wf_page_type:pageType});
 return true;
};
let started=false,productSent=false;
function productView(){
 if(!productSent && document.querySelector('.wf-detail-flow'))productSent=window.WFTrack('product_view');
}
document.addEventListener('input',e=>{
 if(!started && e.isTrusted && e.target instanceof Element && e.target.closest('.wf-estimator'))started=window.WFTrack('calculator_start');
},true);
function initProductView(){
 productView();
 if(!enabled||productSent)return;
 const observer=new MutationObserver(()=>{productView();if(productSent)observer.disconnect();});
 observer.observe(document.body,{childList:true,subtree:true});
 window.addEventListener('pagehide',()=>observer.disconnect(),{once:true});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initProductView,{once:true});else initProductView();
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
