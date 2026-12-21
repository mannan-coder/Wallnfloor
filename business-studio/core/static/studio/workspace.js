(()=>{
'use strict';
const one=s=>document.querySelector(s),meta=one('#wf-session');
if(!meta||!meta.dataset.user||one('body.popup'))return;
const prefix='wf-draft-v2:'+meta.dataset.user+':',key=prefix+location.pathname+location.search;
function make(tag,text){const el=document.createElement(tag);if(text)el.textContent=text;return el}
function button(label,fn){const b=make('button',label);b.type='button';b.onclick=fn;return b}
function draft(id){
 return {
  get(){try{const row=JSON.parse(localStorage.getItem(id));if(row&&Date.now()-row.at<30*86400000)return row.value;if(row)localStorage.removeItem(id)}catch{}},
  put(value){try{localStorage.setItem(id,JSON.stringify({at:Date.now(),title:document.title.split("|")[0].trim(),value}));return true}catch{return false}},
  clear(){try{localStorage.removeItem(id)}catch{}}
 }
}
window.wfDraft=draft(key);
if(one('#visual-state')){
 try{if(sessionStorage.getItem(prefix+'pending')===prefix+'/admin/content/new/'){draft(prefix+'/admin/content/new/').clear();sessionStorage.removeItem(prefix+'pending')}}catch{}
 return
}
const content=one('#content');if(!content||one('body.login'))return;
const path=location.pathname;
if(path==='/admin/'||path==='/admin/commerce/'||path==='/admin/content/'){
 const box=make('details'),list=make('div');box.className='wf-browser-drafts';
 try{
 for(const id of Object.keys(localStorage).filter(k=>k.startsWith(prefix))){
   const data=draft(id).get(),url=id.slice(prefix.length);
   if(!data||!url.startsWith('/admin/'))continue;
   const row=make('p'),a=make('a'),r=JSON.parse(localStorage.getItem(id));
   a.href=url;a.textContent=(data.values?.name||data.doc?.title||data.values?.title||r.title||url)+' · '+new Date(r.at).toLocaleString();
   row.append(a,button('Discard',()=>{if(confirm('Remove this browser draft?')){draft(id).clear();row.remove();if(!list.children.length)box.remove()}}));list.append(row)
 }
 }catch{}
 if(list.children.length){box.append(make('summary','Browser drafts ('+list.children.length+') · Resume work'),list);content.prepend(box)}
}
const bar=make('div');bar.className='wf-workbar';content.prepend(bar);
const crumbs=[...document.querySelectorAll('.breadcrumbs a')];
const target=crumbs.at(-1)?.href||'/admin/';
const ref=document.referrer&&new URL(document.referrer);
const previous=ref&&ref.origin===location.origin&&ref.pathname.startsWith('/admin/')&&ref.pathname!==path?ref.href:target;
const link=(title,url)=>{const a=make('a',title);a.href=url;return a};
if(path!='/admin/')bar.append(link('← Back',previous),link('Overview','/admin/'));
if(/\/change\/$/.test(path)&&location.search.includes('inspect=1'))bar.append(make('strong','View only'));
const status=make('small');status.setAttribute('role','status');
const form=one('body.change-form #content-main form[method=post]:not(.wf-ad-controls),#create-page')||
 (one('#changelist-form [name$="-minimum"]')?one('#changelist-form'):null);
if(form&&!one('input[type=password]')&&!path.includes('/auth/')&&!location.search.includes('inspect=1')&&one('#content input[type=submit],#create-page')){
 const fields=()=>[...form.elements].filter(f=>f.name&&(!f.disabled||f.name==='source')&&!f.closest('.empty-form')&&
  !['file','hidden','submit','button','password','reset'].includes(f.type)&&!['action','select_across','index'].includes(f.name)&&!f.name.startsWith('_')&&!/DELETE$|secret|token|password|api_key/i.test(f.name));
 const snapshot=()=>Object.fromEntries(fields().filter(f=>f.type!=='radio'||f.checked).map(f=>[f.name,f.type==='checkbox'?f.checked:f.multiple?[...f.selectedOptions].map(o=>o.value):f.value]));
 const d=window.wfDraft,version=form.elements.stock_version?.value;
 const ids=()=>[...form.querySelectorAll('input[type=hidden][name$="-id"]')].map(x=>x.value).join(',');
 const save=()=>{const values=snapshot();const ok=d.put({values,version,ids:ids()});status.textContent=ok?'Draft saved on this browser · 30 days':'Storage full or disabled. Save before leaving.';return ok};
 const restore=()=>{const row=d.get();if(!row?.values)return;
   if(row.ids!==ids()){status.textContent='Rows changed. Return to the same filters or reload the saved record.';return}
   const stale=row.version!==version;
   for(const f of fields()){
    const v=row.values[f.name];if(v===undefined||stale&&['adjustment','bundles_received','reason'].includes(f.name))continue;
    if(f.type==='checkbox')f.checked=v;else if(f.type==='radio')f.checked=v===f.value;
    else if(f.multiple)for(const opt of f.options)opt.selected=v.includes(opt.value);
    else if(f.tagName!=='SELECT'||[...f.options].some(o=>o.value===v))f.value=v;
   }
   status.textContent=stale?'Recovered. Stock changed, so re-enter adjustments.':'Draft restored. Review before saving.';
   form.dispatchEvent(new Event('wf-restore'));
 };
 const saved=d.get();
 if(saved?.values&&!one('.errornote')){
   bar.append(button('Restore draft',restore));
   status.textContent='A local draft is available';
 }
 bar.append(button('Save draft',save),button('Discard draft',()=>{if(confirm('Discard local edits and reload the saved record?')){d.clear();location.replace(location.href)}}),status);
 form.addEventListener('keyup',save);form.addEventListener('input',save);form.addEventListener('change',save);
 form.addEventListener('submit',()=>{save();try{sessionStorage.setItem(prefix+'pending',key)}catch{}});
}
try{
 const pending=sessionStorage.getItem(prefix+'pending');
 if(pending&&one('.messagelist .success')){draft(pending).clear();sessionStorage.removeItem(prefix+'pending');if(pending===key){status.textContent='Saved';[...bar.children].find(n=>n.textContent==='Restore draft')?.remove()}}
 if(one('.errornote'))sessionStorage.removeItem(prefix+'pending')
}catch{}
if(path!='/admin/')bar.append(link('× Close',path.startsWith('/admin/content/')&&path!='/admin/content/'?'/admin/content/':target));
if(!bar.children.length)bar.remove();
const productForm=one('#product_form');
if(productForm){
 const shortcuts=make('nav');shortcuts.className='wf-product-sections';shortcuts.setAttribute('aria-label','Product editor sections');
 const groups=[...productForm.querySelectorAll('fieldset.module')].filter(f=>f.querySelector('h2'));
 for(const [i,group] of groups.entries()){
   group.id=group.id||'product-section-'+i;
   shortcuts.append(link(group.querySelector('h2').textContent.trim(),'#'+group.id))
 }
 if(shortcuts.children.length){const submit=productForm.querySelector('.submit-row');if(submit){submit.id='product-save-controls';shortcuts.append(link('Save controls','#product-save-controls'))}groups[0].before(shortcuts)}
}
const unit=one('#id_unit'),price=one('#id_price'),mode=one('#id_selling_mode');
if(price&&unit&&mode){
 const amount=make('p');amount.className='wf-pack-summary';mode.closest('.form-row').after(amount);
 const fields={size:one('#id_pack_size'),pack:one('#id_pack_price'),sale:one('#id_sale_price'),salePack:one('#id_sale_pack_price'),received:one('#id_bundles_received')};
 function active(field,show){if(!field)return;field.closest('.form-row').hidden=!show;field.disabled=!show}
 function totals(){
  const selected=mode.value||'pieces',packs=selected!=='pieces',loose=selected!=='bundles';
  active(fields.size,packs);active(fields.pack,packs);active(fields.salePack,packs);active(fields.sale,loose);active(fields.received,packs);
  if(one('#id_bundles_only'))one('#id_bundles_only').value=selected==='bundles'?'True':'False';
  const size=packs?Number(fields.size.value)||1:1,rate=Number(price.value),bundle=Number(fields.pack.value)||rate*size;
  const delta=(packs?Number(fields.received.value)*size:0)+Number(one('#id_adjustment').value);
  const label=one('label[for=id_price]');if(label)label.textContent='Regular price (PKR per '+unit.value+')'+(!loose?' · optional internal reference':'');
  amount.textContent=(loose?'1 '+unit.value+' = PKR '+rate.toLocaleString():'Full bundles only')+(packs?' · '+size+' per bundle = PKR '+bundle.toLocaleString()+' · PKR '+(bundle/size).toFixed(2)+' each in a bundle':'')+' · Stock adjustment '+(delta>=0?'+':'')+delta
 }
 mode.addEventListener('change',()=>{if(mode.value!=='pieces'&&Number(fields.size.value)<2)fields.size.value='10';totals()});
 form.addEventListener('input',totals);form.addEventListener('change',totals);form.addEventListener('wf-restore',totals);totals()
}
const extra=one('#id_extra_colours');
if(extra&&!extra.disabled){
 const box=make('div');box.className='wf-colour-builder';extra.hidden=true;
 extra.after(box);
 let rows=[];
 function sync(){extra.value=JSON.stringify(rows);extra.dispatchEvent(new Event('change',{bubbles:true}))}
 function load(){try{const value=JSON.parse(extra.value||'[]');rows=Array.isArray(value)?value.slice(0,30):[]}catch{rows=[]}render()}
 function render(){
  box.replaceChildren();
  for(const [i,row] of rows.entries()){
   const group=make('div');group.className='wf-colour-row';
   const head=make('div');head.className='wf-colour-head';head.append(make('strong','Colour option '+(i+1)),button('Remove',()=>{rows.splice(i,1);sync();render()}));group.append(head);
   const inputs=make('div');inputs.className='wf-colour-inputs';
   for(const [key,label,placeholder,type] of [['colour','Colour','e.g. Walnut','text'],['specification','Specification','Same as main if blank','text'],['sku','SKU','Auto if blank','text'],['price','Regular unit price (PKR)','Use main price','number'],['pack_price','Regular bundle price (PKR)','Use main price','number'],['stock','Opening stock (units)','0','number']]){
    if(key==='pack_price'&&mode?.value==='pieces')continue;
    const wrap=make('label',label),input=make('input');input.type=type;input.placeholder=placeholder;input.value=row[key]||'';input.setAttribute('aria-label','Colour '+(i+1)+' '+label);if(type==='number'){input.min='0';input.step=key==='stock'?'1':'0.01'}input.oninput=()=>{row[key]=input.value;sync()};wrap.append(input);inputs.append(wrap)
   }
   group.append(inputs);box.append(group)
  }
  if(rows.length<30)box.append(button('+ Add another colour',()=>{rows.push({colour:'',specification:'',sku:'',price:'',pack_price:'',stock:''});sync();render();box.querySelector('.wf-colour-row:last-of-type input')?.focus()}))
 }
 mode?.addEventListener('change',render);form.addEventListener('wf-restore',load);load()
}
const image=one('#id_image'),gallery=one('#id_gallery');
if(!image||!meta.dataset.images)return;
const api=meta.dataset.images,dialog=make('dialog');dialog.className='wf-picker';
document.body.append(dialog);
let source='site',page=1,serial=0,pickTarget=image;
const grid=make('div'),msg=make('p'),search=make('input'),nav=make('div');
search.placeholder='Search image name or folder';search.type='search';
const preview=make('div');
const galleryPreview=make('div');galleryPreview.className='wf-gallery-thumbs';
function reflect(){
 preview.replaceChildren();galleryPreview.replaceChildren();
 if(image.value){
 const img=new Image();img.src='/admin/content/image/'+Number(image.value)+'/';img.alt=image.selectedOptions[0]?.textContent||'Selected image';preview.append(img)
 }
 if(gallery){for(const opt of gallery.selectedOptions){const img=new Image(),row=make('div');img.src='/admin/content/image/'+Number(opt.value)+'/';img.alt=opt.textContent;row.append(img,button('Remove '+opt.textContent,()=>{opt.selected=false;gallery.dispatchEvent(new Event('change',{bubbles:true}))}));galleryPreview.append(row)}}
}
image.addEventListener('change',reflect);gallery?.addEventListener('change',reflect);form.addEventListener('wf-restore',reflect);reflect();
image.closest('.related-widget-wrapper')?.after(preview);
async function show(){
 const id=++serial;grid.replaceChildren();nav.replaceChildren();msg.textContent='Loading images…';
 try{
 const response=await fetch(api+'?'+new URLSearchParams({source,page,q:search.value}));
 if(!response.ok)throw Error('Media permission required.');
 const data=await response.json();if(serial!==id)return;
 msg.textContent=(source==='site'?'Website assets':'Media library')+' · '+data.page+' / '+data.pages;
 for(const row of data.items){
   const pic=new Image();pic.loading='lazy';pic.alt=row.title;pic.src=row.url||api+'?file='+encodeURIComponent(row.path);
   const b=button('',async()=>{
    try{
     let item=row;
     if(!item.id){
       const r=await fetch(api,{method:'POST',headers:{'X-CSRFToken':form.elements.csrfmiddlewaretoken.value},body:new URLSearchParams({path:row.path})});
       if(!r.ok)throw Error('Cannot import this image. Check media permissions and format.');
       item=await r.json()
     }
     if(![...pickTarget.options].some(o=>o.value===String(item.id)))pickTarget.add(new Option(item.title,item.id));
     if(pickTarget.multiple){[...pickTarget.options].find(o=>o.value===String(item.id)).selected=true;}else pickTarget.value=item.id;
     pickTarget.dispatchEvent(new Event('change',{bubbles:true}));
     (pickTarget===image?preview:galleryPreview).append(make('p',item.rights?'Selected image':'Confirm rights, alt text and licence in Media library before release.'));
     dialog.close()
    }catch(e){msg.textContent=e.message}
   });b.append(pic,make('span',row.title));grid.append(b)
 }
 if(!data.items.length)msg.textContent='No matching images.';
 if(page>1)nav.append(button('Previous',()=>{page--;show()}));
 if(page<data.pages)nav.append(button('Next',()=>{page++;show()}))
 }catch(e){msg.textContent=e.message}
}
function open(s){source=s;page=1;show()}
grid.className='wf-pics';preview.className='wf-thumb';
dialog.append(button('× Close',()=>dialog.close()),button('Website images',()=>open('site')),button('Media library',()=>open('library')),search,msg,grid,nav);
let timer;search.oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>open(source),250)};
preview.before(button('Choose website image',()=>{pickTarget=image;dialog.showModal();open('site')}));
if(gallery){const controls=make('div');controls.className='wf-gallery-controls';controls.append(button('Add gallery photo from website / library',()=>{pickTarget=gallery;dialog.showModal();open('site')}),galleryPreview);gallery.closest('.form-row').append(controls);}
})();
