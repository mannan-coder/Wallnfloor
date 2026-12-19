(function(){"use strict";const CONFIG={"wallpaper":{"fields":{"length":"length","width":"width","height":"height","rollWidth":"roll-width","rollLength":"roll-length","repeat":"repeat"},"fixed":{"wastage":10,"trim":10,"openings":0},"note":"10% cutting allowance and 10 cm trimming per drop included. Selected full-height walls; openings are not deducted from purchase quantity. Straight-match patterns only."},"flooring":{"fields":{"length":"length","width":"width","packArea":"pack-area"},"fixed":{"wastage":10},"note":"10% cutting allowance included. Enter pack coverage if known; zero uses whole square feet."},"wall-panel":{"fields":{"length":"length","height":"height","panelWidth":"panel-width","panelHeight":"panel-height"},"fixed":{"wastage":10},"note":"10% cutting allowance included. Enter both stock panel dimensions or leave both at zero for an area estimate."},"blinds":{"fields":{"length":"length","width":"width","qty":"qty","minimumArea":"minimum-area"},"fixed":{},"note":"Identical or individually measured windows. Minimum billable area is optional; motor and hardware costs need a quotation."},"curtains":{"fields":{"length":"length","width":"width","fullness":"fullness","fabricWidth":"fabric-width","hem":"hem"},"fixed":{},"note":"Fabric fullness and hems determine quantity. Tracks, lining and motors may require separate quotations."},"ceiling":{"fields":{"length":"length","width":"width"},"fixed":{},"note":"Actual ceiling area. Special framing, lighting and electrical components may cost extra."},"moulding":{"fields":{"length":"length","width":"width","stockLength":"stock-length","extraLength":"extra-length"},"fixed":{"wastage":10},"note":"10% cutting allowance included. Custom frame layouts need a site measurement."}};
function init(){const get=id=>document.getElementById(id),box=get("c-box");if(!box||box.dataset.wfReady)return;const cat=box.dataset.category,cfg=CONFIG[cat];if(!cfg)return;box.dataset.wfReady="1";const error=get("c-error"),quote=get("c-wa");
function clear(){box.hidden=true;error.hidden=true;error.textContent="";quote.removeAttribute("href");}
function fail(msg){error.textContent=msg;error.hidden=false;}
const selector=get('c-tier'),info=get('wf-product-info');
function describe(){
 const selected=window.WFCalc?.RATES[cat].tiers[selector.value];
 if(!info||!selected)return;
 const item=selected.product;
 info.replaceChildren();
 if(item){
   if(item.image){
     const img=document.createElement('img');
     img.src=item.image.name;img.alt=item.image.alt;img.width=90;img.style.display='block';info.append(img);
   }
   info.append(document.createTextNode(item.description+' · '+item.stock+' '+item.unit+' available. Confirm stock before purchase. '));
 }
 const pct=selected.installPct??WFCalc.RATES[cat].installPct;
 info.append(document.createTextNode('Installation '+Number((pct*100).toFixed(2))+'%'+(cfg.fixed.wastage!=null?' · Cutting '+(selected.wastage??10)+'%':'')));
}
selector.addEventListener('change',describe);
describe();
const scope=window.WFScope?.mount(document.querySelector("#estimate .wf-fixed-allowance"),cat,"c",clear);
for(const id of [...Object.values(cfg.fields),"tier","extra-min","extra-max"]){const e=get("c-"+id);e.addEventListener("input",clear);e.addEventListener("change",clear);}
function render(id,rows){const list=get(id);list.replaceChildren();for(const [label,value] of rows){const row=document.createElement("div"),dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent=label;dd.textContent=value;row.append(dt,dd);list.appendChild(row);}}
get("c-calc-btn").addEventListener("click",()=>{clear();if(!window.WFCalc||typeof WFCalc.estimate!=="function"){fail("Refresh the page to load the calculator.");return;}
const optional=new Set(["repeat","pack-area","panel-width","panel-height","minimum-area","fabric-width","hem","stock-length","extra-length"]);
const n=(id,blank)=>{const el=get("c-"+id);if(!el||el.validity.badInput)return NaN;return el.value.trim()===""?blank:WFCalc.num("c-"+id);};
const extraMin=n("extra-min",0),extraMax=n("extra-max",extraMin);
const i={...cfg.fixed,tier:get("c-tier").value,extraMin,extraMax};
for(const [k,id] of Object.entries(cfg.fields))i[k]=n(id,optional.has(id)?0:NaN);
const selected=scope?.read();if(selected!==undefined)i.surfaces=selected;
const r=WFCalc.estimate(cat,i);if(!r){if(WFCalc.RATES[cat].tiers[i.tier]?.product){fail("Check measurements and available stock. Choose a different material if the required quantity exceeds stock.");return;}fail("Select at least one surface and check positive measurements, opening areas, material dimensions and additional costs.");return;}
const f=n=>Number(n.toFixed(2)).toLocaleString("en-PK"),money=(a,b)=>WFCalc.fmtPKR(a)+" – "+WFCalc.fmtPKR(b);let q=[];
switch(cat){case "wallpaper":{const m=r.measurement;q=[["Gross wall area",f(r.area)+" sq.ft"],["Roll dimensions",f(i.rollWidth)+" cm × "+f(i.rollLength)+" m"],["Pattern repeat",f(i.repeat)+" cm"],["Full-height drops",String(m.baseDrops)],[f(r.wastage)+"% cutting allowance",String(m.requiredDrops-m.baseDrops)+" extra drops"],["Trimmed drop length",m.dropLength===null?"Multiple cut lengths":f(m.dropLength)+" m"],["Drops per roll",m.dropsPerRoll===null?"Varies by cut length":String(m.dropsPerRoll)],["Rolls before allowance",String(m.baseRolls)]];break;}
case "flooring":q=[["Actual floor area",f(r.area)+" sq.ft"],[f(r.wastage)+"% cutting allowance",f(r.area*r.wastage/100)+" sq.ft"],["Pack coverage",i.packArea?f(i.packArea)+" sq.ft":"Area-based"]];break;
case "wall-panel":q=[["Actual wall area",f(r.area)+" sq.ft"],["Cutting allowance",f(r.wastage)+"%"],["Stock panel dimensions",i.panelWidth?f(i.panelWidth)+" × "+f(i.panelHeight)+" ft":"Area-based"],["Base allowance area",f(r.area*r.wastage/100)+" sq.ft"]];break;
case "blinds":q=[["Window dimensions",f(i.length)+" × "+f(i.width)+" ft"],["Windows",String(i.qty)],["Actual total area",f(r.area)+" sq.ft"],["Minimum billable area per window",f(i.minimumArea)+" sq.ft"]];break;
case "curtains":q=[["Track width",f(i.length)+" ft"],["Drop height",f(i.width)+" ft"],["Fullness",f(i.fullness)+"×"],["Hems",f(i.hem)+" ft"],["Fabric width",i.fabricWidth?f(i.fabricWidth)+" ft":"Area-based"],["Base gathered area",f(r.area)+" sq.ft"]];break;
case "ceiling":q=[["Actual ceiling area",f(r.area)+" sq.ft"],["Extra cutting allowance","Not applied"]];break;
case "moulding":q=[["Selected trim length",f(r.area)+" ft"],["Additional trim",f(i.extraLength)+" ft"],[f(r.wastage)+"% cutting allowance",f((r.area+i.extraLength)*r.wastage/100)+" ft"],["Stock length",i.stockLength?f(i.stockLength)+" ft":"Length-based"]];break;}
if(r.surfaces){
 const unit=cat==='flooring'?'Floor':cat==='ceiling'?'Ceiling':cat==='blinds'||cat==='curtains'?'Window':'Wall';
 const wall=cat==='wallpaper'||cat==='wall-panel';
 const dimensions=r.surfaces.map((x,j)=>[x.label||unit+' '+(j+1),f(x.length)+(cat==='moulding'?' ft':" × "+f(wall?x.height:x.width)+" ft")+(wall&&x.openings?' · openings '+f(x.openings)+' sq.ft':'')]);
 if(cat==='blinds'||cat==='curtains')q=q.filter(([k])=>!['Window dimensions','Track width','Drop height','Windows'].includes(k));
 q.unshift(['Selected '+unit.toLowerCase()+'s',String(r.surfaces.length)],...dimensions);
 if(wall&&r.openings>0)q.push(['Recorded openings',f(r.openings)+' sq.ft'],['Net wall area (reference)',f(r.netArea)+' sq.ft']);
 if(cat==='wallpaper'&&r.measurement.groups?.length>1)for(const g of r.measurement.groups)q.push(['Cut length '+f(g.dropLength)+' m',g.requiredDrops+' drops · '+g.rolls+' rolls']);
}
q.push(["Estimated purchase quantity",r.qtyLabel]);const rate=WFCalc.RATES[cat],cost=[["Material rate / "+(r.tier.product?.unit||rate.unit),money(r.tier.min,r.tier.max)],["Material cost",money(r.matMin,r.matMax)],["Installation rate",f(r.installPct*100)+"%"],["Installation cost",money(r.installMin,r.installMax)],["Additional quoted costs",money(r.extraMin,r.extraMax)]];
if(r.tier.product?.size>1)cost.splice(1,0,["Bundle of "+r.tier.product.size,WFCalc.fmtPKR(r.tier.product.packPrice)]);
render("wf-report-quantity",q);render("wf-report-cost",cost);get("wf-report-sub").textContent=r.tier.label+" · Indicative estimate in PKR";get("wf-report-total").textContent=money(r.totalMin,r.totalMax);get("wf-report-note").textContent=cfg.note.replace("10% cutting",f(r.wastage)+"% cutting")+(r.openings>0?" Recorded openings reduce reference net area only; purchasing quantity remains conservative.":"")+" Final price requires supplier confirmation.";quote.href=WFCalc.waLink("Hi Wall & Floor, please confirm my "+cat+" estimate. "+r.tier.label+" | "+q.concat(cost).map(([k,v])=>k+": "+v).join(" | ")+" | Total: "+get("wf-report-total").textContent);box.hidden=false;box.tabIndex=-1;box.focus({preventScroll:true});window.WFTrack?.('calculator_estimate_generated');});}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();})();
