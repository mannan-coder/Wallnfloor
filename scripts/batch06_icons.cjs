// Generate a tiny icon runtime from the already pinned, licensed Lucide UMD.
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const full=require(path.join(root,'assets/js/lucide-0.468.0.min.js'));
const pages=fs.readdirSync(root).filter(f=>f.endsWith('.html'));
const names=new Set();
for(const f of pages){
 const s=fs.readFileSync(path.join(root,f),'utf8');
 for(const m of s.matchAll(/data-lucide\s*=\s*(['"])(.*?)\1/g)){
  if(!/^[a-z0-9-]+$/.test(m[2]))throw Error('Dynamic icon: '+f+' '+m[2]);
  names.add(m[2]);
 }
}
const icons={};
for(const n of names){
 const key=n.replace(/(^|-)([a-z0-9])/g,(_,x,y)=>y.toUpperCase());
 const value=full[key];
 if(!Array.isArray(value)||value[0]!=='svg')throw Error('Unknown icon: '+n);
 icons[n]=value;
}
const data=JSON.stringify(icons);
const runtime="/* Icon geometry from Lucide 0.468.0, ISC; see lucide-LICENSE.txt. */\n(function(){'use strict';const icons="+data+";const ns='http://www.w3.org/2000/svg';function node(d){const e=document.createElementNS(ns,d[0]);for(const [k,v] of Object.entries(d[1]||{}))e.setAttribute(k,String(v));for(const c of d[2]||[])e.append(node(c));return e;}function createIcons(){for(const old of document.querySelectorAll('[data-lucide]:not(svg)')){const name=old.getAttribute('data-lucide'),d=icons[name];if(!d)continue;const svg=node(d);for(const a of old.attributes)svg.setAttribute(a.name,a.value);svg.classList.add('lucide','lucide-'+name);if(!svg.hasAttribute('aria-label')&&!svg.hasAttribute('role'))svg.setAttribute('aria-hidden','true');old.replaceWith(svg);}}window.lucide={createIcons};if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',createIcons,{once:true});else createIcons();})();\n";
fs.writeFileSync(path.join(root,'assets/js/lucide-site.min.js'),runtime);
console.log(JSON.stringify({icons:[...names],originalBytes:fs.statSync(path.join(root,'assets/js/lucide-0.468.0.min.js')).size,siteBytes:Buffer.byteLength(runtime)}));
