const assert=require('node:assert/strict');
const fs=require('node:fs');
const {dayNumber,chooseDaily}=require('../assets/js/blog-featured-daily.js');
const html=fs.readFileSync('blog.html','utf8');
const cards=[...html.matchAll(/<a\b[^>]*href="(blog-[^"]+\.html)"[^>]*data-category="([^"]+)"[^>]*>/g)].map(m=>({href:m[1],category:m[2]}));
assert.ok(cards.length>=34);
const seen=new Set(),lead=new Set();let previous=[];
const categories=new Set(cards.map(a=>a.category));
const days=categories.size*cards.length;
for(let day=0;day<days;day++){
 const picks=chooseDaily(cards,day);assert.equal(picks.length,3);assert.deepEqual(picks,chooseDaily(cards,day));assert.equal(new Set(picks.map(x=>x.href)).size,3);if(categories.size>=3)assert.equal(new Set(picks.map(x=>x.category)).size,3);if(categories.size>=6)assert.ok(!picks.some(x=>previous.includes(x.href)));picks.forEach(x=>seen.add(x.href));lead.add(picks[0].href);previous=picks.map(x=>x.href);
}
assert.equal(seen.size,cards.length);assert.equal(lead.size,cards.length);
assert.equal(dayNumber(Date.parse('2026-12-14T18:59:59Z'))+1,dayNumber(Date.parse('2026-12-14T19:00:00Z')));
console.log('Daily rotation: '+cards.length+' articles eligible for every main slot; stable daily, distinct categories, no consecutive-day repeats; PKT midnight passed.');
