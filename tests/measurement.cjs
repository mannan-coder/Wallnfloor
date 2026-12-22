const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs')
const src=fs.readFileSync(__dirname+'/../gtm-config.js','utf8')
let n=0
for(const origin of ['https://www.wallnfloor.com','https://wallnfloor.com','http://localhost:8082','https://preview.wallnfloor.com'])
for(const pref of ['new','analytics','essential','gpc','unavailable','broken'])
for(const path of ['/','/blog.html','/interior-cost-calculator.html']){
 const scripts=[],ctx={URL,location:new URL(origin+path+'?utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design&phone=secret#hidden'),navigator:{globalPrivacyControl:pref==='gpc'},
 document:{cookie:'',getElementById(){return null},querySelector(){return null},referrer:'https://google.com/search?q=secret',readyState:'loading',addEventListener(){},createElement(){return {}},head:{appendChild:s=>scripts.push(s.src)}},
 localStorage:{getItem(){if(pref==='unavailable')throw Error();return pref==='broken'?'{':JSON.stringify({choice:pref})}},addEventListener(){}}
 ctx.window=ctx
 vm.runInNewContext(src,ctx);vm.runInNewContext(src,ctx)
 const enabled=pref!=='gpc'&&['https://wallnfloor.com','https://www.wallnfloor.com'].includes(origin)
 assert.equal(scripts.length,Number(enabled))
 assert.equal(ctx.WFTrack('get_quote_click'),false)
 if(enabled){
  assert.match(scripts[0],/adsbygoogle/)
  const fc=ctx.googlefc
  fc.ConsentModePurposeStatusEnum={UNKNOWN:0,GRANTED:1,DENIED:2,NOT_APPLICABLE:3,NOT_CONFIGURED:4}
  const resolve=value=>{fc.getGoogleConsentModeValues=()=>({analyticsStoragePurposeConsentStatus:value});fc.callbackQueue[0].CONSENT_MODE_DATA_READY()}
  for(const val of [0,4,undefined,2]){
   resolve(val)
   assert.equal(scripts.length,1)
   assert.equal(ctx.WFTrack('get_quote_click'),false)
  }
  let tcf
  ctx.__tcfapi=(method,version,cb)=>{tcf=cb}
  fc.callbackQueue[1].CONSENT_API_READY()
  if(path==='/blog.html'){
   tcf({gdprApplies:true},true)
   resolve(3)
   assert.equal(scripts.length,1)
   resolve(1)
  }else resolve(3)
  assert.equal(ctx.WFTrack('get_quote_click'),true)
  resolve(1);resolve(1);resolve(2)
  assert.equal(ctx.WFTrack('get_quote_click'),false)
  assert.equal(scripts.length,2)
 }
 assert.equal(ctx.WFTrack('unknown'),false)
 if(enabled){
  assert.equal(scripts[1],'https://www.googletagmanager.com/gtm.js?id=GTM-MC8M8FPG')
  assert.equal(ctx.dataLayer.filter(e=>e.event==='gtm.js').length,1)
  assert.equal(new Set(ctx.dataLayer[0][2].region).size,32)
  assert.equal(ctx.dataLayer[0][2].analytics_storage,'denied')
  assert.equal(ctx.dataLayer[0][2].ad_storage,'denied')
  assert.equal(ctx.dataLayer.find(x=>x[1]?.page_location)[1].page_location,origin+path+'?utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design')
  assert.doesNotMatch(JSON.stringify(ctx.dataLayer),/secret|hidden/)
 }
 n++
}
console.log(n,'analytics tests passed')
