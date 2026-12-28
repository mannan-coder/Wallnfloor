/* Regression: the raw template is present when scripts run; React mounts/replaces it later. */
const vm = require("node:vm");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const path = require("node:path");
const root = path.join(__dirname, "..");
const js = fs.readFileSync(path.join(root,"assets/js/room-ideas.js"),"utf8");
const contactJs = fs.readFileSync(path.join(root,"assets/js/brand-contact.js"),"utf8");
class El {
 constructor(tag="div", id="", dataset={}) {
  this.tagName=tag.toLowerCase();this.id=id;this.dataset=dataset;this.hidden=false;this.disabled=false;
  this.children=[];this.listeners={};this.attrs={};this.value="";this.textContent="";this.className="";
  this.classList={toggle:(c,on)=>{const set=new Set(this.className.split(" ").filter(Boolean));on?set.add(c):set.delete(c);this.className=[...set].join(" ");}};
 }
 append(...nodes){for(const n of nodes){if(n.parentElement)n.parentElement.children=n.parentElement.children.filter(i=>i!==n);this.children.push(n);n.parentElement=this;}}
 addEventListener(k,fn){(this.listeners[k]??=[]).push(fn);}
 dispatch(k,target=this){for(const fn of this.listeners[k]||[])fn({target,preventDefault(){}});}
 setAttribute(k,v){this.attrs[k]=v;}
 removeAttribute(k){delete this.attrs[k];}
 replaceChildren(...nodes){for(const n of this.children)n.parentElement=null;this.children=[];this.append(...nodes);}
 reportValidity(){return true;}
 contains(node){return node===this||this.children.some(n=>n.contains(node));}
 matches(s){
  if(s==="main")return this.tagName==="main";
  if(s==="x-dc,template,noscript")return ["x-dc","template","noscript"].includes(this.tagName);
  if(s===".wf-room-filterbar"||s===".wf-local-budget")return this.className.split(" ").includes(s.slice(1));
  if(s==="[data-room-filter]")return "roomFilter" in this.dataset;
  if(s==="[data-local-budget]")return "localBudget" in this.dataset;
  if(s.includes(".wf-hub-card"))return this.className.includes("wf-hub-card")&&this.id.startsWith("room-category-");
  if(s[0]==="#")return this.id===s.slice(1);
  return false;
 }
 closest(s){return this.matches(s)?this:this.parentElement?.closest(s)||null;}
 querySelectorAll(s){return this.children.flatMap(n=>[...(n.matches(s)?[n]:[]),...n.querySelectorAll(s)]);}
 querySelector(s){return this.querySelectorAll(s)[0]||null;}
}
function harness(code, search=""){
 const body=new El("body"),doc=new El("document"),html=new El("html");
 doc.append(body);doc.body=body;doc.documentElement=html;doc.readyState="interactive";
 doc.createElement=t=>new El(t);
 const callbacks=[],window=new El("window"),location={hash:"",search};
 const observer=class {constructor(fn){this.fn=fn;}observe(){callbacks.push(this.fn);}};
 const queue=[];const flush=()=>{callbacks.forEach(fn=>fn());while(queue.length)queue.shift()();};
 vm.runInNewContext(code,{document:doc,location,history:{replaceState(_,__,hash){location.hash=hash;}},window,MutationObserver:observer,requestAnimationFrame:fn=>queue.push(fn),URLSearchParams});
 return {body,doc,window,flush};
}
const buildCollection=()=> {
 const main=new El("main"),bar=new El("div"),grid=new El("div"),nav=new El("nav");
 bar.className="wf-room-filterbar";bar.hidden=true;
 const fields={};
 for(const [id,value] of [["wf-room-budget","all"],["wf-room-style","all"],["wf-room-sort","default"],["wf-room-reset",""]]){
  const e=new El(id.endsWith("reset")?"button":"select",id);e.value=value;e.disabled=true;bar.append(e);fields[id]=e;
 }
 const cards=[53030,14800,1440,61660,21500,19600,35200,30720,33000].map((n,i)=>{
  let el=new El("a","room-category-"+i,{budgetMin:String(n),style:i===1||i===2?"Minimalist":i===4?"Classic":"Warm modern",order:String(i)});el.className="wf-hub-card";return el;
 });
 grid.append(...cards);
 const categories=["room-collection",...cards.map(c=>c.id)].map(id=>new El("a","",{roomFilter:id}));
 nav.append(...categories);
 const count=new El("p","wf-room-count"),empty=new El("p","wf-room-empty");count.textContent="9 room ideas";empty.hidden=true;
 main.append(nav,bar,count,empty,grid);
 return {main,bar,fields,grid,count,empty,categories};
};
const h=harness(js);
const raw=new El("x-dc"),first=buildCollection();
raw.append(first.main);h.body.append(raw);h.flush();
assert.equal(first.bar.hidden,true,"raw template must not be initialized");
assert.equal(first.fields["wf-room-budget"].disabled,true);
const actual=buildCollection();h.body.replaceChildren(actual.main);h.flush();
assert.equal(actual.bar.hidden,false,"rendered controls become visible");
assert.equal(actual.fields["wf-room-budget"].disabled,false);
const visible=c=>c.grid.children.filter(n=>!n.hidden);
assert.equal(visible(actual).length,9);
actual.fields["wf-room-budget"].value="25000";h.doc.dispatch("change",actual.fields["wf-room-budget"]);assert.equal(visible(actual).length,4);
actual.fields["wf-room-style"].value="Minimalist";h.doc.dispatch("change",actual.fields["wf-room-style"]);assert.equal(visible(actual).length,2);
actual.fields["wf-room-sort"].value="low";h.doc.dispatch("change",actual.fields["wf-room-sort"]);assert.equal(visible(actual)[0].id,"room-category-2");
const replacement=buildCollection();h.body.replaceChildren(replacement.main);h.flush();
assert.equal(visible(replacement).length,2);assert.equal(visible(replacement)[0].id,"room-category-2");assert.equal(replacement.bar.hidden,false);
assert.equal(replacement.fields["wf-room-budget"].value,"25000");assert.equal(h.doc.listeners.change.length,1);
h.doc.dispatch("click",replacement.fields["wf-room-reset"]);assert.equal(visible(replacement).length,9);
h.doc.dispatch("click",replacement.categories[2]);assert.equal(visible(replacement)[0].id,"room-category-1");assert.equal(visible(replacement).length,1);
h.flush();h.flush();assert.equal(visible(replacement).length,1);

const d=harness(js);const detail=new El("main"),host=new El("div","",{localBudget:""});
const rows=[["Non-woven wallpaper","4 rolls"],["Blackout curtains","24 sq ft"]].map(row=>({cells:row.map(textContent=>({textContent}))}));
const originalQuery=detail.querySelectorAll.bind(detail);
detail.querySelectorAll=s=>s.includes("tbody")?rows:originalQuery(s);
detail.append(host);d.body.append(detail);d.flush();d.flush();
assert.equal(host.children.length,1,"only one estimate form after repeated mounts");
const form=host.children[0];const numbers=form.children.filter(n=>n.tagName==="label").map(n=>n.children[0]).filter(n=>n.type==="number");
["4","25","24","5","10","20","0"].forEach((v,i)=>numbers[i].value=v);
form.dispatch("submit");const output=form.children.find(n=>n.tagName==="output");
assert.equal(output.children[2].textContent,"Planning total: PKR 250.00");
form.dispatch("input");assert.equal(output.children.length,0);

const contact=harness(contactJs,"?roomIdea=minimalist-bedroom");
const cform=new El("form","wf-brand-enquiry-form"),message=new El("textarea","wf-enquiry-message"),interest=new El("select","wf-enquiry-interest");
cform.append(message,interest);contact.body.append(cform);contact.flush();
assert.match(message.value,/Calm minimalist bedroom/);
assert.equal(interest.value,"Complete interiors");
message.value="My own text";contact.flush();assert.equal(message.value,"My own text");
console.log("PASS: raw template ignored; rendered filters enabled, sorting/reset and replacement verified; supplier estimate and quotation prefill verified");
