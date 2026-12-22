const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs')
const src=fs.readFileSync(__dirname+'/../gtm-config.js','utf8')
let n=0
for(const origin of ['https://www.wallnfloor.com','https://wallnfloor.com','http://localhost:8082','https://preview.wallnfloor.com'])
for(const pref of ['new','analytics','essential','gpc','unavailable','broken'])
for(const path of ['/','/blog.html','/interior-cost-calculator.html']){
 const scripts=[],ctx={URL,location:new URL(origin+path+'?utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design&phone=secret#hidden'),navigator:{globalPrivacyControl:pref==='gpc'},
 document:{referrer:'https://google.com/search?q=secret',readyState:'loading',addEventListener(){},createElement(){return {}},head:{appendChild:s=>scripts.push(s.src)}},
 localStorage:{getItem(){if(pref==='unavailable')throw Error();return pref==='broken'?'{':JSON.stringify({choice:pref})}},addEventListener(){}}
 ctx.window=ctx
 vm.runInNewContext(src,ctx);vm.runInNewContext(src,ctx)
 const enabled=['new','analytics'].includes(pref)&&['https://wallnfloor.com','https://www.wallnfloor.com'].includes(origin)
 assert.equal(scripts.length,Number(enabled))
 assert.equal(ctx.WFTrack('get_quote_click'),enabled)
 assert.equal(ctx.WFTrack('unknown'),false)
 if(enabled){
  assert.equal(scripts[0],'https://www.googletagmanager.com/gtm.js?id=GTM-MC8M8FPG')
  assert.equal(ctx.dataLayer.filter(e=>e.event==='gtm.js').length,1)
  assert.equal(ctx.dataLayer[0][2].region.length,32)
  assert.equal(ctx.dataLayer[0][2].analytics_storage,'denied')
  assert.equal(ctx.dataLayer[1][2].ad_storage,'denied')
  assert.equal(ctx.dataLayer.find(x=>x[1]?.page_location)[1].page_location,origin+path+'?utm_source=facebook&utm_medium=paid_social&utm_campaign=interior_design')
  assert.doesNotMatch(JSON.stringify(ctx.dataLayer),/secret|hidden/)
 }
 n++
}
console.log(n,'analytics tests passed')
