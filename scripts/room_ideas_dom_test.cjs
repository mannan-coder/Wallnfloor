const vm = require("node:vm");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const path = require("node:path");
const root = path.join(__dirname, "..");
const js = fs.readFileSync(path.join(root,"assets/js/room-ideas.js"),"utf8");
class El {
  constructor(dataset={}) { this.dataset=dataset;this.hidden=false;this.children=[];this.listeners={};this.attrs={};this.value="";this.textContent="";this.classList={toggle:()=>{}}; }
  append(...nodes){ for(const n of nodes){if(n.parentElement)n.parentElement.children=n.parentElement.children.filter(i=>i!==n);this.children.push(n);n.parentElement=this;} }
  addEventListener(event,fn){this.listeners[event]=fn;}
  dispatch(event){this.listeners[event]?.({preventDefault(){}});}
  setAttribute(k,v){this.attrs[k]=v;}
  removeAttribute(k){delete this.attrs[k];}
  replaceChildren(...nodes){this.children=[];this.append(...nodes);}
  reportValidity(){return true;}
}
const parent=new El(),cards=[53030,14800,1440,61660,21500,19600,35200,30720,33000].map((n,i)=>{let e=new El({budgetMin:String(n),style:i===1||i===2?"Minimalist":i===4?"Classic":"Warm modern",order:String(i)});e.id="room-category-"+i;return e;});
parent.append(...cards);
const categories=["room-collection",...cards.map(c=>c.id)].map(id=>new El({roomFilter:id}));
const ids={};["wf-room-budget","wf-room-style","wf-room-sort","wf-room-reset","wf-room-empty","wf-room-count"].forEach(k=>ids[k]=new El());
ids["wf-room-budget"].value=ids["wf-room-style"].value="all";ids["wf-room-sort"].value="default";
const bar=new El(),doc={documentElement:new El(),querySelectorAll:s=>s.includes("data-room-filter")?categories:s.includes("room-category")?cards:[],querySelector:s=>s.includes("filterbar")?bar:null,getElementById:k=>ids[k]};
vm.runInNewContext(js,{document:doc,location:{hash:""},history:{replaceState(){}},window:{addEventListener(){}}});
let visible=()=>parent.children.filter(c=>!c.hidden);
assert.equal(visible().length,9);
ids["wf-room-budget"].value="25000";ids["wf-room-budget"].dispatch("change");assert.equal(visible().length,4);
ids["wf-room-style"].value="Minimalist";ids["wf-room-style"].dispatch("change");assert.equal(visible().length,2);
ids["wf-room-sort"].value="low";ids["wf-room-sort"].dispatch("change");assert.equal(visible()[0].id,"room-category-2");
ids["wf-room-reset"].dispatch("click");assert.equal(visible().length,9);
categories[2].dispatch("click");assert.equal(visible()[0].id,"room-category-1");assert.equal(visible().length,1);
const host=new El();
const rows=[["Non-woven wallpaper","4 rolls"],["Blackout curtains","24 sq ft"]].map(row=>({cells:row.map(textContent=>({textContent}))}));
const doc2={querySelectorAll:s=>s.includes("tbody")?rows:[],querySelector:s=>s.includes("local-budget")?host:null,createElement:t=>Object.assign(new El(),{tagName:t})};
vm.runInNewContext(js,{document:doc2});
const form=host.children[0];const numbers=form.children.filter(n=>n.tagName==="label").map(n=>n.children[0]).filter(n=>n.type==="number");
["4","25","24","5","10","20","0"].forEach((v,i)=>numbers[i].value=v);
form.dispatch("submit");const output=form.children.find(n=>n.tagName==="output");
assert.equal(output.children[2].textContent,"Planning total: PKR 250.00");
form.dispatch("input");assert.equal(output.children.length,0);
const contact=fs.readFileSync(path.join(root,"contact-us.html"),"utf8");
const prefill=contact.match(/<script>(\(\(\)=>\{const ideas=.*?\}\)\(\);)<\/script>/s)[1];
const input=new El(),interest=new El();
vm.runInNewContext(prefill,{URLSearchParams,location:{search:"?roomIdea=minimalist-bedroom"},document:{getElementById:k=>k.endsWith("message")?input:interest}});
assert.match(input.value,/Calm minimalist bedroom/);
assert.equal(interest.value,"Complete interiors");
console.log("PASS: room type, budget, style, sorting, reset, supplier calculation, and quote prefill");
