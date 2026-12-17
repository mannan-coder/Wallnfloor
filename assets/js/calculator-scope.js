/* Shared scope selector for the existing Wall & Floor estimator forms. */
(function(){
'use strict';
const titles={wallpaper:'Wallpaper',moulding:'Wall moulding','wall-panel':'Wall panels',flooring:'Flooring',ceiling:'False ceiling',blinds:'Blinds',curtains:'Curtains'};
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
const num=n=>n&&String(n.value).trim()&&!n.validity.badInput?Number(n.value):NaN;
function mount(anchor,cat,prefix,onChange){
 const id=prefix+'-scope-'+cat, wallRoom=['wallpaper','moulding'].includes(cat),wallPanel=cat==='wall-panel',windows=['blinds','curtains'].includes(cat),isWall=wallRoom||wallPanel,opening=['wallpaper','wall-panel'].includes(cat);
 const unit=cat==='flooring'?'floor':cat==='ceiling'?'ceiling':windows?'window':'wall';
 const section=el('section','wf-calc-scope');section.id=id;
 const heading=el('h3','',titles[cat]+' coverage');heading.id=id+'-heading';section.setAttribute('aria-labelledby',heading.id);section.append(heading);
 const help=el('p','wf-scope-help',wallRoom?'Choose the exact walls to finish, or enter independent dimensions.':wallPanel?'Enter one or more walls, each with its own width and height.':windows?'Choose identical or individually measured windows.':'Add independently measured rectangular areas, including rooms on different floors.');section.append(help);
 const base=k=>num(document.getElementById(prefix+'-'+k));
 const input=(parent,label,key,value,optional=false)=>{const field=el('div','calc-field'),lab=el('label','',label),n=el('input');n.type='number';n.id=id+'-'+key;n.min=optional?'0':'0.01';n.step='any';n.inputMode='decimal';if(value!==undefined)n.value=value;n.placeholder=optional?'0':'Enter ft';lab.htmlFor=n.id;field.append(lab,n);parent.append(field);return n;};
 const modes=el('div','wf-scope-modes');let mode=wallRoom?'room':cat==='blinds'?'identical':'areas';
 function modeButton(value,label){const b=el('button','wf-scope-choice',label);b.type='button';b.dataset.mode=value;b.setAttribute('aria-pressed',String(mode===value));b.addEventListener('click',()=>{mode=value;sync();onChange();});modes.append(b);}
 if(wallRoom){modeButton('room','Select room walls');modeButton('custom','Custom walls');section.append(modes);}
 if(cat==='blinds'){modeButton('identical','Identical windows');modeButton('custom','Different window sizes');section.append(modes);}
 const room=el('div','wf-scope-room'),grid=el('div','wf-scope-wall-grid'),summary=el('p','wf-scope-summary');summary.setAttribute('aria-live','polite');
 let selected=[true,true,true,true];const checks=[],openingInputs=[];
 if(wallRoom){
  const labels=['Wall 1 · Length','Wall 2 · Width','Wall 3 · Length','Wall 4 · Width'];
  for(let i=0;i<4;i++){const l=el('label','wf-scope-wall'),n=el('input');n.type='checkbox';n.checked=true;n.id=id+'-wall-'+(i+1);n.addEventListener('change',()=>{selected[i]=n.checked;sync();onChange();});l.append(n,el('span','',labels[i]));grid.append(l);checks.push(n);}
  room.append(grid);
  const all=el('button','wf-scope-small','Select all four walls');all.type='button';all.addEventListener('click',()=>{selected=selected.map(()=>true);checks.forEach(n=>n.checked=true);sync();onChange();});room.append(all,summary);
  if(opening){const details=el('details','wf-scope-openings'),title=el('summary','','Record door/window openings (optional)'),note=el('p','wf-scope-help','Enter the total opening area on each wall. Net area is reported; rolls are still estimated from full-height drops for safe purchasing.'),fields=el('div','wf-scope-fields');details.append(title,note,fields);for(let i=0;i<4;i++)openingInputs.push(input(fields,'Wall '+(i+1)+' openings (sq.ft)','opening-'+(i+1),'0',true));room.append(details);}
  section.append(room);
 }
 const custom=el('div','wf-scope-custom'),countField=el('div','calc-field wf-scope-count'),countLabel=el('label','','Number of '+(unit==='ceiling'?'ceilings':unit+'s')),count=el('select');count.id=id+'-count';countLabel.htmlFor=count.id;for(let i=1;i<=20;i++){const o=el('option','',String(i));o.value=String(i);count.append(o);}countField.append(countLabel,count);custom.append(countField);
 const note=el('p','wf-scope-help');custom.append(note);
 const firstOpening=wallPanel?input(custom,'Wall 1 openings (sq.ft, optional)','first-openings','0',true):null;
 const rows=el('div','wf-scope-rows');custom.append(rows);section.append(custom);
 const cache=new Map();let activeRows=[];
 function redraw(){
  for(const r of activeRows)cache.set(r.index,Object.fromEntries(Object.entries(r.fields).map(([k,n])=>[k,n.value])));
  rows.replaceChildren();activeRows=[];
  const independent=mode==='custom'&&(wallRoom||cat==='blinds'),first=independent?0:1,total=Number(count.value);
  note.textContent=independent?'Enter each '+unit+' separately; room dimensions above are not used for this coverage.':'The measurements above apply to '+unit+' 1. Add dimensions for any additional '+unit+'s below.';
  for(let i=first;i<total;i++){
   const item=el('div','wf-scope-row'),title=el('h4','',unit[0].toUpperCase()+unit.slice(1)+' '+(i+1)),fields=el('div','wf-scope-fields'),saved=cache.get(i)||{},f={};
   item.append(title,fields);
   f.length=input(fields,isWall?(cat==='moulding'?'Trim run (ft)':'Wall width (ft)'):windows?(cat==='curtains'?'Track width (ft)':'Window width (ft)'):'Length (ft)','row-'+i+'-length',saved.length);
   if(cat!=='moulding')f[isWall?'height':'width']=input(fields,isWall?'Wall height (ft)':windows?(cat==='curtains'?'Drop height (ft)':'Window height (ft)'):'Width (ft)','row-'+i+'-second',saved[isWall?'height':'width']);
   if(opening)f.openings=input(fields,'Openings (sq.ft, optional)','row-'+i+'-openings',saved.openings??'0',true);
   rows.append(item);activeRows.push({index:i,fields:f});
  }
 }
 function sync(){
  for(const b of modes.children)b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
  room.hidden=mode!=='room';custom.hidden=mode==='room'||mode==='identical';
  if(wallRoom){summary.textContent=selected.filter(Boolean).length+' of 4 walls selected';checks.forEach((n,i)=>{n.closest('label').classList.toggle('is-selected',selected[i]);if(openingInputs[i])openingInputs[i].disabled=!selected[i];});}
  if(!custom.hidden)redraw();
 }
 count.addEventListener('change',()=>{redraw();onChange();});
 section.addEventListener('input',onChange);section.addEventListener('change',onChange);
 anchor.before(section);sync();
 function read(){
  if(mode==='identical')return undefined;
  if(mode==='room')return selected.flatMap((on,i)=>on?[{label:'Wall '+(i+1),length:base(i%2===0?'length':'width'),...(cat==='wallpaper'?{height:base('height'),openings:openingInputs[i].value.trim()===''?0:num(openingInputs[i])}:{})}]:[]);
  const independent=mode==='custom'&&(wallRoom||cat==='blinds'),out=[];
  if(!independent){const first={length:base('length')};if(cat!=='moulding')first[isWall?'height':'width']=base(isWall?'height':'width');if(opening)first.openings=firstOpening&&firstOpening.value.trim()!==''?num(firstOpening):0;out.push(first);}
  for(const r of activeRows){const data={};for(const [k,n] of Object.entries(r.fields))data[k]=k==='openings'&&n.value.trim()===''?0:num(n);out.push(data);}
  return out;
 }
 return {section,read,mode:()=>mode};
}
window.WFScope={mount};
})();
