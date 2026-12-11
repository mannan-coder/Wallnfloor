/* Consent-controlled analytics. Advertising stays disabled until certified CMP setup is verified. */
(function(){
"use strict";
const production=location.protocol==="https:"&&location.hostname==="www.wallnfloor.com";
const key="wf_consent_v2";
const GTM_ID="GTM-MC8M8FPG";
window.dataLayer=window.dataLayer||[];
window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
const denied={ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied"};
window.gtag("consent","default",denied);
let preference=null,loaded=false;
try{preference=localStorage.getItem(key);}catch(e){}
function apply(choice){
 window.gtag("consent","update",{...denied,analytics_storage:choice==="analytics"&&production?"granted":"denied"});
 if(choice==="analytics"&&production&&!loaded){
 loaded=true;window.GTM_ID=GTM_ID;
 window.dataLayer.push({"gtm.start":Date.now(),event:"gtm.js"});
 const script=document.createElement("script");script.async=true;script.src="https://www.googletagmanager.com/gtm.js?id="+GTM_ID;document.head.appendChild(script);
 }
}
if(preference==="analytics"||preference==="essential")apply(preference);
function init(){
 if(document.getElementById("wf-cookie-settings"))return;
 const settings=document.createElement("button");settings.id="wf-cookie-settings";settings.type="button";settings.textContent="Cookie settings";
 settings.style.cssText="display:block;margin:12px auto;padding:8px 12px;background:#201b16;color:#e8e2d5;border:1px solid #9b8055;border-radius:5px;cursor:pointer";
 const footer=document.querySelector("footer");(footer||document.body).appendChild(settings);
 function open(){
 if(document.getElementById("wf-cookie-banner"))return;
 const box=document.createElement("section");box.id="wf-cookie-banner";box.setAttribute("aria-label","Privacy preferences");box.style.cssText="position:fixed;bottom:1rem;left:50%;transform:translateX(-50%);width:min(680px,calc(100% - 2rem));z-index:99990;background:#171310;color:#f3eee4;border:1px solid #a88b57;border-radius:10px;padding:1rem;box-sizing:border-box;box-shadow:0 8px 30px #0008;font:inherit";
 const text=document.createElement("p");text.textContent="Essential functionality works without optional analytics. You can allow analytics or keep essential functionality only. Advertising is disabled pending consent configuration. Change your choice at any time using Cookie settings.";box.appendChild(text);
 const link=document.createElement("a");link.href="privacy-policy.html";link.textContent="Privacy policy";link.style.color="#e4ba72";box.appendChild(link);
 const actions=document.createElement("div");actions.style.cssText="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px";
 for(const [label,value] of [["Essential only","essential"],["Allow analytics","analytics"]]){
 const btn=document.createElement("button");btn.type="button";btn.textContent=label;btn.style.cssText="padding:10px 14px;border:1px solid #a88b57;color:#fff;background:#30271d;border-radius:5px;cursor:pointer";
 btn.addEventListener("click",()=>{const reload=loaded&&value==="essential";preference=value;try{localStorage.setItem(key,value);}catch(e){}apply(value);box.remove();settings.focus();if(reload)location.reload();});actions.appendChild(btn);
 }box.appendChild(actions);document.body.appendChild(box);
 }
 settings.addEventListener("click",open);
 if(!preference)open();
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
    // --- Add Category name to WhatsApp Links ---
    document.addEventListener('click', function(e) {
        var link = e.target instanceof Element && e.target.closest('a[href*="wa.me"]');
        if (!link || !link.href.startsWith('https://wa.me/923002444460')) return;
        
        var h1 = document.querySelector('h1');
        var categoryName = "";
        
        if (h1 && h1.innerText) {
            categoryName = h1.innerText.replace(/\n/g, ' ').trim();
        } else {
            categoryName = document.title.split('|')[0].split(' in ')[0].trim();
        }

        if (categoryName && categoryName.toLowerCase() !== "home" && categoryName !== "Wall & Floor Home Interior") {
            var href = link.getAttribute('href');
            if (href && href.includes('text=') && !link.dataset.waUpdated) {
                try {
                    var url = new URL(href);
                    var textParam = url.searchParams.get('text');
                    if (textParam && !textParam.includes('for ' + categoryName)) {
                        var newText = textParam;
                        if (newText.endsWith('.')) {
                            newText = newText.slice(0, -1);
                        }
                        newText += ' for ' + categoryName + '.';
                        url.searchParams.set('text', newText);
                        link.setAttribute('href', url.toString());
                        link.dataset.waUpdated = 'true';
                    }
                } catch(err) {}
            }
        }
    }, true);


})();
