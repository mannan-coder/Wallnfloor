const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const cases = {
  'ps-solid-panel': ['run', [3000,100,10], '30 full-height runs; 33 including spare allowance.'],
  '3d-wall-panel': ['sheet', [3000,2500,500,500,10], '30 units before spare; 33 including spare.'],
  'pu-panel': ['sheet', [3000,2400,600,1200,10], '10 units before spare; 11 including spare.'],
  'marble-sheet': ['sheet', [3000,2400,1219,2438,10], '3 units before spare; 4 including spare.'],
  'bamboo-charcoal-sheets': ['sheet', [3000,2400,1220,2440,10], '3 units before spare; 4 including spare.'],
  'composite-cladding': ['run', [3000,150,10], '20 full-height runs; 22 including spare allowance.'],
  'fluted-wall-panels': ['run', [3000,150,10], '20 full-height runs; 22 including spare allowance.'],
  'wooden-wall-panels': ['run', [3000,600,10], '5 full-height runs; 6 including spare allowance.'],
  'charcoal-panels': ['run', [3000,150,10], '20 full-height runs; 22 including spare allowance.'],
  'tv-wall-panels': ['final', [3600,2000], '800 mm per side bay.'],
  'waterproof-panels': ['final', [3000,2400,600,2400,10], '5 units; 6 including spare.'],
  'classic-wall-frames': ['final', [1200,1600,2,10], '11.20 m outer perimeter; 12.32 m including allowance.']
};
function scripts(html) {
  return [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
}
function calculator(html, kind, values) {
  const source = scripts(html).find(s=>s.includes(kind==='run' ? "const ids=['wf-run-wall'" : kind==='sheet' ? "querySelector('.wf-sheet-planner')" : "querySelector('.wf-final-planner')"));
  assert(source, 'calculator script exists');
  const inputs = values.map((n)=>({value:String(n),validity:{valid:true},closest:()=>true}));
  const output = {};
  const holder = {querySelectorAll:()=>inputs,querySelector:()=>output};
  const ids = {'wf-run-wall':inputs[0],'wf-run-width':inputs[1],'wf-run-spare':inputs[2],'wf-run-result':output};
  let onInput; vm.runInNewContext(source,{document:{querySelector:()=>holder,getElementById:id=>ids[id],addEventListener(type,fn){if(type==='input')onInput=fn;}},window:{addEventListener(){}},Number,Math}); inputs.forEach(x=>x.change=()=>onInput({target:x}));
  return {output,inputs,set(v){v.forEach((n,i)=>{inputs[i].value=String(n);inputs[i].validity.valid=true;});inputs[0].change();}};
}
function gallery(html,page) {
  const source=scripts(html).find(s=>s.includes("getElementById('wf-product-image')"));
  assert(source,'independent gallery script');
  const mk=i=>({dataset:{index:String(i)},attrs:{},setAttribute(k,v){this.attrs[k]=v;},closest(){return this;}});
  const buttons=[4,0,1,2,3,0,1,2,3].map(mk),photo={},caption={},quote={};
  let click;
  vm.runInNewContext(source,{document:{getElementById:id=>({'wf-product-image':photo,'pdp-gallery-caption':caption,'pvc-quote-link':quote})[id],querySelectorAll:()=>buttons,addEventListener(type,fn,capture){assert.equal(type,'click');assert.equal(capture,true);click=fn;}},Number,String,encodeURIComponent});
  const select=b=>click({target:b,preventDefault(){},stopPropagation(){}});
  const selected=[];
  for(let i=1;i<=4;i++){
    select(buttons[i]);
    assert.equal(buttons[i].attrs['aria-pressed'],'true');
    assert.equal(buttons[i+4].attrs['aria-pressed'],'true');
    assert(decodeURIComponent(quote.href).includes('finish preference:'));
    assert.equal(photo.src,'assets/'+page+'-finish-'+i+'.webp');
    selected.push(photo.src);
    assert(html.includes('src="'+photo.src+'"'));
  }
  assert.equal(new Set(selected).size,4);
  select(buttons[0]);
  assert.equal(photo.src,'assets/'+page+'-sample-collection.webp');
  assert(!decodeURIComponent(quote.href).includes('finish preference:'));
}
for(const [page,[kind,values,expected]] of Object.entries(cases)){
  const html=fs.readFileSync(path.join(root,page+'.html'),'utf8');
  const holder=kind==='run'?'id="wf-inline-quantity"':kind==='sheet'?'class="wf-sheet-planner"':'class="wf-final-planner"';
  assert(html.includes(holder),page+' visible calculator controls');
  const c=calculator(html,kind,values);
  assert.equal(c.output.textContent,expected,page+' default');
  c.inputs[0].validity.valid=false;c.inputs[0].change();
  assert.match(c.output.textContent,/Enter valid/);
  if(kind==='run'){c.set([10000,100,10]);assert.equal(c.output.textContent,'100 full-height runs; 110 including spare allowance.');c.set([10000,100,0]);assert.equal(c.output.textContent,'100 full-height runs; 100 including spare allowance.');}
  if(kind==='sheet'||page==='waterproof-panels'){c.set([1000,1000,100,100,10]);assert.match(c.output.textContent,/100 units(?: before spare)?; 110 including spare/);c.set([1000,1000,100,100,0]);assert.match(c.output.textContent,/100 units(?: before spare)?; 100 including spare/);}
  if(page==='tv-wall-panels'){c.set([1000,1200]);assert.match(c.output.textContent,/must not exceed/);}
  if(page==='classic-wall-frames'){assert(!html.includes('href="wall-panel-calculator.html">Calculate quantity'));assert(html.includes('href="moulding-calculator.html">Calculate quantity'));}
  gallery(html,page);
  const url='https://www.wallnfloor.com/assets/'+page+'-sample-collection.webp';
  assert(html.includes('property="og:image" content="'+url+'"'));
  assert(html.includes('name="twitter:image" content="'+url+'"'));
  console.log(page+': calculator, gallery and social preview checks passed');
}
