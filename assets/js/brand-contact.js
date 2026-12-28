/* Local-only consultation draft: no submission or analytics of personal details. */
(function(){'use strict';
document.addEventListener('submit',function(e){
 const f=e.target;if(!(f instanceof HTMLFormElement)||f.id!=='wf-brand-enquiry-form')return;
 if(e.defaultPrevented)return;
 e.preventDefault();
 const name=f.querySelector('#wf-enquiry-name'),phone=f.querySelector('#wf-enquiry-phone'),interest=f.querySelector('#wf-enquiry-interest'),message=f.querySelector('#wf-enquiry-message'),error=f.querySelector('#wf-enquiry-error');
 const fallback=f.querySelector('#wf-enquiry-fallback'),link=f.querySelector('#wf-enquiry-wa-link');
 if(fallback)fallback.hidden=true;if(link){link.removeAttribute('href');link.onclick=null;link.onkeydown=null;}
 const fail=(input,text)=>{input.setAttribute('aria-invalid','true');error.textContent=text;input.focus();};
 name.removeAttribute('aria-invalid');phone.removeAttribute('aria-invalid');error.textContent='';
 if(!name.value.trim()||name.value.trim().length>100)return fail(name,'Enter a name (maximum 100 characters).');
 if(!/^\+?[\d\s().-]+$/.test(phone.value.trim())||!/^\d{7,15}$/.test(phone.value.replace(/\D/g,'')))return fail(phone,'Enter a valid phone number (7–15 digits).');
 const text=['Hello Wall & Floor, I would like to discuss an interior project.','Name: '+name.value.trim(),'Phone: '+phone.value.trim(),'Interested in: '+interest.value,message.value.trim()?'Details: '+message.value.trim().slice(0,1200):''].filter(Boolean).join('\n');
 window.WFTrack?.('consultation_whatsapp_open');
 const url='https://wa.me/923002444460?text='+encodeURIComponent(text);
 if(fallback&&link){
  link.removeAttribute('href');
  link.setAttribute('role','button');link.setAttribute('tabindex','0');
  link.onclick=function(ev){ev.preventDefault();window.open(url,'_blank','noopener,noreferrer');};
  link.onkeydown=function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();link.click();}};
  fallback.hidden=false;
 }
 window.open(url,'_blank','noopener,noreferrer');
});
document.addEventListener('input',e=>{if(e.target?.closest?.('#wf-brand-enquiry-form')){e.target.removeAttribute('aria-invalid');const error=document.getElementById('wf-enquiry-error');if(error)error.textContent='';const fallback=document.getElementById('wf-enquiry-fallback'),link=document.getElementById('wf-enquiry-wa-link');if(fallback)fallback.hidden=true;if(link){link.removeAttribute('href');link.onclick=null;link.onkeydown=null;}}});

// The design-system replaces its raw x-dc template after scripts load.
const roomIdeas = {"warm-modern-living-room":"Warm modern living room","minimalist-bedroom":"Calm minimalist bedroom","rental-home-office":"Rental-friendly home office","luxury-tv-lounge":"Luxury TV lounge","modern-dining-room":"Modern dining room","kids-bedroom":"Playful kids bedroom","executive-office":"Executive office","modern-apartment":"Modern small apartment","premium-reception":"Premium reception"};
const roomSlug = new URLSearchParams(location.search).get("roomIdea");
if (roomSlug && Object.prototype.hasOwnProperty.call(roomIdeas,roomSlug)) {
 const prefilled = new WeakSet();
 const mountRoomPrefill = () => {
  const form = [...document.querySelectorAll("#wf-brand-enquiry-form")].find(el => !el.closest("x-dc,template,noscript"));
  if (!form || prefilled.has(form)) return;
  const message = form.querySelector("#wf-enquiry-message"), interest = form.querySelector("#wf-enquiry-interest");
  if (!message || !interest) return;
  prefilled.add(form);
  if (!message.value) message.value = "I am interested in the " + roomIdeas[roomSlug] + " room idea. Please help me with a measured quotation.";
  interest.value = "Complete interiors";
 };
 const startRoomPrefill = () => {
  mountRoomPrefill();
  const observer = new MutationObserver(mountRoomPrefill);
  observer.observe(document.body,{childList:true,subtree:true});
 };
 if (document.readyState === "loading") document.addEventListener("DOMContentLoaded",startRoomPrefill,{once:true});
 else startRoomPrefill();
}
})();
