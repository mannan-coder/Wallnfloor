/* Public, read-only WebMCP tools. No form data, analytics or account access. */
(() => {
  'use strict';
  const ctx = document.modelContext || navigator.modelContext;
  if (!ctx || typeof ctx.registerTool !== 'function' || window.top !== window) return;
  const root = new URL('../../', document.currentScript.src);
  const register = async tool => {
    try { await ctx.registerTool(tool); }
    catch (err) { console.warn('WebMCP registration failed', tool.name, err.name); }
  };
  const schema = properties => ({type:'object',properties,required:Object.keys(properties),additionalProperties:false});
  let pages, engine;
  async function catalog() {
    if (!pages) pages = fetch(new URL('assets/wf-pages.json', root), {credentials:'omit'})
      .then(response => { if (!response.ok) throw Error('Catalogue unavailable'); return response.json(); })
      .catch(error => { pages = null; throw error; });
    return pages;
  }
  register({
    name:'search_wallnfloor',
    description:'Find up to eight public Wall & Floor products, calculators or articles by English keywords. Returns titles, links and descriptions.',
    inputSchema:schema({query:{type:'string',minLength:1,maxLength:100}}),
    async execute({query}) {
      if (typeof query !== 'string' || !query.trim() || query.length > 100) throw Error('Enter 1 to 100 characters.');
      const words = query.trim().toLowerCase().split(/\s+/);
      const results = (await catalog()).filter(row => {
        const haystack = (row.title+' '+row.description).toLowerCase();
        return words.every(word => haystack.includes(word));
      }).sort((a,b) => words.filter(w=>b.title.toLowerCase().includes(w)).length -
                           words.filter(w=>a.title.toLowerCase().includes(w)).length);
      return JSON.stringify(results.slice(0,8));
    }
  });
  const categories = ['flooring','ceiling','wallpaper','wall-panel','moulding','blinds','curtains'];
  const tiers = ['economy','standard','premium'];
  const feet = description => ({type:'number',minimum:0.01,maximum:100,description});
  register({
    name:'estimate_wallnfloor',
    description:'Indicative PKR budget for one rectangular room, one wall panel surface or one window. Uses standard allowances, 9 ft walls for wallpaper, no extra charges. No order or message is sent.',
    inputSchema:schema({category:{type:'string',enum:categories},tier:{type:'string',enum:tiers},
      length:feet('Room length, wall width or window width in feet'),
      width:feet('Room width, panel height or window drop in feet')}),
    async execute({category,tier,length,width}) {
      if (!categories.includes(category) || !tiers.includes(tier) ||
          ![length,width].every(n=>Number.isFinite(n)&&n>=0.01&&n<=100)) throw Error('Invalid finish, tier or dimensions.');
      if (!window.WFCalc) {
        if (!engine) engine = new Promise((resolve,reject)=>{
          const script=document.createElement('script');
          script.src=new URL('assets/js/cost-calculator.js?v=20261221-1',root).href;
          script.onload=resolve;
          script.onerror=()=>{engine=null;reject(Error('Calculator unavailable'));};
          document.head.appendChild(script);
        });
        await engine;
      }
      const result = window.WFCalc.estimate(category,{length,width,tier,height:category==='wall-panel'?width:9});
      if (!result) throw Error('Check dimensions using the full calculator.');
      return JSON.stringify({category,tier,finish:result.tier.label,quantity:result.qtyLabel,
        currency:'PKR',minimum:Math.round(result.totalMin),maximum:Math.round(result.totalMax),
        note:'Planning estimate including standard installation. Confirm price, site measurements and extras before purchasing.',
        calculator:new URL(category+'-calculator.html',root).href});
    }
  });
})();
