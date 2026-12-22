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
   assert.equal(scripts.length,Number(permitted||(state==='reviewed'&&choice!=='essential')))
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
async function region(mode){
 const scripts=[],notice={},requests=[]
 const ctx={URL,AbortController,setTimeout,clearTimeout,navigator:{globalPrivacyControl:mode==='gpc'},
 location:new URL('https://www.wallnfloor.com/?phone=secret'),
 localStorage:{getItem:()=>null},addEventListener(){},
 document:{readyState:'loading',addEventListener(){},querySelector:s=>s.startsWith('#')&&mode!=='closed'?notice:null,
 createElement:()=>({}),head:{appendChild:s=>scripts.push(s.src)}},
 fetch:async(url,opts)=>{
  requests.push(url)
  assert.equal(opts.credentials,'omit')
  if(mode==='failure')throw Error()
  return {ok:mode!=='404',headers:{get:()=>mode==='html'?'text/html':'application/json'},json:async()=>({limited:mode!=='unknown'})}
 }}
 ctx.window=ctx
 vm.createContext(ctx)
 vm.runInContext(source.replace('async function checkRegion(){','window.run=checkRegion;window.choose=apply;async function checkRegion(){'),ctx)
 const pending=ctx.run()
 if(mode==='reject')ctx.choose('essential')
 if(mode==='accept')ctx.choose('analytics')
 await pending
 assert.equal(requests.length,mode==='gpc'?0:1)
 assert.equal(scripts.length,Number(['pk','accept'].includes(mode)))
 if(mode==='pk'){
  assert.match(notice.textContent,/Limited measurement/)
  assert.equal(ctx.WFTrack('phone_click'),false)
  assert.equal(ctx.dataLayer.some(x=>x[2]?.analytics_storage==='granted'),false)
  ctx.choose('analytics')
  assert.equal(scripts.length,1)
 }
 assert.ok(!JSON.stringify(ctx.dataLayer).includes('secret'))
}
Promise.all(['pk','accept','reject','unknown','closed','html','404','failure','gpc'].map(region)).then(()=>console.log('9 region cases passed'))
