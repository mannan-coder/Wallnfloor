(function(){
"use strict";
const $=id=>document.getElementById(id);
const state=JSON.parse($("visual-state").textContent);
let doc=state.document, token=state.token, saved=JSON.stringify(doc), selected=state.document.product?"product":"hero", tab=state.document.product?"product":"block", preview=false, busy=false;
const editable=state.editable, productEditable=state.canEditProduct, root=$("ve-document"), workspace=$("ve-workspace");
const mediaMap=new Map(state.media.map(x=>[x.id,x]));
const typeNames={text:"Text section",heading:"Heading",image:"Image",faq:"FAQ",card:"Collection card",link:"Related link",table:"Table (text)",separator:"Separator",spacer:"Spacer"};
const fontMap={site:"Jost, Arial, sans-serif",system:"system-ui, sans-serif",serif:"Georgia, serif",arial:"Arial, sans-serif",inherit:"inherit"};
const fontOptions=[["inherit","Use page font"],["site","Jost — website font"],["system","Modern system"],["serif","Georgia — editorial"],["arial","Arial"]];
let history=[JSON.stringify(doc)], hist=0, historyTimer, insertAt=0, mediaTarget=null, mediaPage=1, mediaPages=1, mediaRequest=0, dragFrom=null, activeRich=null;
function el(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function btn(text,fn,cls="",label=""){const b=el("button",cls,text);b.type="button";b.addEventListener("click",fn);if(label)b.setAttribute("aria-label",label);b.disabled=!editable&&cls!=="ve-view";return b}
function setStatus(message,error=false){const n=$("ve-status");n.textContent=message;n.dataset.error=String(error)}
function isDirty(){return JSON.stringify(doc)!==saved}
let hadLocalEdit=false;
function updateStatus(){if(busy)return;if(editable&&isDirty()){hadLocalEdit=true;window.wfDraft?.put({token,doc,media:[...mediaMap.values()]})}else if(hadLocalEdit){window.wfDraft?.clear();hadLocalEdit=false}setStatus(!editable?"Read only":isDirty()?"Unsaved changes":state.status==="approved"?"Approved • saved":state.status==="review"?"In review • saved":"All changes saved");if($("ve-save"))$("ve-save").disabled=!isDirty();if($("ve-undo"))$("ve-undo").disabled=hist===0;if($("ve-redo"))$("ve-redo").disabled=hist===history.length-1}
function record(){clearTimeout(historyTimer);const s=JSON.stringify(doc);if(s!==history[hist]){history=history.slice(0,hist+1);history.push(s);if(history.length>60)history.shift();hist=history.length-1}updateStatus()}
function changed(){clearTimeout(historyTimer);historyTimer=setTimeout(record,350);updateStatus();$("ve-title").textContent=doc.title}
function commit(fn,rerender=true){record();fn();record();if(rerender)renderAll();else{applyDesign();renderOutline()}}
function restore(s){doc=JSON.parse(s);if(typeof selected==="number"&&selected>=doc.blocks.length)selected="hero";activeRich=null;renderAll();updateStatus()}
function undo(){record();if(hist>0){hist--;restore(history[hist])}}
function redo(){record();if(hist<history.length-1){hist++;restore(history[hist])}}
function selectedBlock(){return typeof selected==="number"?doc.blocks[selected]:null}
function select(key,scroll=false,forceTab=true){selected=key;if(forceTab)tab=key==="product"?"product":"block";if(key==="hero"&&doc.product&&!preview&&!root.querySelector('[data-select="hero"]'))renderCanvas();renderSelection();renderInspector();renderOutline();if(scroll){const n=root.querySelector('[data-select="'+key+'"]');if(n)n.scrollIntoView({block:"center",behavior:"smooth"})}}
function renderSelection(){root.querySelectorAll("[data-select]").forEach(n=>n.classList.toggle("ve-selected",!preview&&String(selected)===n.dataset.select));root.querySelectorAll(".ve-insert").forEach(n=>n.classList.toggle("ve-visible",String(selected)===n.dataset.after));}
function pageCSS(){const d=doc.design;return {"--doc-font":fontMap[d.font],"--doc-width":d.width+"px","--doc-text":d.text_size+"px","--doc-heading":d.heading_size+"px","--doc-leading":d.line_height,"--doc-gap":d.gap+"px"}}
function blockCSS(d){const out={"--block-align":d.align,"--block-top":d.top+"px","--image-width":d.image_width+"%","--spacer-height":d.height+"px"};if(d.font!=="inherit")out["--block-font"]=fontMap[d.font];if(d.weight!=="inherit")out["--block-weight"]=d.weight;if(d.gap>=0)out["--block-gap"]=d.gap+"px";if(d.size)out["--block-size"]=d.size+"px";if(d.color)out["--block-color"]=d.color;return out}
function vars(node,obj){node.removeAttribute("style");Object.entries(obj).forEach(([k,v])=>node.style.setProperty(k,String(v)))}
function applyDesign(){root.dataset.theme=doc.design.theme;root.dataset.lines=String(doc.design.section_lines);vars(root,pageCSS());root.querySelectorAll("[data-block-index]").forEach(n=>{const b=doc.blocks[Number(n.dataset.blockIndex)];if(!b)return;vars(n,blockCSS(b.design));n.dataset.align=b.design.align;n.dataset.hasHeading=String(!!b.heading&&["text","heading"].includes(b.kind));n.querySelectorAll(".doc-heading").forEach(h=>h.dataset.align=b.design.align);const hr=n.querySelector("hr");if(hr)hr.dataset.line=b.design.line;const spacerLabel=n.querySelector(".ve-spacer-label");if(spacerLabel)spacerLabel.textContent="Space · "+b.design.height+" px"})}
function fieldText(tag,cls,value,placeholder,key,onChange,rich=false,html=""){
 const n=el(tag,cls);n.dataset.placeholder=placeholder;
 if(rich&&html)n.innerHTML=html;else n.textContent=value||"";
 if(editable&&!preview){n.contentEditable=rich?"true":"plaintext-only";n.setAttribute("role","textbox");n.setAttribute("aria-label",placeholder);n.setAttribute("aria-multiline",tag==="p"||tag==="div"?"true":"false");n.addEventListener("focus",()=>{if(rich)activeRich=n;else activeRich=null;if(selected!==key)select(key);});n.addEventListener("input",()=>{onChange(n.innerText,rich?n.innerHTML:"");if(tag==="h2")applyDesign();changed()});n.addEventListener("blur",()=>{record();renderOutline()});n.addEventListener("paste",e=>{e.preventDefault();document.execCommand("insertText",false,e.clipboardData.getData("text/plain"))});n.addEventListener("drop",e=>e.preventDefault());n.addEventListener("click",e=>{if(e.target.closest("a"))e.preventDefault()});if(tag==="h1"||tag==="h2")n.addEventListener("keydown",e=>{if(e.key==="Enter")e.preventDefault()})}
 return n
}
function richField(b,key,cls="doc-copy",tag="p",placeholder="Write content here…"){return fieldText(tag,cls,b.text,placeholder,key,(text,html)=>{b.text=text;b.rich=html},true,b.rich)}
function photo(id,key,cls="doc-photo"){
 const media=mediaMap.get(id);const wrap=el("div","ve-media-preview");
 if(media&&media.url){const image=el("img",cls);image.src=media.url;image.alt=media.alt||media.title;image.loading="lazy";image.addEventListener("error",()=>{image.hidden=true;const missing=el("div","ve-image-placeholder","Image file unavailable · choose a replacement");wrap.prepend(missing)});wrap.append(image);if(editable&&!preview)wrap.append(btn("Replace image",e=>{e.stopPropagation();openMedia(key)}))}
 else if(!preview||id){const p=el("div","ve-image-placeholder",id?"Image unavailable · select replacement":"＋ Choose or upload image");if(editable&&!preview){p.tabIndex=0;p.setAttribute("role","button");p.onclick=e=>{e.stopPropagation();openMedia(key)};p.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();openMedia(key)}}}wrap.append(p)}
 return wrap
}
function insertLine(at,after){const n=el("div","ve-insert");n.dataset.after=String(after);n.append(btn("+",()=>openInsert(at),"","Add block here"));return n}
function tools(index){const n=el("div","ve-block-tools");if(editable&&!preview){if(typeof index==="number"){n.append(btn("↑",e=>{e.stopPropagation();move(index,index-1)},"","Move block up"),btn("↓",e=>{e.stopPropagation();move(index,index+1)},"","Move block down"),btn("Duplicate",e=>{e.stopPropagation();duplicate(index)}),btn("Delete",e=>{e.stopPropagation();remove(index)},"ve-delete"))}else if(index==="hero"){n.append(btn("Hero image",e=>{e.stopPropagation();openMedia("hero")}))}}return n}
function blockNode(b,i){const n=el("section","doc-block");n.dataset.select=String(i);n.dataset.blockIndex=String(i);n.dataset.align=b.design.align;n.dataset.hasHeading=String(!!b.heading&&["text","heading"].includes(b.kind));n.append(tools(i));n.addEventListener("click",()=>{if(!preview&&selected!==i)select(i)});
 const heading=(placeholder="Section heading")=>fieldText("h2","doc-heading",b.heading,placeholder,i,v=>b.heading=v);
 if(b.kind==="heading"){n.append(heading("Section heading"))}
 else if(b.kind==="separator"){const hr=el("hr","doc-separator");hr.dataset.line=b.design.line;n.append(hr)}
 else if(b.kind==="spacer"){const sp=el("div","doc-spacer");if(!preview)sp.append(el("div","ve-spacer-label","Space · "+b.design.height+" px"));n.append(sp)}
 else if(b.kind==="image"){const figure=el("figure","doc-figure");figure.append(photo(b.image,i));if(b.text||b.rich||!preview)figure.append(richField(b,i,"doc-copy doc-caption","figcaption","Add image caption…"));n.append(figure)}
 else if(b.kind==="card"){const card=el("div","doc-card");card.append(photo(b.image,i));const content=el("div","doc-card-content");content.append(heading("Card heading"),richField(b,i));if(b.target||!preview)content.append(el("a","","Explore collection"));card.append(content);n.append(card)}
 else if(b.kind==="faq"){const faq=el(preview?"details":"div","doc-faq");faq.append(preview?el("summary","",b.heading):heading("Question"),richField(b,i,"doc-copy","p","Answer…"));n.append(faq)}
 else if(b.kind==="link"){const related=el("div","doc-link");const a=fieldText("a","",b.heading,"Link text",i,v=>b.heading=v);related.append(a);if(b.text||b.rich||!preview)related.append(richField(b,i,"doc-copy","p","Optional description…"));n.append(related)}
 else {if(b.heading)n.append(heading());if(b.text||b.rich||!b.heading||!preview)n.append(richField(b,i,"doc-copy","p",b.kind==="table"?"Enter table text…":"Write paragraph…"))}
 return n
}
function siteBar(area){
 const bar=document.getElementById('site-'+area).content.cloneNode(true);
 bar.querySelectorAll('a').forEach(a=>a.removeAttribute('href'));
 return bar;
}
let variantId=doc.product?.anchor||null;
const productVariant=()=>doc.product?.variants.find(v=>v.id===variantId)||doc.product?.variants[0];
const money=n=>"PKR "+Number(n||0).toLocaleString("en-PK",{maximumFractionDigits:2});
function productPrices(v){
 let unit=Number(v.price)||0,size=v.selling_mode==="pieces"?1:(Number(v.pack_size)||1),pack=v.pack_price===""||v.pack_price===null?unit*size:Number(v.pack_price);
 let u=unit,b=pack;
 const now=Date.now(),on=(!v.sale_starts||Date.parse(v.sale_starts)<=now)&&(!v.sale_ends||Date.parse(v.sale_ends)>now);
 if(on&&v.selling_mode!=="bundles"&&v.sale_price!==""&&Number(v.sale_price)>0&&Number(v.sale_price)<unit){u=Number(v.sale_price);b=Math.min(b,u*size)}
 if(on&&size>1&&v.sale_pack_price!==""&&Number(v.sale_pack_price)>0&&Number(v.sale_pack_price)<pack)b=Math.min(b,Number(v.sale_pack_price));
 return {unit,pack,u,b,size};
}
function productNode(){
 const v=productVariant(),d=doc.product.design;
 const n=el("section","wf-offer ve-product-block");n.dataset.select="product";
 n.dataset.layout=d.layout;n.dataset.gallery=String(d.gallery);n.dataset.specs=String(d.specs);n.dataset.care=String(d.care);n.dataset.fit=d.image_fit;n.dataset.actions=d.actions;
 for(const [key,css] of [["title_color","--offer-custom-title"],["description_color","--offer-custom-description"],["price_color","--offer-custom-price"],["button_color","--offer-button"],["button_text_color","--offer-button-text"]])if(d[key])n.style.setProperty(css,d[key]);
 const media=el("div","offer-media"),stage=el("div","offer-stage"),art=el("div","art"),pictures=el("div","offer-gallery");
 stage.setAttribute("role","group");pictures.setAttribute("aria-label","Product photo thumbnails");
 const prev=btn("‹",()=>{},"offer-arrow offer-prev","Previous image"),next=btn("›",()=>{},"offer-arrow offer-next","Next image"),count=el("span","offer-count");
 prev.disabled=next.disabled=false;count.setAttribute("aria-live","polite");stage.append(art,prev,next,count);media.append(stage,pictures);
 const photos=[...new Set([v.image,...v.gallery].filter(Boolean))].map(id=>mediaMap.get(id)).filter(m=>m?.url).map(m=>({name:m.url,alt:m.alt||m.title}));
 window.wfProductGallery(media,photos,d.gallery);
 if(productEditable&&!preview){const controls=el("div","offer-edit-tools");controls.append(btn("Change main image",e=>{e.stopPropagation();openMedia("product-image")}),btn("+ Gallery image",e=>{e.stopPropagation();openMedia("product-gallery")}));media.append(controls)}
 const details=el("div","offer-details"),meta=el("div","offer-meta");
 const stock=el("span","offer-stock",v.stock>=(v.selling_mode==="bundles"?Number(v.pack_size):1)?v.stock+" "+v.unit+" available":"Out of stock");stock.dataset.available=String(v.stock>=(v.selling_mode==="bundles"?Number(v.pack_size):1));
 meta.append(el("small","",(state.categories.find(c=>c.id===doc.category)?.name||"Materials")+" · "+v.sku),stock);details.append(meta);
 const title=productEditable&&!preview?fieldText("h2","offer-name",v.name,"Product name","product",val=>{if(v.id===doc.product.anchor&&doc.title===v.name)doc.title=val;v.name=val}):el("h2","offer-name",v.name);
 details.append(title);
 const pp=productPrices(v),prices=el("div","offer-price");
 const line=(current,regular,label)=>{const r=el("div","offer-price-card");r.append(el("span","offer-label",label));if(current<regular)r.append(el("del","",money(regular)));r.append(el("strong","",money(current)));if(current<regular)r.append(el("span","sale","Sale"));prices.append(r)};
 if(v.selling_mode!=="bundles")line(pp.u,pp.unit,"Per "+v.unit);if(pp.size>1)line(pp.b,pp.pack,"Bundle of "+pp.size);
 details.append(prices);
 function jump(id){if(preview)return;select("product");$(id)?.scrollIntoView({block:"center",behavior:"smooth"})}
 if(productEditable&&!preview){const tools=el("div","offer-edit-tools");tools.append(btn("Edit prices & sale",()=>jump("ve-product-pricing")),btn("Edit colour & content",()=>jump("ve-product-fields")),btn("Edit style & buttons",()=>jump("ve-product-style")));details.append(tools)}
 const selectVariant=el("select");for(const o of doc.product.variants){const opt=el("option","",[o.colour,o.specification,o.sku].filter(Boolean).join(" · "));opt.value=o.id;selectVariant.append(opt)}selectVariant.value=v.id;selectVariant.onchange=()=>{variantId=Number(selectVariant.value);selected="product";tab="product";renderAll()};
 const vf=el("div","offer-field"),vl=el("label","","Colour / specification");selectVariant.setAttribute("aria-label","Product colour / specification");vf.append(vl);
 if(doc.product.variants.length>1&&doc.product.variants.length<=8){
  const cards=el("div","offer-variants");cards.setAttribute("role","group");cards.setAttribute("aria-label","Choose colour / specification");
  for(const o of doc.product.variants){const b=btn("",e=>{e.stopPropagation();selectVariant.value=o.id;selectVariant.onchange()},"offer-variant");b.disabled=false;b.setAttribute("aria-pressed",String(o.id===v.id));const m=mediaMap.get(o.image);if(m?.url){const i=el("img");i.src=m.url;i.alt="";b.append(i)}b.append(el("span","",[o.colour,o.specification].filter(Boolean).join(" · ")||o.sku));cards.append(b)}vf.append(cards);selectVariant.hidden=true
 }vf.append(selectVariant);details.append(vf);
 const mode=el("select");mode.setAttribute("aria-label","Purchase as");for(const [k,label] of [["pieces","Single units"],["bundles","Bundle of "+pp.size]]){const opt=el("option","",label);opt.value=k;mode.append(opt)}mode.value=v.selling_mode==="bundles"?"bundles":"pieces";
 const purchase=el("div","offer-purchase"),controlField=(label,control)=>{const wrap=el("label","offer-field");wrap.append(el("span","",label),control);return wrap};
 if(v.selling_mode==="both")purchase.append(controlField("Purchase as",mode));
 const qty=el("input");qty.type="number";qty.value="1";qty.min=1;qty.step=1;qty.setAttribute("aria-label","Quantity");
 const qtyField=controlField("Quantity",qty);purchase.append(qtyField);
 const sum=el("div","offer-summary"),breakdown=el("div"),total=el("strong","offer-total"),savings=el("div");sum.setAttribute("aria-live","polite");sum.append(breakdown,total,savings);
 const actions=el("div","offer-actions"),note=el("p","offer-note",d.actions==="quote"?"Preview only. Get quote opens the quotation request on the published site.":"Preview only. Shop now adds to the quote list on the published site.");
 const action=label=>btn(label,()=>{note.textContent="Preview only — "+total.textContent+". No quote or order was sent."},label==="Shop now"?"offer-action offer-shop":"offer-action secondary offer-quote");
 const shop=action("Shop now"),quote=action("Get quote");actions.append(shop,quote);
 const draw=()=>{const bundles=mode.value==="bundles",count=Number(qty.value),units=bundles?count*pp.size:count,packCount=pp.size>1?Math.floor(units/pp.size):0,loose=units-packCount*pp.size;qty.max=bundles?Math.floor(v.stock/pp.size):v.stock;qtyField.firstChild.textContent=(bundles?"Bundles (of "+pp.size+")":"Quantity in "+v.unit)+" · "+qty.max+" available";const valid=Number.isSafeInteger(count)&&count>0&&units<=v.stock;const value=(packCount*Math.round(pp.b*100)+loose*Math.round(pp.u*100))/100,regular=(packCount*Math.round(pp.pack*100)+loose*Math.round(pp.unit*100))/100;breakdown.textContent=valid?units+" "+v.unit:"Choose quantity within available stock.";total.textContent=valid?money(value):"";savings.textContent=valid&&regular>value?"You save "+money(regular-value):"";shop.disabled=quote.disabled=!valid;};
 qty.oninput=draw;mode.onchange=()=>{qty.value=1;draw()};draw();details.append(purchase,sum,actions,note);
 const information=el("div","offer-information"),description=el("div"),specification=el("div"),specWrap=el("section","offer-specs");
 description.append(el("h2","","Product details"),productEditable&&!preview?fieldText("p","offer-description",v.description,"Product description","product",val=>v.description=val):el("p","offer-description",v.description));
 const specs=el("dl","specs");for(const [k,val] of [["Brand",v.brand],["Material",v.material],["Colour",v.colour],["Specification",v.specification],["Selling unit",v.unit],["Bundle size",pp.size>1?pp.size+" "+v.unit:""]])if(val)specs.append(el("dt","",k),el("dd","",val));specWrap.append(el("h2","","Specifications"),specs);specification.append(specWrap);
 if(v.care){const care=el("section","offer-care");care.append(el("h2","","Installation & care"),el("p","",v.care));specification.append(care)}
 information.append(description,specification);n.append(media,details,information);
 n.onclick=()=>{if(!preview&&selected!=="product")select("product")};return n
}
function renderCanvas(){activeRich=null;root.replaceChildren();root.append(siteBar('header'));
 const main=el("main","doc-inner"),hero=el("section","doc-hero");hero.dataset.select="hero";hero.append(tools("hero"));const cat=state.categories.find(x=>x.id===doc.category);hero.append(el("span","doc-kicker",(cat?cat.name:"Wall & Floor")+(doc.kind==="blog"?" / The Journal":"")));hero.append(fieldText("h1","",doc.title,"Page title","hero",v=>doc.title=v));if(doc.excerpt||!preview)hero.append(fieldText("p","",doc.excerpt,"Write the page introduction…","hero",v=>doc.excerpt=v));if(doc.hero||!preview)hero.append(photo(doc.hero,"hero",""));hero.onclick=()=>{if(!preview&&selected!=="hero")select("hero")};if(!(doc.product&&!doc.hero&&!doc.excerpt&&doc.title===(doc.product.variants.find(v=>v.id===doc.product.anchor)||productVariant()).name&&(preview||selected!=="hero")))main.append(hero);
 if(doc.product&&doc.product.design.placement==="before")main.append(productNode());
 const article=el("article");if(doc.body||!preview){const body=el("div","doc-block ve-body");body.dataset.select="body";body.append(fieldText("p","doc-copy",doc.body,"Opening paragraph (optional)…","body",v=>doc.body=v));body.onclick=()=>{if(!preview&&selected!=="body")select("body")};article.append(body)}
 if(editable&&!preview)article.append(insertLine(0,"body"));
 doc.blocks.forEach((b,i)=>{article.append(blockNode(b,i));if(editable&&!preview)article.append(insertLine(i+1,i))});
 if(!doc.blocks.length&&!preview&&editable){const p=el("div","doc-missing");p.append(btn("＋ Add your first block",()=>openInsert(0)));article.append(p)}
 main.append(article);if(doc.product&&doc.product.design.placement==="after")main.append(productNode());root.append(main);root.append(siteBar('footer'));applyDesign();renderSelection()
}
function outlineText(b){return b.heading||b.text.split("\n")[0].slice(0,58)||typeNames[b.kind]}
function renderOutline(){if($("ve-product-outline"))$("ve-product-outline").setAttribute("aria-current",String(selected==="product"));const list=$("ve-outline-list");list.replaceChildren();$("ve-hero-outline").setAttribute("aria-current",String(selected==="hero"));$("ve-body-outline").setAttribute("aria-current",String(selected==="body"));doc.blocks.forEach((b,i)=>{const n=btn("",()=>select(i,true),"ve-view");n.append(el("span","ve-grip",editable?"⋮⋮":"·"),el("span","",outlineText(b)));n.title=typeNames[b.kind]+": "+outlineText(b);n.setAttribute("aria-current",String(selected===i));if(editable){n.draggable=true;n.ondragstart=e=>{dragFrom=i;e.dataTransfer.effectAllowed="move";e.dataTransfer.setData("text/plain",String(i))};n.ondragover=e=>{if(dragFrom!==null){e.preventDefault();n.classList.add("ve-drop")}};n.ondragleave=()=>n.classList.remove("ve-drop");n.ondragend=()=>{dragFrom=null;n.classList.remove("ve-drop")};n.ondrop=e=>{e.preventDefault();n.classList.remove("ve-drop");if(dragFrom!==null)move(dragFrom,i);dragFrom=null}}list.append(n)})}
function h(text){return el("h4","",text)}
function field(label,control,output){control.setAttribute("aria-label",label);const l=el("label","ve-field");const row=el("span","ve-field-row");row.append(el("span","",label));if(output)row.append(output);l.append(row,control);return l}
function choice(label,value,options,change){const s=el("select");options.forEach(([v,t])=>{const o=el("option","",t);o.value=String(v);s.append(o)});s.value=value===null?"":String(value);s.disabled=!editable;s.onchange=()=>change(s.value);return field(label,s)}
function num(label,v,min,max,step,change,unit=" px"){const input=el("input");input.type="range";input.min=min;input.max=max;input.step=step;input.value=v;input.disabled=!editable;const output=el("output","",v===-1?"Auto":v+unit);input.oninput=()=>{const val=Number(input.value);output.textContent=val===-1?"Auto":val+unit;change(val);changed();applyDesign()};input.onchange=record;return field(label,input,output)}
function textInput(label,v,change,multi=false){const input=el(multi?"textarea":"input");input.value=v||"";if(multi)input.rows=4;input.disabled=!editable;input.oninput=()=>{change(input.value);changed()};input.onchange=()=>{record();renderCanvas();renderOutline()};return field(label,input)}
function checkbox(label,v,change){const l=el("label","ve-field ve-check"),input=el("input");input.type="checkbox";input.checked=v;input.disabled=!editable;input.onchange=()=>commit(()=>change(input.checked),false);l.append(input,document.createTextNode(label));return l}
function blockChange(key,value){const b=selectedBlock();if(b)commit(()=>b.design[key]=value,false)}
function pageChange(key,value){commit(()=>doc.design[key]=value,false)}
function imageSettings(id,key){const group=el("div","ve-image-settings"),m=mediaMap.get(id);if(m&&m.url){const img=el("img","ve-inspector-thumb");img.src=m.url;img.alt=m.alt;group.append(img,el("p","",m.title+(m.rights?" · Rights reviewed":" · Rights need review")));if(editable){const edit=el("a","","Edit alt text and usage rights");edit.href=m.edit_url;edit.target="_blank";edit.rel="noopener";group.append(edit)}}else group.append(el("p","","No image selected."));if(editable){const row=el("div","ve-button-row");row.append(btn(id?"Replace image":"Choose image",()=>openMedia(key)));if(id)row.append(btn("Remove",()=>commit(()=>{if(key==="hero")doc.hero=null;else doc.blocks[key].image=null}),"ve-danger"));group.append(row)}return group}
function renderProductInspector(p){
 const v=productVariant(),d=doc.product.design;
 p.append(el("h3","","Linked product"),el("p","","Saved changes update the actual SKU as well as this page. Stock and SKU identity are managed in inventory."));
 const changeChoice=choice("Edit colour / specification",v.id,doc.product.variants.map(x=>[x.id,[x.colour,x.specification,x.sku].filter(Boolean).join(" · ")]),val=>{variantId=Number(val);renderAll()});changeChoice.querySelector("select").disabled=false;p.append(changeChoice);
 const fieldsHeading=h("Product details");fieldsHeading.id="ve-product-fields";p.append(fieldsHeading);
 const input=(label,key,type="text")=>{
  const control=el(type==="textarea"?"textarea":"input");if(type==="textarea")control.rows=4;else control.type=type;
  control.value=type==="datetime-local"?(v[key]||"").slice(0,16):(v[key]??"");control.disabled=!productEditable;
  if(type==="number"){control.min="0";control.step=key==="pack_size"?"1":"0.01"}
  control.oninput=()=>{if(key==="name"&&v.id===doc.product.anchor&&doc.title===v.name)doc.title=control.value;v[key]=type==="datetime-local"?(control.value?control.value+":00+05:00":""):key==="pack_size"?Number(control.value):control.value;changed();renderCanvas()};
  control.onchange=record;return field(label,control)
 };
 for(const [label,key,type] of [["Product name","name"],["Description","description","textarea"],["Colour","colour"],["Specification","specification"],["Brand","brand"],["Material","material"],["Installation & care","care","textarea"]])p.append(input(label,key,type));
 p.append(h("Product images"));const thumb=el("div","ve-image-settings");const m=mediaMap.get(v.image);
 if(m?.url){const im=el("img","ve-inspector-thumb");im.src=m.url;im.alt=m.alt||m.title;thumb.append(im)}
 if(productEditable){thumb.append(btn("Choose main image",()=>openMedia("product-image")));if(v.image)thumb.append(btn("Remove main image",()=>commit(()=>v.image=null),"ve-danger"));
 for(const id of v.gallery){const item=mediaMap.get(id);if(item)thumb.append(el("p","",item.title),btn("Remove gallery image",()=>commit(()=>v.gallery=v.gallery.filter(x=>x!==id)),"ve-danger"))}
 thumb.append(btn("+ Add gallery image",()=>openMedia("product-gallery")))}
 const pricingHeading=h("Selling options & prices");pricingHeading.id="ve-product-pricing";p.append(thumb,pricingHeading);
 const modes=choice("Selling mode",v.selling_mode,[["pieces","Single units only"],["bundles","Full bundles only"],["both","Single units and bundles"]],val=>commit(()=>{
  v.selling_mode=val;v.bundles_only=val==="bundles";if(val==="pieces"){v.pack_size=1;v.pack_price="";v.sale_pack_price=""}else if(Number(v.pack_size)<2)v.pack_size=2;if(val==="bundles")v.sale_price="";
 }));modes.querySelector("select").disabled=!productEditable;p.append(modes);
 p.append(input(v.selling_mode==="bundles"?"Reference unit price (PKR, optional)":"Regular unit price (PKR)","price","number"));
 if(v.selling_mode!=="pieces")p.append(input("Units per bundle","pack_size","number"),input("Regular bundle price (PKR)","pack_price","number"));
 if(v.selling_mode!=="bundles")p.append(input("Sale unit price (PKR)","sale_price","number"));
 if(v.selling_mode!=="pieces")p.append(input("Sale bundle price (PKR)","sale_pack_price","number"));
 p.append(input("Sale starts (PKT)","sale_starts","datetime-local"),input("Sale ends (PKT)","sale_ends","datetime-local"));
 p.append(el("p","","Use lower sale prices than regular prices. Published prices change with a new release."));
 const manage=el("a","","Manage stock / add more colours");manage.href="/admin/core/product/"+v.id+"/change/";manage.target="_blank";manage.rel="noopener";p.append(manage);
 const styleHeading=h("Product page layout");styleHeading.id="ve-product-style";p.append(styleHeading,choice("Product layout",d.layout,[["split","Image left / product right"],["reverse","Product left / image right"],["stacked","Stacked"]],val=>commit(()=>d.layout=val)),choice("Product placement",d.placement,[["before","Before editorial content"],["after","After editorial content"]],val=>commit(()=>d.placement=val)),checkbox("Show gallery",d.gallery,val=>{d.gallery=val;renderCanvas()}),checkbox("Show specifications",d.specs,val=>{d.specs=val;renderCanvas()}),checkbox("Show installation & care",d.care,val=>{d.care=val;renderCanvas()}),choice("Image fit",d.image_fit,[["cover","Fill gallery frame"],["contain","Show complete image"]],val=>commit(()=>d.image_fit=val)),choice("Customer buttons",d.actions,[["both","Shop now + Get quote"],["shop","Shop now only"],["quote","Get quote only"]],val=>commit(()=>d.actions=val)),btn("Edit theme & typography",()=>{tab="page";renderInspector()},"ve-view"));
 p.append(h("Product text & button colours"));
 for(const [label,key,defaultColor] of [["Product title colour","title_color",doc.design.theme==="dark"?"#fff8ef":"#211b16"],["Description colour","description_color",doc.design.theme==="dark"?"#c7bcaf":"#50483f"],["Price colour","price_color",doc.design.theme==="dark"?"#fff8ef":"#211b16"],["Primary button colour","button_color","#c4141b"],["Primary button text colour","button_text_color","#ffffff"]]){
  const input=el("input");input.type="color";input.value=d[key]||defaultColor;input.disabled=!editable;input.oninput=()=>{d[key]=input.value;changed();renderCanvas()};input.onchange=record;p.append(field(label,input),btn("Reset "+label.toLowerCase(),()=>commit(()=>d[key]="")))
 }
}
function renderInspector(){document.querySelectorAll(".ve-tabs button").forEach(b=>b.setAttribute("aria-selected",String(b.dataset.tab===tab)));const p=$("ve-inspector-content");p.replaceChildren();if(tab==="product"&&doc.product){renderProductInspector(p);return}if(tab==="page"){p.append(el("h3","","Page appearance"),choice("Theme",doc.design.theme,[["dark","Wall & Floor dark"],["light","Warm light"]],v=>pageChange("theme",v)),choice("Typography",doc.design.font,fontOptions.slice(1),v=>pageChange("font",v)),num("Content width",doc.design.width,560,1200,10,v=>doc.design.width=v),num("Paragraph size",doc.design.text_size,12,28,1,v=>doc.design.text_size=v),num("Heading size",doc.design.heading_size,24,64,1,v=>doc.design.heading_size=v),num("Line height",doc.design.line_height,1.2,2.4,.1,v=>doc.design.line_height=v,""),num("Default block spacing",doc.design.gap,0,100,2,v=>doc.design.gap=v),checkbox("Section divider lines",doc.design.section_lines,v=>doc.design.section_lines=v),h("Page details"),choice("Category",doc.category,[["","Uncategorized"],...state.categories.map(x=>[x.id,x.name])],v=>commit(()=>doc.category=v?Number(v):null)),textInput("URL slug",doc.slug,v=>doc.slug=v));if(state.source)p.lastChild.querySelector("input").disabled=true;return}
 if(tab==="seo"){p.append(el("h3","","Search appearance"),textInput("SEO title",doc.seo_title,v=>doc.seo_title=v),textInput("Meta description",doc.seo_description,v=>doc.seo_description=v,true),el("p","","Canonical URL: https://www.wallnfloor.com/"+doc.slug+".html"),el("p","","Staging exports remain noindex until live publishing is connected."));return}
 if(selected==="product"&&doc.product){renderProductInspector(p);return}if(selected==="hero"){p.append(el("h3","","Title & hero"),el("p","","Click the title or introduction directly on the page to edit it."),imageSettings(doc.hero,"hero"),h("Page style"),btn("Edit theme & typography",()=>{tab="page";renderInspector()},"ve-view"));return}
 if(selected==="body"){p.append(el("h3","","Opening paragraph"),el("p","","Click directly in the canvas to edit the introduction. Page typography and spacing apply."),btn("Page appearance",()=>{tab="page";renderInspector()},"ve-view"));return}
 const b=selectedBlock();if(!b){p.append(el("p","","Select a block."));return}const i=selected;
 p.append(el("h3","",typeNames[b.kind]),el("p","","Edit text directly on the canvas. Changes below update the layout immediately."));
 if(editable){const row=el("div","ve-button-row");row.append(btn("↑ Up",()=>move(i,i-1)),btn("↓ Down",()=>move(i,i+1)),btn("Duplicate",()=>duplicate(i)),btn("Delete",()=>remove(i),"ve-danger"));p.append(row)}
 if(b.kind==="text"||b.kind==="table"||b.kind==="heading"){p.append(textInput(b.kind==="heading"?"Heading":"Heading (optional)",b.heading,v=>b.heading=v))}
 if(b.kind==="image"||b.kind==="card"){p.append(h("Image"),imageSettings(b.image,i),num("Image width",b.design.image_width,25,100,5,v=>b.design.image_width=v,"%"))}
 if(b.kind==="card"||b.kind==="link"){p.append(choice("Link to page",b.target,[["","Select a page"],...state.targets.map(x=>[x.id,x.title+" ("+x.slug+")"])],v=>commit(()=>b.target=v?Number(v):null,false)))}
 if(b.kind==="separator")p.append(choice("Line style",b.design.line,[["thin","Subtle line"],["accent","Red accent"],["double","Double gold"]],v=>blockChange("line",v)));
 else if(b.kind==="spacer")p.append(num("Space height",b.design.height,8,180,4,v=>b.design.height=v));
 else {p.append(h("Typography"),choice("Font",b.design.font,fontOptions,v=>blockChange("font",v)),choice("Font weight",b.design.weight,[["inherit","Default"],["400","Regular"],["500","Medium"],["600","Semibold"],["700","Bold"]],v=>blockChange("weight",v)),choice("Alignment",b.design.align,[["left","Left"],["center","Center"],["right","Right"],["justify","Justify"]],v=>blockChange("align",v)));
 const size=el("input");size.type="number";size.min=0;size.max=72;size.value=b.design.size;size.disabled=!editable;size.onchange=()=>{let v=Number(size.value);if(v!==0)v=Math.max(12,Math.min(72,Math.round(v)));size.value=v;blockChange("size",v)};p.append(field("Font size (0 = theme default)",size));
 const color=el("input");color.type="color";color.value=b.design.color||"#c7bcaf";color.disabled=!editable;color.oninput=()=>{b.design.color=color.value;applyDesign();changed()};color.onchange=record;p.append(field("Text color",color),btn("Reset text color",()=>blockChange("color","")))}
 p.append(h("Spacing"),num("Space before",b.design.top,0,120,2,v=>b.design.top=v),num("Space after",b.design.gap,-1,120,1,v=>b.design.gap=v));
 if(editable)p.append(btn("Reset block style",()=>{commit(()=>b.design={...state.blockDefaults},false);renderInspector()}));
}
function renderWorkflow(){const form=$("ve-workflow");if(!form)return;form.querySelectorAll("button").forEach(x=>x.remove());const addAction=(label,value)=>{const b=el("button","",label);b.type="submit";b.name="action";b.value=value;form.append(b)};if(state.status==="draft")addAction("Submit for review","review");else if(state.status==="review"){if(state.canApprove)addAction("Approve staging revision","approve");addAction("Return to draft","reopen")}else addAction("Reopen draft","reopen");const ex=$("ve-export");if(ex)ex.hidden=state.status!=="approved"}
function renderAll(){renderCanvas();renderOutline();renderInspector();renderWorkflow();updateStatus()}
function move(from,to){if(!editable||to<0||to>=doc.blocks.length||from===to)return;commit(()=>{const b=doc.blocks.splice(from,1)[0];doc.blocks.splice(to,0,b);selected=to});select(to,true)}
function duplicate(i){commit(()=>{const b=JSON.parse(JSON.stringify(doc.blocks[i]));b.id=null;doc.blocks.splice(i+1,0,b);selected=i+1});select(i+1,true)}
function remove(i){commit(()=>{doc.blocks.splice(i,1);selected=doc.blocks.length?Math.min(i,doc.blocks.length-1):"hero"});select(selected,true)}
function openInsert(at){if(!editable||preview)return;insertAt=at;$("ve-inserter").showModal()}
function add(kind,headingOnly=false){const index=insertAt;commit(()=>{doc.blocks.splice(index,0,{id:null,kind,heading:"",text:"",rich:"",image:null,target:null,design:{...state.blockDefaults}});selected=index});$("ve-inserter").close();select(index,true);if(kind==="image"||kind==="card")openMedia(index);else{const node=root.querySelector('[data-select="'+index+'"]');const field=node&&node.querySelector(headingOnly?"h2[contenteditable]":"[contenteditable].doc-copy");if(field)field.focus()}}
const blocks=[["text","T","Paragraph",false],["heading","H","Heading",true],["image","▧","Image",false],["separator","━","Separator",false],["spacer","↕","Spacer",false],["faq","?","FAQ",false],["card","▣","Collection card",false],["link","↗","Related link",false],["table","▤","Table text",false]];
blocks.forEach(([type,icon,label,headingOnly])=>{const b=btn("",()=>add(type,headingOnly));b.append(el("b","",icon),el("span","",label));$("ve-block-options").append(b)});
function applyImage(item){mediaMap.set(item.id,item);const target=mediaTarget;commit(()=>{if(target==="hero")doc.hero=item.id;else if(target==="product-image")productVariant().image=item.id;else if(target==="product-gallery"){const v=productVariant();if(!v.gallery.includes(item.id))v.gallery.push(item.id)}else if(doc.blocks[target])doc.blocks[target].image=item.id});$("ve-media").close();select(String(target).startsWith("product-")?"product":target,true)}
async function loadMedia(){const seq=++mediaRequest;const grid=$("ve-media-grid");grid.replaceChildren(el("p","","Loading images…"));try{const r=await fetch(state.mediaUrl+"?q="+encodeURIComponent($("ve-media-search").value)+"&p="+mediaPage,{credentials:"same-origin"});if(!r.ok)throw Error("Could not load media library.");const data=await r.json();if(seq!==mediaRequest)return;grid.replaceChildren();mediaPages=data.pages;mediaPage=data.page;$("ve-media-count").textContent="Page "+mediaPage+" of "+mediaPages;$("ve-media-prev").disabled=mediaPage<=1;$("ve-media-next").disabled=mediaPage>=mediaPages;data.items.forEach(item=>{const b=btn("",()=>applyImage(item));if(item.url){const img=el("img");img.src=item.url;img.alt=item.alt||item.title;img.loading="lazy";img.onerror=()=>{img.hidden=true};b.append(img)}else b.append(el("div","ve-media-thumb-empty","Reference only"));b.append(el("span","",item.title),el("small","",item.rights?"Rights confirmed":"Needs review"));b.disabled=!item.url;grid.append(b)});if(!data.items.length)grid.append(el("p","","No matching images. Upload an image to get started."))}catch(e){grid.replaceChildren(el("p","",e.message))}}
function openMedia(target){if(!editable||preview||(String(target).startsWith("product-")&&!productEditable))return;mediaTarget=target;mediaPage=1;$("ve-media-search").value="";$("ve-media-error").textContent="";if($("ve-upload-form"))$("ve-upload-form").hidden=true;$("ve-media").showModal();loadMedia()}
let searchTimer;$("ve-media-search").oninput=()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{mediaPage=1;loadMedia()},250)};$("ve-media-prev").onclick=()=>{if(mediaPage>1){mediaPage--;loadMedia()}};$("ve-media-next").onclick=()=>{if(mediaPage<mediaPages){mediaPage++;loadMedia()}};
const csrf=$("editor-csrf").querySelector("input").value;
if($("ve-upload-toggle"))$("ve-upload-toggle").onclick=()=>{$("ve-upload-form").hidden=!$("ve-upload-form").hidden};
if($("ve-upload-form"))$("ve-upload-form").onsubmit=async e=>{e.preventDefault();const form=e.currentTarget;const submit=form.querySelector("button");submit.disabled=true;$("ve-media-error").textContent="Uploading…";try{const r=await fetch(state.uploadUrl,{method:"POST",headers:{"X-CSRFToken":csrf},body:new FormData(form),credentials:"same-origin"});const data=await r.json();if(!r.ok)throw Error(data.error||"Upload failed.");form.reset();applyImage(data.item)}catch(err){$("ve-media-error").textContent=err.message}finally{submit.disabled=false}};
async function save(){if(!editable||busy)return;record();if(!isDirty())return;busy=true;document.activeElement.blur();workspace.inert=true;$("ve-save").disabled=true;setStatus("Saving draft…");try{const res=await fetch(state.saveUrl,{method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf},body:JSON.stringify({token,document:doc}),credentials:"same-origin"});const data=await res.json();if(!res.ok)throw Error(data.error||"Save failed.");window.wfDraft?.clear();doc=data.document;token=data.token;saved=JSON.stringify(doc);state.status=data.status;history=[saved];hist=0;renderAll();setStatus("Draft saved") }catch(e){setStatus(e.message,true);$("ve-save").disabled=false}finally{busy=false;workspace.inert=false;if(!isDirty())updateStatus()}}
if($("ve-save"))$("ve-save").onclick=save;
if($("ve-add"))$("ve-add").onclick=()=>openInsert(typeof selected==="number"?selected+1:0);
if($("ve-undo"))$("ve-undo").onclick=undo;if($("ve-redo"))$("ve-redo").onclick=redo;
$("ve-hero-outline").onclick=()=>select("hero",true);if($("ve-product-outline"))$("ve-product-outline").onclick=()=>select("product",true);$("ve-body-outline").onclick=()=>select("body",true);
document.querySelectorAll("[data-tab]").forEach(b=>b.onclick=()=>{tab=b.dataset.tab;renderInspector()});
document.querySelectorAll("[data-device]").forEach(b=>b.onclick=()=>{$("ve-canvas").dataset.device=b.dataset.device;document.querySelectorAll("[data-device]").forEach(x=>{if(x.tagName==="BUTTON")x.setAttribute("aria-pressed",String(x===b))})});
$("ve-preview-mode").onclick=()=>{preview=!preview;workspace.classList.toggle("is-preview",preview);$("ve-preview-mode").textContent=preview?"Return to editing":"Preview layout";$("ve-preview-mode").setAttribute("aria-pressed",String(preview));renderCanvas()};
$("ve-toggle-outline").onclick=()=>{workspace.classList.toggle("no-outline");$("ve-toggle-outline").setAttribute("aria-expanded",String(!workspace.classList.contains("no-outline")))};
$("ve-toggle-inspector").onclick=()=>{workspace.classList.toggle("no-inspector");$("ve-toggle-inspector").setAttribute("aria-expanded",String(!workspace.classList.contains("no-inspector")))};
document.querySelectorAll("[data-close]").forEach(b=>b.onclick=()=>$(b.dataset.close).close());
document.querySelectorAll("[data-format]").forEach(b=>{b.onmousedown=e=>e.preventDefault();b.onclick=()=>{if(!editable||preview||!activeRich||!root.contains(activeRich)){setStatus("Select paragraph text first.",true);return}const cmd=b.dataset.format;let val=null;if(cmd==="createLink"){val=window.prompt("Enter an HTTPS link");if(!val)return;try{const u=new URL(val);if(u.protocol!=="https:"||u.username||u.password)throw Error()}catch(e){setStatus("Use a valid HTTPS link.",true);return}}activeRich.focus();document.execCommand(cmd,false,val);activeRich.dispatchEvent(new Event("input",{bubbles:true}));record()}});
if($("ve-workflow"))$("ve-workflow").onsubmit=e=>{if(isDirty()){e.preventDefault();setStatus("Save your draft before changing its review status.",true)}};
let leaving=false;
$("ve-exit").onclick=e=>{if(busy||isDirty()){e.preventDefault();if(!busy)$("exit-confirm").showModal()}};
$("save-exit").onclick=async()=>{$("exit-confirm").close();await save();if(!isDirty()&&!busy)location.assign($("ve-exit").href)};
$("keep-local").onclick=()=>{if(window.wfDraft?.put({token,doc,media:[...mediaMap.values()]})){leaving=true;location.assign($("ve-exit").href)}else alert("Local storage is unavailable. Use Save and exit.")};
$("discard-exit").onclick=()=>{window.wfDraft?.clear();leaving=true;location.assign($("ve-exit").href)};
window.addEventListener("beforeunload",e=>{if(!leaving&&isDirty()){e.preventDefault();e.returnValue=""}});
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();save()}});
if(!editable)workspace.classList.add("ve-readonly");
if(window.innerWidth<=800){workspace.classList.add("no-outline");$("ve-toggle-outline").setAttribute("aria-expanded","false")}
const pending=window.wfDraft?.get();
if(editable&&pending?.doc&&pending.token===token&&JSON.stringify(pending.doc)!==saved){
 if(confirm("Restore your unsaved browser draft for this page?")){
  doc=pending.doc;for(const item of pending.media||[])mediaMap.set(item.id,item);
  history.push(JSON.stringify(doc));hist=1
 }else window.wfDraft.clear()
}
renderAll();
})();
