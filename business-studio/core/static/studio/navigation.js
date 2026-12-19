(()=>{
"use strict";
const $=id=>document.getElementById(id), data=JSON.parse($("nav-data").textContent);
const names={header:"Header",drawer:"Hamburger",footer:"Footer",top:"Header extra",bottom:"Footer extra",hero:"Home categories"};
const parent=()=>({top:"header",bottom:"footer"})[area]||area;
const csrf=document.querySelector('[name=csrfmiddlewaretoken]').value;
let state=structuredClone(data.state), area=Object.hasOwn(names,data.area)?data.area:"header";
let width="100%",dirty=false,editing,drag;
const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
function button(text,fn,cls=""){const b=el("button",text,cls);b.type="button";b.onclick=fn;return b}
const group=k=>state.links.filter(x=>x.location===k);
const pageBy=id=>data.pages.find(x=>x.id===id);
const assetBy=id=>data.media.find(x=>x.id===id);
function notice(text,error=false){$("notice").textContent=text;$("notice").className=error?"error":""}
function changed(full=true){dirty=true;const kept=window.wfDraft?.put({token:data.token,state});notice(kept?"Browser draft saved · Apply with Save navigation":"Unsaved changes");$("save-nav").disabled=$("reset-nav").disabled=false;if(full)render();else preview()}
const placements={
 header:[["auto","Automatic"],["left","Left of logo"],["right","Right of logo"],["actions","Action buttons"]],
 drawer:[["auto","Automatic"],["main","Main links"],["categories","Category grid"],["actions","Action buttons"]],
 footer:[["auto","Automatic"],["main","Main links"],["social","Social links"]],
 top:[["auto","Extra header row"]],bottom:[["auto","Extra footer row"]],hero:[["auto","Home category bar"]]
};
function slot(x){
 if(x.placement&&x.placement!=="auto")return x.placement;
 const slug=pageBy(x.page)?.slug;
 if(x.location==="header")return x.appearance!=="link"?"actions":["index","about-us","contact-us"].includes(slug)?"left":"right";
 if(x.location==="drawer")return x.appearance!=="link"?"actions":["wallpapers","wall-panels","wall-blinds","ceiling","moulding","flooring","motorized-curtains","turnkey-interior-works"].includes(slug)?"categories":"main";
 if(x.location==="footer")return /https:\/\/(www\.)?(facebook|instagram)\.com\//.test(x.external_url||"")?"social":"main";
 return x.location;
}
function actionLabel(x){
 if(x.action==="whatsapp")return "WhatsApp · "+x.contact_value;
 if(x.action==="phone")return "Call · "+x.contact_value;
 if(x.action==="email")return "Email · "+x.contact_value;
 return x.page?(pageBy(x.page)?.slug||"")+".html":x.external_url;
}
function links(items,cls){
 const box=el("nav","",cls);
 for(const x of items){
  const a=el("a",x.label,"nb-link nb-"+(x.appearance||"link")+" nb-"+(x.button_size||"compact"));
  a.title=actionLabel(x)+(x.new_tab?" · New tab":"");
  a.tabIndex=0;a.setAttribute("role","button");a.style.cursor="pointer";
  a.onclick=()=>edit(x);a.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();edit(x)}};
  box.append(a)
 }
 return box
}
function bar(k){
 const o=state.options,n=el(k,"","nb-bar nb-"+k),pos=o[k+"_position"];
 n.dataset.pos=pos;
 const visible=o[k+"_visible"],items=group(k).filter(x=>x.active);
 if(visible){
  const logo=el("a","","nb-logo"),pic=assetBy(o[k+"_logo"]);
  logo.style.setProperty("--wide",o[k+"_width"]+"px");logo.style.setProperty("--compact",o[k+"_mobile"]+"px");
  if(pic){const img=el("img");img.src=pic.url;img.alt=pic.alt||pic.title;img.onerror=()=>notice("Logo unavailable. Choose another image.",true);logo.append(img)}
  else {const mark=el("span");mark.append("WALL ",el("b","&")," FLOOR");logo.append(mark)}
  n.append(logo)
 }
 if(k==="header"){
  n.append(links(items.filter(x=>slot(x)==="left"),"nb-first"));
  n.append(links(items.filter(x=>slot(x)!=="left"),"nb-last"));
 }else{
  n.append(links(items.filter(x=>slot(x)==="main"),"nb-first"));
  n.append(links(items.filter(x=>slot(x)==="social"),"nb-last"));
 }
 if(k==="header"){
  const drawer=el("details","","nb-drawer"),mobile=group("drawer").filter(x=>x.active);
  drawer.append(el("summary","☰ "+o.drawer_label),links(mobile.length?mobile:items,""));drawer.open=area==="drawer";n.append(drawer);
  drawer.ontoggle=()=>{$("sample").classList.toggle("open",drawer.open)}
 }else{
  n.dataset.style=o.footer_style;
  if(o.footer_text)n.append(el("small",o.footer_text))
 }
 return n
}
function preview(){
 const s=$("sample");s.style.width=width==="100%"?"1200px":width;
 s.style.maxWidth="none";
 s.style.zoom=Math.min(1,(s.parentElement.clientWidth-20)/parseInt(s.style.width));s.classList.toggle("open",area==="drawer");
 const sample=el("div","Your page content","sample");
 const hero=group("hero").filter(x=>x.active);
 if(area==="hero"&&hero.length){sample.append(links(hero,"nb-bar nb-extra"))}
 s.replaceChildren(bar("header"),sample,bar("footer"));
 for(const where of ["top","bottom"]){
  const items=group(where).filter(x=>x.active);
  if(items.length)s[where==="top"?"prepend":"append"](links(items,"nb-bar nb-extra"))
 }
 $("devices").querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.width===width));
}
function move(item,target){
 if(!target||item===target)return;
 const list=state.links,index=list.indexOf(target);
 list.splice(list.indexOf(item),1);list.splice(index,0,item);changed()
}
function rows(){
 const list=group(area),box=$("rows");box.replaceChildren();
 const tabs=$("subtabs");tabs.replaceChildren();
 if(!["drawer","hero"].includes(parent()))for(const id of [parent(),parent()==="header"?"top":"bottom"]){
  const tab=button(id===parent()?"Main menu":"Extra menu",()=>{area=id;render()});
  tab.setAttribute("aria-pressed",area===id);tabs.append(tab)
 }
 $("group").textContent=names[area]+" links · "+list.length;
 $("hint").textContent=({hero:"Home page collection cards, in their original order and design.",top:"Optional strip above the header. Leave empty to hide.",bottom:"Optional strip below the footer. Leave empty for one line.",header:"Top of every page. On small screens the hamburger replaces these links.",drawer:"Opens from ☰ Menu. If no links are visible, the header links are used.",footer:"Bottom of every page. Choose a layout in Footer settings."})[area]+" Drag to reorder or use ↑ ↓.";
 if(!list.length)box.append(el("p","No links yet. Use Add link to get started."));
 list.forEach((x,i)=>{
  const row=el("div","","line item"),name=el("div",x.label,"name");
  name.append(el("small",(x.active?"":"Hidden · ")+(slot(x)?slot(x)+" · ":"")+(x.appearance==="primary"?"Solid button · ":x.appearance==="outline"?"Outline button · ":"")+actionLabel(x)));
  row.draggable=true;row.ondragstart=e=>{drag=x;e.dataTransfer.setData("text/plain",x.label)};
  row.ondragover=e=>{e.preventDefault();row.classList.add("drop")};row.ondragleave=()=>row.classList.remove("drop");
  row.ondrop=e=>{e.preventDefault();row.classList.remove("drop");if(drag)move(drag,x);drag=null};
  row.ondragend=()=>{drag=null};
  row.append(el("span","⠿","grip"),name);
  for(const d of [-1,1]){
   const b=button(d===-1?"↑":"↓",()=>move(x,list[i+d]));b.disabled=!list[i+d];b.title=d===-1?"Move up":"Move down";b.setAttribute("aria-label",b.title+" "+x.label);row.append(b)
  }
  row.append(button("Edit",()=>edit(x)),button(x.active?"Hide":"Show",()=>{x.active=!x.active;changed()}));
  if(data.canDelete||!x.id)row.append(button("Delete",()=>{if(confirm("Remove "+x.label+" from "+names[area]+"? The page will stay.")){state.links.splice(state.links.indexOf(x),1);changed()}},"danger"));
  box.append(row)
 })
}
function settings(){
 const box=$("settings"),o=state.options,k=parent();
 box.replaceChildren(el("strong",names[k]+" settings","heading"));
 function field(key,title,choices,max){
  const label=el("label",title,"field"),control=el(choices?"select":"input");control.id="setting-"+key;
  if(choices){for(const [v,t] of choices)control.add(new Option(t,v));control.value=o[key]??""}
  else if(typeof o[key]==="number"){control.type="range";control.min=60;control.max=max;control.value=o[key];label.firstChild.nodeValue=title+" · "+o[key]+"px"}
  else{control.maxLength=max;control.value=o[key]}
  control.oninput=()=>{
   o[key]=control.type==="range"?Number(control.value):key.endsWith("_logo")?(Number(control.value)||null):control.value;
   if(control.type==="range")label.firstChild.nodeValue=title+" · "+o[key]+"px";
   changed(false)
  };
  label.append(control);box.append(label)
 }
 if(k==="hero"){box.append(el("p","These links update the original homepage category bar. Blog filters are unchanged."));return}
 if(k==="header"){
  const cb=el("input"),label=el("label");cb.type="checkbox";cb.checked=o.sound_visible;
  cb.onchange=()=>{o.sound_visible=cb.checked;changed(false)};
  label.append(cb," Show native sound control where supported");box.append(label);
 }
 if(k==="drawer"){
  field("drawer_label","Menu button text",null,30);
  if(data.canAdd)box.append(button("Add missing header links",()=>{
   for(const x of group("header").filter(x=>x.active)){
    if(!group("drawer").some(y=>x.page===y.page&&x.external_url===y.external_url&&x.action===y.action&&x.contact_value===y.contact_value&&x.contact_message===y.contact_message))state.links.push({...x,id:null,location:"drawer"})
   }changed()
  }));
  return
 }
 if(k==="footer"){
  field("footer_style","Footer layout",[["line","One line"],["stack","Stacked"],["columns","Columns"]]);
  field("footer_text","Optional text or copyright",null,240);
  box.append(el("p","Long single rows scroll on desktop. Links wrap on mobile."))
 }
 const visible=el("input"),label=el("label");visible.type="checkbox";visible.checked=o[k+"_visible"];
 visible.onchange=()=>{o[k+"_visible"]=visible.checked;changed()};
 label.append(visible," Show "+names[k].toLowerCase()+" logo");box.append(label);
 if(!visible.checked)return;
 field(k+"_logo","Logo image",[["","Wall & Floor wordmark"],...data.media.map(a=>[a.id,a.title+" · #"+a.id])]);
 if(data.canUpload)box.append(button("Upload new logo",()=>{$("upload-error").textContent="";$("upload-dialog").showModal()}));
 const other=k==="header"?"footer":"header";
 box.append(button("Use "+other+" logo",()=>{o[k+"_logo"]=o[other+"_logo"];changed()}));
 field(k+"_position","Logo position",[["left","Left"],["center","Center"],["right","Right"]]);
 field(k+"_width","Desktop width",null,320);field(k+"_mobile","Mobile width",null,220)
}
function render(){
 $("tabs").querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.area===parent()));
 $("reset-nav").disabled=$("save-nav").disabled=!dirty;
 rows();settings();preview()
}
function pages(){
 const q=$("search").value.toLowerCase(),select=$("page");select.replaceChildren(new Option("Choose a page",""));
 for(const p of data.pages)if((p.title+" "+p.slug).toLowerCase().includes(q))select.add(new Option(p.title+" · "+p.slug+".html",p.id))
}
function placementOptions(value){
 const select=$("placement");select.replaceChildren();
 for(const [key,name] of placements[$("location").value])select.add(new Option(name,key));
 select.value=value||"auto";if(!select.value)select.value="auto";
}
function actionFields(){
 const type=$("type").value,local=type==="page",external=type==="url",contact=!local&&!external;
 $("internal").hidden=!local;$("external").hidden=!external;$("contact").hidden=!contact;
 $("message-field").hidden=type!=="whatsapp";
 $("address").disabled=!external;$("page").disabled=!local;
 $("address").required=external;$("page").required=local;
 const v=$("contact-value");v.disabled=!contact;v.required=contact;
 v.type=type==="email"?"email":"tel";
 v.placeholder=type==="email"?"hello@example.com":"+923001234567";
 $("contact-label").textContent=type==="email"?"Email address":"International phone number, including + country code";
 if(type==="email")v.removeAttribute("pattern");
 else v.pattern="[+][1-9][0-9]{6,14}";
 $("contact-message").disabled=type!=="whatsapp";
 const tab=type==="phone"||type==="email";$("tab-field").hidden=tab;
 $("new-tab").disabled=tab;if(tab)$("new-tab").checked=false;
 $("size-field").hidden=$("appearance").value==="link";
 describeAction()
}
function describeAction(){
 const t=$("type").value;
 let desc="";
 if(t==="page")desc="Opens "+(pageBy(Number($("page").value))?.title||"the selected page");
 else if(t==="url")desc="Opens "+($("address").value||"the website address");
 else if(t==="whatsapp")desc="Opens a WhatsApp chat with "+($("contact-value").value||"the specified number")+( $("contact-message").value?" and pre-fills the message.":".");
 else if(t==="phone")desc="Opens the device's dialer for "+($("contact-value").value||"the specified number")+".";
 else desc="Opens the email app for "+($("contact-value").value||"the specified address")+".";
 $("action-preview").textContent=desc+($("new-tab").checked?" (New tab)":"")
}
function edit(item){
 editing=item;$("edit-title").textContent=(item?"Edit":"Add")+" link or button";
 $("label").value=item?.label||"";$("location").value=item?.location||area;placementOptions(item?.placement);
 $("type").value=item?.action&&item.action!=="link"?item.action:item?.external_url?"url":"page";
 $("search").value="";pages();$("page").value=item?.page||"";$("address").value=item?.external_url||"";
 $("contact-value").value=item?.contact_value||"";$("contact-message").value=item?.contact_message||"";
 // Recognize the original imported WhatsApp CTA without losing its preset text.
 try{
  const url=new URL(item?.external_url||"");
  if(url.origin==="https://wa.me"&&/^\/[1-9][0-9]{6,14}$/.test(url.pathname)&&
     [...url.searchParams.keys()].every(k=>k==="text")&&!url.hash){
   $("type").value="whatsapp";$("contact-value").value="+"+url.pathname.slice(1);
   $("contact-message").value=url.searchParams.get("text")||""
  }
 }catch{}
 $("appearance").value=item?.appearance||"link";$("button-size").value=item?.button_size||"compact";
 $("new-tab").checked=item?.new_tab??false;$("active").checked=item?.active??true;
 actionFields();$("link-dialog").showModal();$("label").focus()
}
$("link-form").onsubmit=e=>{
 e.preventDefault();const t=$("type").value,local=t==="page",external=t==="url";
 const x={id:editing?.id??null,label:$("label").value.trim(),location:$("location").value,placement:$("placement").value,
 page:local?Number($("page").value):null,external_url:external?$("address").value.trim():"",
 active:$("active").checked,appearance:$("appearance").value,button_size:$("button-size").value,
 new_tab:!$("new-tab").disabled&&$("new-tab").checked,action:local||external?"link":t,
 contact_value:local||external?"":$("contact-value").value.trim(),
 contact_message:t==="whatsapp"?$("contact-message").value.trim():""};
 if(!x.label)return $("label").focus();
 if(editing)Object.assign(editing,x);else state.links.push(x);
 area=x.location;$("link-dialog").close();changed()
};
$("search").oninput=pages;$("type").onchange=()=>{if($("type").value==="whatsapp")$("new-tab").checked=true;actionFields()};
$("appearance").onchange=actionFields;$("location").onchange=()=>placementOptions();
for(const id of ["address","contact-value","contact-message","new-tab"])$(id).oninput=describeAction;
$("page").onchange=()=>{if(!$("label").value)$("label").value=(pageBy(Number($("page").value))?.title||"").slice(0,100);describeAction()};
$("add-link").hidden=!data.canAdd;$("add-link").onclick=()=>edit(null);
document.querySelectorAll("#nb [data-close]").forEach(b=>b.onclick=()=>b.closest("dialog").close());
$("tabs").onclick=e=>{if(e.target.dataset.area){area=e.target.dataset.area;render()}};
$("devices").onclick=e=>{if(e.target.dataset.width){width=e.target.dataset.width;preview()}};
$("reset-nav").onclick=()=>{if(confirm("Discard all unsaved menu and logo changes?")){window.wfDraft?.clear();state=structuredClone(data.state);dirty=false;notice("Changes discarded");render()}};
async function send(url,body,json=false){
 const headers={"X-CSRFToken":csrf};if(json)headers["Content-Type"]="application/json";
 const response=await fetch(url,{method:"POST",headers,body});
 if(!response.headers.get("Content-Type")?.includes("application/json"))throw Error("Request failed. Check your session and file size.");
 const result=await response.json();if(!response.ok)throw Error(result.error);return result
}
$("upload-form").onsubmit=async e=>{
 e.preventDefault();const form=e.target;form.inert=true;
 try{const {item}=await send(form.action,new FormData(form));data.media.unshift(item);state.options[parent()+"_logo"]=item.id;$("upload-dialog").close();form.reset();changed()}
 catch(err){$("upload-error").textContent=err.message}finally{form.inert=false}
};
$("save-nav").onclick=async()=>{
 $("nb").inert=true;notice("Saving…");
 try{const result=await send(location.pathname,JSON.stringify({...state,token:data.token}),true);
 window.wfDraft?.clear();data.token=result.token;data.state=result.state;state=structuredClone(result.state);dirty=false;render();notice("Saved for all CMS pages")}
 catch(err){notice(err.message,true)}finally{$("nb").inert=false}
};
new ResizeObserver(()=>{const s=$("sample");s.style.zoom=Math.min(1,(s.parentElement.clientWidth-20)/parseInt(s.style.width))}).observe($("sample").parentElement);
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=""}});
const draftToolbar=document.querySelector('.wf-workbar');
if(draftToolbar){
 const keep=button("Save browser draft",()=>{if(window.wfDraft?.put({token:data.token,state}))notice("Browser draft saved. This does not publish changes.")});
 draftToolbar.prepend(keep)
}
const recovery=window.wfDraft?.get();
if(recovery?.state&&recovery.token===data.token){
 if(confirm("Resume your unsaved navigation draft?")){state=recovery.state;dirty=true;notice("Recovered browser draft")}else window.wfDraft.clear()
}
render()
})();
