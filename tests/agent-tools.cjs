const vm=require('vm'),fs=require('fs'),assert=require('node:assert/strict');
const code=fs.readFileSync('assets/js/wf-tools.js','utf8');
const WFCalc=require('../assets/js/cost-calculator.js');
(async()=>{
for(const variant of ['modern','legacy','missing']){
 const registrations={},ctx={registerTool(t){registrations[t.name]=t;return Promise.resolve()}};
 const document={currentScript:{src:'https://www.wallnfloor.com/assets/js/wf-tools.js?v=1'},createElement:()=>({}),head:{appendChild(el){assert(el.src.includes('cost-calculator.js'));window.WFCalc=WFCalc;el.onload()}}};
 const navigator={},window={};window.top=window;
 if(variant==='legacy')navigator.modelContext=ctx;
 if(variant==='modern')document.modelContext=ctx;
 vm.runInNewContext(code,{window,document,navigator,URL,console,fetch:async u=>({ok:true,json:()=>JSON.parse(fs.readFileSync('.'+u.pathname))})});
 if(variant==='missing'){assert.equal(Object.keys(registrations).length,0);continue}
 const {search_wallnfloor:s,estimate_wallnfloor:e}=registrations;
 assert(JSON.parse(await s.execute({query:'roman blinds'})).some(x=>x.url.endsWith('/roman.html')));
 await assert.rejects(s.execute({query:' '}));await assert.rejects(e.execute({category:'flooring',tier:'standard',length:-1,width:12}));
 for (const category of e.inputSchema.properties.category.enum)for(const tier of ['economy','standard','premium']){
 const args={category,tier,length:12,width:10};
 const value=JSON.parse(await e.execute(args));
 const native=WFCalc.estimate(category,{...args,height:category==='wall-panel'?10:9});
 assert.equal(value.maximum,Math.round(native.totalMax));
 assert.equal(value.minimum,Math.round(native.totalMin));
 assert(fs.existsSync('.'+new URL(value.calculator).pathname));
 }
 console.log(variant,'21 scenarios OK')
}
})().catch(e=>{console.error(e);process.exitCode=1})
