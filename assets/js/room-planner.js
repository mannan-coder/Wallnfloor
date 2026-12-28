/* Quick Estimate — room budget planner. Amounts entered in the chosen currency, not FX converted. */
(function(){
"use strict";
const form=document.getElementById("wf-room-plan");
if(!form)return;
const get=k=>document.getElementById("rp-"+k),main=k=>document.getElementById("m-"+k);
const result=get("result"),keys=["length","width","height"],metresPerFoot=.3048;
const advice={"Living room":"Arrange seating around conversation and preserve a clear route between doors.","Bedroom":"Check bed access, wardrobe door clearance and blackout needs.","Home office":"Position the desk to reduce window glare and keep power and cable access clear.","Dining room":"Allow space to pull chairs back and keep serving routes clear.","TV lounge":"Check viewing distance, cable access and safe mounting support before planning the feature wall.","Kids bedroom":"Keep circulation clear and choose appropriate child-safe window treatments.","Executive office":"Keep visitor circulation, screen glare and cable routes in mind.","Apartment living room":"Keep access to doors, balcony and thresholds clear when adding new finishes.","Reception":"Preserve visitor circulation and service access; confirm commercial building requirements."};
const palettes={"Warm modern":"Warm white, oak tones and muted taupe.","Minimalist":"Soft white, pale grey and one restrained accent.","Classic":"Cream, muted olive and medium wood tones."};
const number=n=>new Intl.NumberFormat("en",{maximumFractionDigits:2}).format(n);
const formatCurrency=currency=>new Intl.NumberFormat("en",{style:"currency",currency,currencyDisplay:"code",...(currency==="PKR"?{minimumFractionDigits:0,maximumFractionDigits:0}:{})});
const precise=n=>String(Number(n.toFixed(8)));
const node=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
function clear(){result.replaceChildren();result.hidden=true;}
function message(text){get("measure-message").textContent=text;}
function updateUnitLimits(){
 const unit=get("unit").value, multiplier=unit==="ft"?1/metresPerFoot:1;
 for(const k of keys){
  const el=get(k);
  el.min=precise(.1*multiplier);
  el.max=precise((k==="height"?30:100)*multiplier);
  document.querySelector('label[for="rp-'+k+'"]').textContent=k[0].toUpperCase()+k.slice(1)+" ("+unit+")";
 }
}
let previousUnit=get("unit").value;
const params=new URLSearchParams(location.search);
if(params.has("room")){
 for(const k of ["room","style","tenure"]){const el=get(k);if([...el.options].some(o=>o.value===params.get(k)))el.value=params.get(k);}
 get("unit").value="m";
 previousUnit="m";
 for(const k of keys){if(!params.has(k))continue;const v=Number(params.get(k));if(Number.isFinite(v)&&v>=.1&&v<=Number(get(k).max))get(k).value=String(v);}
}
updateUnitLimits();
get("unit").addEventListener("change",()=>{
 const unit=get("unit").value;
 if(unit!==previousUnit){
  const multiplier=unit==="ft"?1/metresPerFoot:metresPerFoot;
  for(const k of keys){const field=get(k);if(field.value.trim()&&Number.isFinite(Number(field.value)))field.value=precise(Number(field.value)*multiplier);}
  previousUnit=unit;
 }
 updateUnitLimits();
 message("");
 clear();
});
function syncBudget(){
 const currency=get("currency").value,formatter=formatCurrency(currency),digits=formatter.resolvedOptions().maximumFractionDigits;
 get("budget").step=String(10**-digits);
 get("budget").min=String(10**-digits);
 get("budget-label").textContent="Available budget ("+currency+")";
 clear();
}
get("currency").addEventListener("change",()=>{
 syncBudget();
 if(main("currency")&&main("currency").value!==get("currency").value){main("currency").value=get("currency").value;main("currency").dispatchEvent(new Event("change",{bubbles:true}));}
});
main("currency")?.addEventListener("change",()=>{
 if(get("currency").value!==main("currency").value){get("currency").value=main("currency").value;syncBudget();}
});
if(main("currency"))get("currency").value=main("currency").value;
syncBudget();
form.addEventListener("input",clear);
form.addEventListener("change",clear);
get("import").addEventListener("click",()=>{
 const dims=keys.map(k=>main(k)?.value.trim()?Number(main(k).value):NaN);
 const multiplier=get("unit").value==="m"?metresPerFoot:1;
 if(!dims.every((v,i)=>Number.isFinite(v)&&v*multiplier>=Number(get(keys[i]).min)-1e-8&&v*multiplier<=Number(get(keys[i]).max)+1e-8)){
  message("Enter valid room length, width and height in Quick Estimate first.");
  return;
 }
 for(let i=0;i<keys.length;i++)get(keys[i]).value=precise(dims[i]*multiplier);
 clear();
 message("Dimensions imported from Quick Estimate.");
});
get("transfer").addEventListener("click",()=>{
 for(const k of keys)if(!get(k).reportValidity())return;
 const multiplier=get("unit").value==="m"?1/metresPerFoot:1;
 for(const k of keys){const field=main(k);if(field){field.value=precise(Number(get(k).value)*multiplier);field.dispatchEvent(new Event("input",{bubbles:true}));}}
 message("Dimensions transferred to Quick Estimate in feet. Select the finishes and calculate the report.");
 document.getElementById("estimate")?.scrollIntoView({block:"start"});
 main("length")?.focus({preventScroll:true});
});
function addRows(parent,entries,cls){
 const dl=node("dl",cls);
 for(const [label,value,highlight] of entries){const row=node("div",highlight?"rp-total":"");row.append(node("dt","",label),node("dd","",value));dl.append(row);}
 parent.append(dl);
}
form.addEventListener("submit",e=>{
 e.preventDefault();
 clear();
 if(!form.reportValidity())return;
 const [l,w,h]=keys.map(k=>Number(get(k).value)),b=Number(get("budget").value),currency=get("currency").value,unit=get("unit").value,room=get("room").value,style=get("style").value,rent=get("tenure").value==="rent";
 if(![l,w,h,b].every(v=>Number.isFinite(v)&&v>0)||!advice[room]||!palettes[style])return;
 const formatter=formatCurrency(currency),scale=10**formatter.resolvedOptions().maximumFractionDigits,minor=Math.round(b*scale),money=n=>formatter.format(n/scale),area="sq.ft",areaFactor=unit==="m"?1/(metresPerFoot**2):1;
 const head=node("header","m-report-head");
 head.append(node("p","m-report-kicker","Budget allocation · "+currency),node("h3","",room+" · "+style),node("p","",advice[room]+" Palette: "+palettes[style]));
 result.append(head);
 addRows(result,[["Floor area",number(l*w*areaFactor)+" "+area],["Gross wall area",number(2*(l+w)*h*areaFactor)+" "+area],["Accent wall (width)",number(w*h*areaFactor)+" "+area]],"rp-summary");
 result.append(node("h4","","Suggested spending allocation"));
 const shares=rent?[["Rugs and reversible finishes",25],["Textiles",25],["Lighting and movable decor",25],["Delivery and fitting",15]]:[["Floor finishes",35],["Wall finishes",20],["Window textiles",15],["Labour and delivery",20]];
 let used=0;
 const rows=shares.map(([name,p])=>{const amount=Math.floor(minor*p/100);used+=amount;return [name+" ("+p+"%)",money(amount)];});
 rows.push(["Contingency (10% target, including rounding)",money(minor-used)],["Total available budget",money(minor),true]);
 addRows(result,rows,"m-data");
 result.append(node("p","",rent?"Obtain permission before permanent changes. Retain sound existing finishes.":"Check substrate, moisture and installation requirements before purchasing."),node("p","","These allocations are suggestions, not quotations. Measure openings and stock sizes independently. Furniture, structural work and electrical alterations are excluded."));
 result.hidden=false;
 result.scrollIntoView({block:"nearest"});
});
})();
