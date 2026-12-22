// Run with node tests/measurement.cjs. No network or production hits.
const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs')
const raw=fs.readFileSync(require('node:path').join(__dirname,'../gtm-config.js'),'utf8')
// Run the fallback branch without a network or a real DOM.
const source=raw
const fallback=source.replace('let started=false,productSent=false;', 'let started=false,productSent=false;localControls();')
let tests=0
for(const state of ['default','bare','gpc','local']){
 for(const choice of [null,'essential','analytics','expired']){
  for(const referrer of ['https://www.google.com/search?q=private','', 'javascript:void(0)']){
   const scripts=[]
   const origin=state==='local'?'http://127.0.0.1':state==='bare'?'https://wallnfloor.com':'https://www.wallnfloor.com'
   const ctx={
    navigator:{globalPrivacyControl:state==='gpc'},location:new URL(origin+'/blog.html?private=yes'),URL,
    document:{
     querySelector(){return null},
     referrer,readyState:'loading',addEventListener(){},createElement(){return {}},
     head:{appendChild(el){scripts.push(el.src)}}
    },
    localStorage:{getItem(){return JSON.stringify(choice==='expired'?{choice:'analytics',at:0}:{choice,at:Date.now()})}},
    addEventListener(){}
   }
   ctx.window=ctx
   vm.runInNewContext(fallback,ctx)
   vm.runInNewContext(fallback,ctx)
   const permitted=choice==='analytics'&&state!=='local'
   assert.equal(scripts.length,Number(permitted||(['default','bare'].includes(state)&&choice!=='essential')))
   assert.equal(ctx.dataLayer[0][2].analytics_storage,'denied')
   assert.equal(ctx.dataLayer[0][0],'consent')
   for(const command of ctx.dataLayer.filter(x=>x[0]==='consent')){
    for(const key of ['ad_storage','ad_user_data','ad_personalization'])assert.equal(command[2][key],'denied')
    if(!permitted)assert.equal(command[2].analytics_storage,'denied')
   }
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
// Exercise the same consent transitions used by the live controls, without Google.
for(const host of ['www.wallnfloor.com','wallnfloor.com']){
 for(const path of ['/','/blog.html','/interior-cost-calculator.html']){
  const scripts=[]
  const ctx={navigator:{},URL,location:new URL('https://'+host+path+'?text=secret&utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design&fbclid=secret&utm_term=secret#fragment'),
   localStorage:{getItem:()=>null},addEventListener(){},
   document:{querySelector:()=>null,readyState:'loading',addEventListener(){},createElement:()=>({}),head:{appendChild:s=>scripts.push(s.src)}}}
  ctx.window=ctx
  vm.runInNewContext(fallback.replace('function apply(value){','window.change=apply;function apply(value){'),ctx)
  assert.equal(scripts.length,1)
  assert.equal(ctx.WFTrack('get_quote_click'),false)
  const expected='https://'+host+path+'?utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design'
  assert.equal(ctx.dataLayer.find(x=>x[1]?.page_location)[1].page_location,expected)
  ctx.change('analytics')
  assert.equal(ctx.WFTrack('get_quote_click'),true)
  ctx.change('essential')
  assert.equal(ctx.WFTrack('get_quote_click'),false)
  assert.equal(scripts.length,1)
  assert.equal(ctx.dataLayer.filter(x=>x[0]==='consent').map(x=>x[2].analytics_storage).join(','),'denied,granted,denied')
  assert.ok(!JSON.stringify(ctx.dataLayer).includes('secret'))
 }
}
console.log('6 consent transition cases passed')
function managed(saved,gpc=false){
 const scripts=[]
 const ctx={URL,location:new URL('https://www.wallnfloor.com/blog.html'),navigator:{globalPrivacyControl:gpc},addEventListener(){},
 localStorage:{getItem:()=>JSON.stringify({at:Date.now(),choice:saved})},
 document:{body:{},cookie:'',readyState:'loading',addEventListener(){},getElementById(){return null},querySelector(){return null},head:{appendChild:s=>scripts.push(s)},createElement:()=>({})}}
 ctx.window=ctx
 vm.runInNewContext(raw.replace('let started=false,productSent=false;', 'let started=false,productSent=false;startConsent();'),ctx)
 const signal=value=>{
  const fc=ctx.googlefc
  fc.ConsentModePurposeStatusEnum={GRANTED:1,DENIED:2,NOT_APPLICABLE:3,NOT_CONFIGURED:4,UNKNOWN:0}
  fc.getGoogleConsentModeValues=()=>({analyticsStoragePurposeConsentStatus:value})
  fc.callbackQueue[0].CONSENT_MODE_DATA_READY()
 }
 return {ctx,signal,scripts}
}
for(const value of [0,1,2,3,4]){
 const {ctx,signal,scripts}=managed(null)
 assert.equal(scripts.length,1)
 assert.match(scripts[0].src,/adsbygoogle.js/)
 signal(value)
 assert.equal(ctx.WFTrack('get_quote_click'),value===1)
 assert.equal(scripts.length,[1,3].includes(value)?2:1)
 if(value===1){signal(1);assert.equal(scripts.length,2);signal(2);assert.equal(ctx.WFTrack('phone_click'),false)}
}
assert.equal(managed('essential').scripts.length,0)
assert.equal(managed(null,true).scripts.length,0)
const previous=managed('analytics')
assert.equal(previous.ctx.WFTrack('email_click'),false)
previous.signal(3)
assert.equal(previous.ctx.WFTrack('email_click'),true)
const blocked=managed(null)
blocked.scripts[0].onerror()
assert.equal(blocked.ctx.WFTrack('email_click'),false)
console.log('Managed consent callbacks, refusal, withdrawal, GPC, fallback and saved preference passed')

assert.equal(blocked.scripts.length,1)
assert.ok(!raw.includes('openBanner(false)'))
const refused=managed('analytics')
refused.signal(2)
assert.equal(refused.scripts.length,1)
assert.equal(refused.ctx.WFTrack('email_click'),false)
console.log('No automatic local popup, script failure and previous-choice override passed')
