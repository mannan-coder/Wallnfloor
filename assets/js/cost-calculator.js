/* Wall & Floor — estimate engine; rates remain indicative until business verification. */
(function(){ "use strict";
  const RATES = {
    wallpaper: {
      unit: "roll", coverage: 50, // sq.ft per roll (53cm x 10m)
      tiers: {
        economy: { min: 1800, max: 3800, label: "Heavy-Duty Vinyl" },
        standard: { min: 2500, max: 5500, label: "Non-Woven Breathable" },
        premium: { min: 4500, max: 12000, label: "Premium Metallic Foil" },
      },
      installPct: 0.15,
    },
    flooring: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 80, max: 250, label: "PVC / Vinyl Sheet" },
        standard: { min: 180, max: 420, label: "SPC Rigid Core" },
        premium: { min: 280, max: 750, label: "Laminate / Herringbone SPC" },
      },
      installPct: 0.15,
    },
    "wall-panel": {
      unit: "sq.ft",
      tiers: {
        economy: { min: 180, max: 450, label: "PVC / WPC Panel" },
        standard: { min: 250, max: 600, label: "Fluted / 3D Wall Panel" },
        premium: { min: 350, max: 900, label: "PU / Charcoal / Marble Sheet" },
      },
      installPct: 0.2,
    },
    blinds: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 120, max: 300, label: "Roller Blinds (manual)" },
        standard: { min: 180, max: 480, label: "Zebra / Vertical Blinds" },
        premium: { min: 320, max: 900, label: "Motorized / Wooden Blinds" },
      },
      installPct: 0.1,
    },
    curtains: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 120, max: 300, label: "Standard Fabric Curtains" },
        standard: { min: 200, max: 550, label: "Blackout / Lined Curtains" },
        premium: { min: 350, max: 850, label: "Motorized Smart Curtains" },
      },
      installPct: 0.15,
    },
    ceiling: {
      unit: "sq.ft",
      tiers: {
        economy: { min: 90, max: 200, label: "PVC Ceiling Panel" },
        standard: { min: 120, max: 350, label: "Gypsum False Ceiling" },
        premium: { min: 220, max: 650, label: "3D Design + LED Cove Lighting" },
      },
      installPct: 0.25,
    },
    moulding: {
      unit: "ft",
      tiers: {
        economy: { min: 40, max: 120, label: "Standard PU Trim" },
        standard: { min: 60, max: 180, label: "Decorative Wall Frames" },
        premium: { min: 80, max: 230, label: "Gold Accent / Classic Profile" },
      },
      installPct: 0.2,
    },
  };


function createAPI(RATES) {
 const WA_NUMBER="923002444460";
 const fmtPKR=n=>"PKR "+n.toLocaleString("en-PK",{maximumFractionDigits:2});
 const waLink=text=>"https://wa.me/"+WA_NUMBER+"?text="+encodeURIComponent(text);
 const byId=id=>typeof document!=="undefined"&&document.getElementById(id);
 const num=id=>{const e=byId(id);if(!e||!String(e.value).trim())return NaN;return Number(e.value);};
 const sel=id=>{const e=byId(id);return e?e.value:"";};
 const setText=(id,text)=>{const e=byId(id);if(e)e.textContent=text;};
 const show=(id,on)=>{const e=byId(id);if(e)e.hidden=!on;};
 const read=(o,k,d,min,max)=>{const raw=o[k]??d;const n=(typeof raw==="number"||(typeof raw==="string"&&raw.trim()))?Number(raw):NaN;if(!Number.isFinite(n)||n<min||n>max)throw Error("Invalid "+k);return n;};
 const ceil=n=>Math.ceil(n-1e-9);
 function purchase(qty,tier,category){
  const p=tier.product;
  if(!p)return {low:qty*tier.min,high:qty*tier.max};
  const raw=qty/(p.coverage||1),size=p.size||1;
  let units=p.unit===RATES[category].unit&&size===1&&p.coverage===1?raw:ceil(raw);
  if(p.only)units=ceil(units/size)*size;
  if(units>p.stock+1e-9)throw Error("Stock exceeded");
  const packs=size>1?Math.floor(units/size):0,loose=units-packs*size;
  const low=packs*(p.packPrice||0)+loose*p.price;
  return {low,high:low,units,packs,loose,label:(packs?packs+" bundle(s) × "+size+" + "+loose+" loose · ":"")+round(units)+" "+p.unit};
 }
 function estimate(category,inputs) {
  if(inputs&&Object.hasOwn(inputs,"surfaces"))return estimateSurfaces(category,inputs);
  try {
   if(!Object.prototype.hasOwnProperty.call(RATES,category))return null;
   const r=RATES[category], key=inputs.tier??"standard";
   if(!Object.prototype.hasOwnProperty.call(r.tiers,key))return null;
   const tier=r.tiers[key], L=read(inputs,"length",NaN,.01,1000), W=category==="wall-panel"?0:read(inputs,"width",NaN,.01,1000), H=["wallpaper","wall-panel"].includes(category)?read(inputs,"height",9,.01,100):0, waste=(tier.wastage??read(inputs,"wastage",10,0,100))/100;
   let qty,qtyLabel,area,detail="", measurement={};
   switch(category){
    case "wallpaper":{
     const width=read(inputs,"rollWidth",53,1,300)/100, length=read(inputs,"rollLength",10,.1,100), repeat=read(inputs,"repeat",0,0,300)/100, trim=read(inputs,"trim",10,0,100)/100;
     area=2*(L+W)*H;const openings=read(inputs,"openings",0,0,area);const raw=H*.3048+trim, drop=repeat>0?ceil(raw/repeat)*repeat:raw;
     const per=Math.floor((length+1e-9)/drop);if(per<1)return null;
     const strips=2*(ceil(L*.3048/width)+ceil(W*.3048/width));
     qty=ceil(ceil(strips*(1+waste))/per);qtyLabel=qty+" rolls";
     measurement={baseDrops:strips,requiredDrops:ceil(strips*(1+waste)),dropsPerRoll:per,dropLength:round(drop),baseRolls:ceil(strips/per)};
     detail=stripText(strips,per,drop,openings);break;
    }
    case "flooring":{
     area=L*W;const pack=read(inputs,"packArea",0,0,1000), cut=area*(1+waste);
     qty=pack>0?ceil(cut/pack)*pack:ceil(cut);
     qtyLabel=pack>0?ceil(cut/pack)+" packs ("+round(qty)+" sq.ft)":qty+" sq.ft";break;
    }
    case "wall-panel":{
     area=L*H;const pw=read(inputs,"panelWidth",0,0,100),ph=read(inputs,"panelHeight",0,0,100);
     if((pw===0)!==(ph===0))return null;
     if(pw>0){if(ph<H)return null;const n=ceil(ceil(L/pw)*(1+waste));qty=n*pw*ph;qtyLabel=n+" panels ("+round(qty)+" sq.ft stock)";}
     else{qty=ceil(area*(1+waste));qtyLabel=qty+" sq.ft";}break;
    }
    case "blinds":{
     const count=read(inputs,"qty",1,1,10000);if(!Number.isInteger(count))return null;
     const minimum=read(inputs,"minimumArea",0,0,10000);area=L*W*count;qty=Math.max(L*W,minimum)*count;qtyLabel=round(qty)+" billable sq.ft ("+count+" windows)";break;
    }
    case "curtains":{
     const fullness=read(inputs,"fullness",2,1,4),fw=read(inputs,"fabricWidth",0,0,100),hem=read(inputs,"hem",0,0,10);
     area=L*W*fullness;
     if(fw>0){const panels=ceil(L*fullness/fw);qty=panels*fw*(W+hem);qtyLabel=panels+" fabric drops ("+round(qty)+" sq.ft)";}
     else{qty=L*fullness*(W+hem);qtyLabel=round(qty)+" sq.ft fabric";}break;
    }
    case "ceiling":area=L*W;qty=area;qtyLabel=round(qty)+" sq.ft ceiling";break;
    case "moulding":{
     area=2*(L+W);const extra=read(inputs,"extraLength",0,0,10000),stock=read(inputs,"stockLength",0,0,100),total=(area+extra)*(1+waste);
     qty=stock>0?ceil(total/stock)*stock:ceil(total);
     qtyLabel=stock>0?ceil(total/stock)+" lengths ("+round(qty)+" ft)":qty+" ft";break;
    }
   }
   const extraMin=read(inputs,"extraMin",0,0,1e9),extraMax=read(inputs,"extraMax",extraMin,extraMin,1e9);
   const order=purchase(qty,tier,category),matMin=order.low,matMax=order.high,installPct=tier.installPct??r.installPct,installMin=matMin*installPct,installMax=matMax*installPct,totalMin=matMin+installMin+extraMin,totalMax=matMax+installMax+extraMax;
   if(!Number.isFinite(totalMax)||qty<=0)return null;
   if(order.label)qtyLabel=order.label+" ("+qtyLabel+")";
   return {order,qty,qtyLabel,area,detail,measurement,tier,installPct,wastage:waste*100,matMin,matMax,installMin,installMax,extraMin,extraMax,totalMin,totalMax};
  }catch(e){return null;}
 }

 // Selected surfaces use actual dimensions; identical material specification per category.
 function estimateSurfaces(category,inputs){
  try{
   const surfaces=inputs.surfaces;
   if(!Array.isArray(surfaces)||!surfaces.length||surfaces.length>20||!Object.hasOwn(RATES,category))return null;
   const base={...inputs};delete base.surfaces;
   const normalized=surfaces.map(x=>{
    if(!x||typeof x!=='object'||Array.isArray(x))throw Error('Invalid surface');
    const length=read(x,'length',NaN,.01,1000);
    const width=['flooring','ceiling','blinds','curtains'].includes(category)?read(x,'width',NaN,.01,1000):0;
    const height=['wallpaper','wall-panel'].includes(category)?read(x,'height',NaN,.01,100):0;
    const openings=['wallpaper','wall-panel'].includes(category)?read(x,'openings',0,0,length*height):0;
    return {length,width,height,openings,...(typeof x.label==='string'?{label:x.label.slice(0,40)}:{})};
   });
   const tier=RATES[category].tiers[base.tier??'standard'];
   if(!tier||!Object.hasOwn(RATES[category].tiers,base.tier??'standard'))return null;
   const waste=(tier.wastage??read(base,'wastage',10,0,100))/100,extraMin=read(base,'extraMin',0,0,1e9),extraMax=read(base,'extraMax',extraMin,extraMin,1e9);
   const sum=(a,f)=>a.reduce((n,x)=>n+f(x),0);
   let area=0,qty=0,qtyLabel='',measurement={},detail='',rows=[];
   if(category==='wallpaper'){
    const rw=read(base,'rollWidth',53,1,300)/100,rl=read(base,'rollLength',10,.1,100),repeat=read(base,'repeat',0,0,300)/100,trim=read(base,'trim',10,0,100)/100;
    const groups=new Map();
    for(const x of normalized){
     const raw=x.height*.3048+trim,drop=repeat>0?ceil(raw/repeat)*repeat:raw,per=Math.floor((rl+1e-9)/drop);
     if(per<1)return null;
     const drops=ceil(x.length*.3048/rw),key=drop.toFixed(9);
     const g=groups.get(key)||{dropLength:drop,dropsPerRoll:per,baseDrops:0};g.baseDrops+=drops;groups.set(key,g);
     rows.push({...x,area:x.length*x.height,drops});
    }
    const groupRows=[...groups.values()].map(g=>({...g,requiredDrops:ceil(g.baseDrops*(1+waste)),baseRolls:ceil(g.baseDrops/g.dropsPerRoll),rolls:ceil(ceil(g.baseDrops*(1+waste))/g.dropsPerRoll)}));
    area=sum(rows,x=>x.area);qty=sum(groupRows,x=>x.rolls);qtyLabel=qty+' rolls';
    measurement={baseDrops:sum(groupRows,x=>x.baseDrops),requiredDrops:sum(groupRows,x=>x.requiredDrops),baseRolls:sum(groupRows,x=>x.baseRolls),dropsPerRoll:groupRows.length===1?groupRows[0].dropsPerRoll:null,dropLength:groupRows.length===1?round(groupRows[0].dropLength):null,groups:groupRows};
    detail='Full-height drops grouped by cut length; no opening deduction or mixed-length offcut reuse.';
   }else if(category==='moulding'){
    area=sum(normalized,x=>x.length);const extra=read(base,'extraLength',0,0,10000),stock=read(base,'stockLength',0,0,100),cut=(area+extra)*(1+waste);
    qty=stock>0?ceil(cut/stock)*stock:ceil(cut);qtyLabel=stock>0?ceil(cut/stock)+' lengths ('+round(qty)+' ft)':qty+' ft';
    rows=normalized.map(x=>({...x,area:x.length}));detail='Selected horizontal trim runs; custom frames require extra trim length.';
   }else if(category==='flooring'||category==='ceiling'){
    rows=normalized.map(x=>({...x,area:x.length*x.width}));area=sum(rows,x=>x.area);
    if(category==='flooring'){const pack=read(base,'packArea',0,0,1000),cut=area*(1+waste);qty=pack>0?ceil(cut/pack)*pack:ceil(cut);qtyLabel=pack>0?ceil(cut/pack)+' packs ('+round(qty)+' sq.ft)':qty+' sq.ft';}
    else{qty=area;qtyLabel=round(qty)+' sq.ft ceiling';}
   }else if(category==='wall-panel'){
    const pw=read(base,'panelWidth',0,0,100),ph=read(base,'panelHeight',0,0,100);
    if((pw===0)!==(ph===0)||pw>0&&normalized.some(x=>x.height>ph))return null;
    rows=normalized.map(x=>({...x,area:x.length*x.height,...(pw>0?{panels:ceil(x.length/pw)}:{})}));
    area=sum(rows,x=>x.area);
    if(pw>0){const n=ceil(sum(rows,x=>x.panels)*(1+waste));qty=n*pw*ph;qtyLabel=n+' panels ('+round(qty)+' sq.ft stock)';}
    else{qty=ceil(area*(1+waste));qtyLabel=qty+' sq.ft';}
   }else if(category==='blinds'||category==='curtains'){
    rows=normalized.map(x=>{const r=estimate(category,{...base,...x,qty:1,extraMin:0,extraMax:0});if(!r)throw Error('Invalid window');return {...x,area:r.area,qty:r.qty};});
    area=sum(rows,x=>x.area);qty=sum(rows,x=>x.qty);qtyLabel=round(qty)+(category==='blinds'?' billable sq.ft':' sq.ft fabric')+' ('+rows.length+' windows)';
   }else return null;
   const order=purchase(qty,tier,category),matMin=order.low,matMax=order.high,installPct=tier.installPct??RATES[category].installPct,installMin=matMin*installPct,installMax=matMax*installPct;
   const totalMin=matMin+installMin+extraMin,totalMax=matMax+installMax+extraMax;
   if(!Number.isFinite(totalMax)||qty<=0)return null;
   const openings=sum(normalized,x=>x.openings);
   if(order.label)qtyLabel=order.label+" ("+qtyLabel+")";
   return {order,qty,qtyLabel,area,detail,measurement,tier,installPct,wastage:waste*100,matMin,matMax,installMin,installMax,extraMin,extraMax,totalMin,totalMax,surfaces:rows,openings,netArea:area-openings};
  }catch(e){return null;}
 }

 function round(n){return Math.round(n*100)/100;}
 function stripText(s,p,d,o){return s+" full drops; "+p+" per roll; "+round(d)+" m per matched drop. "+(o>0?"Openings recorded, but not deducted from full-drop purchasing estimate. ":"")+"Straight match; offcut reuse and half-drop patterns require a layout check.";}
 function run(category,inputs,ids){const r=estimate(category,inputs);show(ids.box,!!r);if(!r)return null;setText(ids.qty,r.qtyLabel);setText(ids.tierLabel,r.tier.label);setText(ids.material,fmtPKR(r.matMin)+" – "+fmtPKR(r.matMax));setText(ids.install,fmtPKR(r.installMin)+" – "+fmtPKR(r.installMax));setText(ids.total,fmtPKR(r.totalMin)+" – "+fmtPKR(r.totalMax));setText(ids.detail,r.detail);return r;}
 function estimateRoom(categories,inputs){
  const allowed=["wallpaper","flooring","ceiling","moulding"];
  if(!Array.isArray(categories)||!categories.length||new Set(categories).size!==categories.length)return null;
  const rows=[];
  for(const category of categories){
   if(!allowed.includes(category))return null;
   const r=estimate(category,{...inputs,...(inputs.options?.[category]||{})});
   if(!r)return null;
   rows.push({category,...r});
  }
  return {rows,totalMin:rows.reduce((sum,r)=>sum+r.totalMin,0),totalMax:rows.reduce((sum,r)=>sum+r.totalMax,0)};
 }
 return {RATES,fmtPKR,waLink,num,sel,setText,show,estimate,estimateRoom,run};
}
// Static, reviewed settings travel with the published page.
if (typeof document !== 'undefined') {
 const config=document.getElementById('wf-pricing');
 if(config){
  const {rates,products}=JSON.parse(config.textContent);
  for(const row of rates){
   Object.assign(RATES[row.category].tiers[row.tier],row);
  }
  for(const product of products){
   const tiers=RATES[product.category].tiers;
   tiers[product.key]={...tiers[product.tier],min:product.price,max:product.price,
     label:product.name+' · '+product.sku,product};
  }
 }
}
const api=createAPI(RATES); if(typeof module==="object"&&module.exports)module.exports=api; if(typeof window!=="undefined")window.WFCalc=api;
})();

