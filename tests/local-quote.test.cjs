const assert=require('node:assert/strict');
const api=require('../assets/js/cost-calculator.js');
const inputs={length:10,width:10,wastage:0};
const a=api.localQuote('flooring',inputs,{currency:'USD',materialRate:2,labour:50,extras:10,taxPercent:10});
assert.ok(Math.abs(a.total-286)<1e-8);
const b=api.localQuote('flooring',inputs,{currency:'EUR',unitSystem:'metric',materialRate:10});
assert.ok(Math.abs(b.quantity-9.290304)<1e-8);
assert.equal(b.unit,'m²');
assert.equal(api.localQuote('flooring',inputs,{currency:'USD',materialRate:-1}),null);
assert.equal(api.localQuote('flooring',inputs,{currency:'USD',materialRate:2,taxPercent:101}),null);
for(const category of Object.keys(api.RATES)){
 const r=api.localQuote(category,{length:12,width:10,height:9},{currency:'GBP',materialRate:5});
 assert.ok(r&&r.total>0,category);
}
console.log('Local quote engine assertions passed');
