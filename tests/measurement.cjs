// Run with node tests/measurement.cjs. No network or production hits.
const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs')
const source=fs.readFileSync(require('node:path').join(__dirname,'../gtm-config.js'),'utf8')
let tests=0
for(const state of ['default','reviewed','gpc','local']){
 for(const choice of [null,'essential','analytics','expired']){
  for(const referrer of ['https://www.google.com/search?q=private','', 'javascript:void(0)']){
   const scripts=[]
   const origin=state==='local'?'http://127.0.0.1':'https://www.wallnfloor.com'
   const ctx={
    navigator:{globalPrivacyControl:state==='gpc'},location:new URL(origin+'/blog.html?private=yes'),URL,
    document:{
     querySelector(){return state==='default'?null:{content:'advanced-reviewed'}},
     referrer,readyState:'loading',addEventListener(){},createElement(){return {}},
     head:{appendChild(el){scripts.push(el.src)}}
    },
    localStorage:{getItem(){return JSON.stringify(choice==='expired'?{choice:'analytics',at:0}:{choice,at:Date.now()})}},
    addEventListener(){}
   }
   ctx.window=ctx
   vm.runInNewContext(source,ctx)
   vm.runInNewContext(source,ctx)
   const permitted=choice==='analytics'&&state!=='local'
   assert.equal(scripts.length,Number(permitted||state==='reviewed'))
   assert.equal(ctx.dataLayer[0][2].analytics_storage,'denied')
   assert.equal(ctx.WFTrack('calculator_start'),permitted)
   assert.equal(ctx.WFTrack('anything_else'),false)
   if(scripts.length){
    const opts=ctx.dataLayer.find(x=>x[0]==='set'&&typeof x[1]==='object')[1]
    assert.equal(opts.page_referrer,permitted&&referrer.startsWith('https:')?'https://www.google.com/':'')
    assert.equal(opts.page_location,origin+'/blog.html')
    assert.equal(ctx.dataLayer.filter(x=>x.event==='gtm.js').length,1)
   }
   assert.ok(!JSON.stringify(ctx.dataLayer).includes('private'))
   tests++
  }
 }
}
console.log(tests,'consent, privacy and duplicate-load cases passed')
