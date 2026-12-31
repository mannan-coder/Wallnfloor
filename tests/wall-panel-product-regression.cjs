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
function gallery(html,page) {
  const source=scripts(html).find(s=>s.includes("getElementById('wf-product-image')"));
  assert(source,'independent gallery script');
  const mk=i=>({dataset:{index:String(i)},attrs:{},setAttribute(k,v){this.attrs[k]=v;},closest(){return this;}});
  const buttons=[4,0,1,2,3,0,1,2,3].map(mk),photo={srcset:'old-responsive.webp',sizes:'100vw',removeAttribute(k){delete this[k];}},caption={},quote={};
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
    assert.equal(photo.srcset,undefined,'stale responsive source cleared');
    assert.equal(photo.sizes,undefined,'stale responsive sizes cleared');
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
  assert(!/<(?:div|section|form)\b[^>]*(?:id="wf-inline-quantity"|class="[^"]*wf-(?:sheet|final)-planner)/i.test(html),page+' no inline calculator');
  assert(html.includes('id="wf-detail-planning"'),page+' quantity and budget guidance');
  assert(html.includes('href="interior-cost-calculator.html"'),page+' separate estimate link');
  gallery(html,page);
  const url='https://www.wallnfloor.com/assets/'+page+'-sample-collection.webp';
  assert(html.includes('property="og:image" content="'+url+'"'));
  assert(html.includes('name="twitter:image" content="'+url+'"'));
  console.log(page+': quantity guidance, gallery and social preview checks passed');
}
