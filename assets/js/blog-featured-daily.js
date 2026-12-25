/* Daily editorial selection; Pakistan Standard Time (UTC+05:00). No API or storage. */
(function(){
'use strict';
function dayNumber(now=Date.now()){
  return Math.floor((now+5*60*60*1000)/86400000);
}

function chooseDaily(articles,day){
  const unique=new Map();
  for(const article of articles) if(article && article.href && article.category && !unique.has(article.href)) unique.set(article.href,article);
  const groups=new Map();
  for(const article of unique.values()){
    if(!groups.has(article.category))groups.set(article.category,[]);
    groups.get(article.category).push(article);
  }
  const lists=[...groups.values()], n=lists.length;
  const mod=(a,b)=>((a%b)+b)%b;
  if(n<3){
    const all=[...unique.values()];
    return Array.from({length:Math.min(3,all.length)},(_,i)=>all[mod(day*3+i,all.length)]);
  }
  const offsets=n>=6?[0,2,4]:[0,1,2];
  return offsets.map(offset=>{
    const index=day+offset;
    const list=lists[mod(index,n)];
    return list[mod(Math.floor(index/n),list.length)];
  });
}

function readArticles(doc){
  return [...doc.querySelectorAll('.blog-post-card[data-category]')].flatMap(card=>{
    const href=card.getAttribute('href'), category=(card.getAttribute('data-category')||'').trim();
    const img=card.querySelector('.blog-card-img-wrapper img'), title=card.querySelector('.wf-journal-card-title'), description=card.querySelector('.blog-card-content p'), meta=card.querySelector('.wf-journal-card-meta span');
    if(!href || !/^blog-[\w-]+\.html$/.test(href) || !category || !img || !title || !description || !meta) return [];
    const src=img.getAttribute('src');
    if(!src || !/^assets\/[\w./-]+(?:\?[\w=&.-]+)?$/.test(src))return [];
    const parts=meta.textContent.trim().split(/\s*·\s*/);
    const time=parts.pop();
    if(!title.textContent.trim() || !description.textContent.trim() || !/^\d+\s+min read$/i.test(time||''))return [];
    return [{href,category,title:title.textContent.trim(),description:description.textContent.trim(),kind:parts.join(' · ')||category,time,src,alt:img.getAttribute('alt')||'',width:img.getAttribute('width'),height:img.getAttribute('height'),srcset:img.getAttribute('srcset')}];
  });
}

function applyDaily(doc,day){
  const feature=doc.querySelector('.wf-journal-feature');
  if(!feature)return false;
  const chosen=chooseDaily(readArticles(doc),day);
  const slots=[feature.querySelector('.wf-journal-lead'),...feature.querySelectorAll('.wf-journal-feature-side > a')];
  if(chosen.length!==3 || slots.length!==3 || !slots[0])return false;
  const targets=slots.map((slot,i)=>({
    slot,img:slot.querySelector('img'),title:slot.querySelector('h2'),eyebrow:slot.querySelector('.wf-journal-eyebrow'),read:slot.querySelector('.wf-journal-read'),description:slot.querySelector('p')
  }));
  if(targets.some(t=>!t.img||!t.title||!t.eyebrow||!t.read||!t.description))return false;
  targets.forEach((t,i)=>{
    const a=chosen[i];
    t.slot.setAttribute('href',a.href);
    t.img.setAttribute('alt',a.alt);
    for(const key of ['width','height']){
      if(/^[1-9]\d*$/.test(a[key]||''))t.img.setAttribute(key,a[key]);else t.img.removeAttribute(key);
    }
    if(a.srcset){
      t.img.setAttribute('sizes',i===0?'(max-width: 900px) calc(100vw - 40px), (max-width: 1336px) 52vw, 680px':'(max-width: 540px) calc(100vw - 32px), (max-width: 900px) 46vw, 25vw');
      t.img.setAttribute('srcset',a.srcset);
    }else{t.img.removeAttribute('srcset');t.img.removeAttribute('sizes');}
    t.img.setAttribute('src',a.src);
    t.title.textContent=a.title;
    t.eyebrow.textContent=i===0?'Today’s selection · '+a.time:a.kind;
    if(t.description)t.description.textContent=a.description;
    t.read.textContent=i===0?'Explore the story →':a.time+' →';
  });
  return true;
}

function startDaily(doc,win){
  let current=null,timer=null,renderedFeature=null,queued=false;
  function refresh(){
    const now=Date.now(), day=dayNumber(now);
    const feature=doc.querySelector('.wf-journal-feature');
    if(!feature)return;
    if((day!==current || feature!==renderedFeature || !feature.querySelector('.wf-journal-lead .wf-journal-eyebrow')?.textContent.startsWith('Today')) && !feature.closest('x-dc') && !feature.contains(doc.activeElement)){
      if(applyDaily(doc,day)){current=day;renderedFeature=feature;}
    }
    if(timer!==null)win.clearTimeout(timer);
    const next=(day+1)*86400000-5*3600000;
    timer=win.setTimeout(refresh,Math.max(1000,next-now+100));
  }
  const observer=new MutationObserver(()=>{
    if(queued)return;
    queued=true;
    win.setTimeout(()=>{queued=false;refresh();},0);
  });
  observer.observe(doc.body,{childList:true,subtree:true});
  doc.addEventListener('visibilitychange',()=>{if(!doc.hidden)refresh();});
  doc.addEventListener('focusout',()=>{if(current!==dayNumber())win.setTimeout(refresh,0);});
  win.addEventListener('pageshow',refresh);
  refresh();
}
if(typeof module==='object' && module.exports)module.exports={dayNumber,chooseDaily};
if(typeof document!=='undefined' && typeof window!=='undefined'){
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>startDaily(document,window),{once:true});else startDaily(document,window);
}
})();
