/* Wallnfloor detail upgrade v1. Pure source transform; original content stays in static HTML. */
function upgrade(c, path, parentPage, parentName) {
 const fail=msg=>{throw Error(path+": "+msg)};
 const escape=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
 const clean=s=>s.replace(/\sstyle="[^"]*"/g,"");
 const start=c.indexOf("<!-- SEO CONTENT SECTION -->"),gallery=c.indexOf("<!-- IMAGE GALLERY -->",start),footer=c.indexOf("<!-- FOOTER -->",gallery);
 if(start<0||gallery<start||footer<gallery)fail("template markers missing");
 const head=c.slice(0,start),body=c.slice(start,gallery),tail=c.slice(gallery,footer);
 const hero=/<section class="wf-reveal"[^>]*>[\s\S]*?<h1\b[\s\S]*?<\/section>\s*$/;
 const heroMatch=head.match(hero);if(!heroMatch)fail("hero not found");
 const h=heroMatch[0], title=h.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/)?.[1],desc=h.match(/<p\b[^>]*>([\s\S]*?)<\/p>/)?.[1],img=h.match(/<img\b[^>]*>/)?.[0];
 if(!title||!desc||!img)fail("hero parts missing");
 const quote=[...tail.matchAll(/<a\b[^>]*href="(https:\/\/wa\.me\/[^"]+)"[^>]*>[\s\S]*?<\/a>/g)].at(-1);if(!quote)fail("quote missing");
 const heroHTML='<section class="wf-collection-hero wf-detail-hero" aria-labelledby="wf-detail-title">'+clean(img).replace(/<img\b/,'<img class="wf-collection-hero-image"')+'<div class="wf-collection-hero-inner"><nav class="wf-collection-breadcrumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="'+parentPage+'">'+escape(parentName)+'</a></nav><span class="wf-collection-kicker">'+escape(parentName)+' / Islamabad &amp; Rawalpindi</span><h1 id="wf-detail-title">'+clean(title)+'</h1><p>'+desc+'</p><div class="wf-detail-hero-actions"><a href="#wf-detail-overview" class="wf-collection-hero-cta">Explore product details <span aria-hidden="true">&#8595;</span></a><a class="wf-detail-outline" href="'+quote[1]+'" target="_blank" rel="noopener noreferrer">Get a quote</a></div></div></section>';
 const matches=[...body.matchAll(/<h([23])\b[^>]*>([\s\S]*?)<\/h\1>/g)];
 if(matches.length<7||matches[0][1]!=="2")fail("unexpected section headings");
 const blocks=[],ids=new Set(),nav=[];
 const definitions=[[/features|benefits/i,"benefits","Key features","Benefits"],[/technical|specifications/i,"specs","Material & specifications","Specifications"],[/ideal applications/i,"applications","Where it works","Applications"],[/installation process/i,"installation","Our process","Installation"],[/care.*maintenance/i,"care","Care guide","Care"],[/frequently asked/i,"faq","Questions & answers","FAQs"]];
 for(let i=0;i<matches.length;i++){
   const m=matches[i],heading=m[2],plain=heading.replace(/<[^>]*>/g,"");
   const def=i===0?[null,"overview","Product overview","Overview"]:definitions.find(x=>x[0].test(plain))||[null,"design","Design & selection","Design options"];
   let key=def[1];if(ids.has(key))key=key+"-"+i;ids.add(key);
   let content=body.slice(m.index+m[0].length,i+1<matches.length?matches[i+1].index:body.length);
   if(key==="benefits")content=content.replace(/<ul\b[^>]*>/,'<ul class="wf-detail-benefits">');
   if(key==="specs")content=content.replace(/<table\b[^>]*>/,'<table class="wf-detail-table">').replace(/<tr\b[^>]*>\s*<td\b([^>]*)>([\s\S]*?)<\/td>/g,(_,attrs,txt)=>'<tr><th scope="row"'+attrs+'>'+txt+'</th>');
   if(key==="installation")content=content.replace(/<ol\b[^>]*>/,'<ol class="wf-detail-steps">');
   if(key==="applications")content=content.replace(/<div\b[^>]*style="display:grid;[^"]*"[^>]*>/,'<div class="wf-detail-applications">');
   if(key==="care")content=content.replace(/<ul\b[^>]*>/,'<ul class="wf-detail-care">').replace(/<div\b[^>]*style="display:inline-flex;[^"]*"[^>]*>/,'<div class="wf-detail-price">');
   if(key==="faq")content=content.replace(/<span class="wf-faq-plus">\+<\/span>/g,'<span class="wf-faq-plus" aria-hidden="true"></span>');
   content=clean(content);
   const id="wf-detail-"+key;
   nav.push([id,def[3]]);
   blocks.push('<section class="wf-detail-section wf-detail-'+key+'" aria-labelledby="'+id+'"><div class="wf-info-heading"><span class="wf-collection-kicker">'+escape(def[2])+'</span><h2 id="'+id+'">'+heading+'</h2></div><div class="wf-detail-content">'+content+'</div></section>');
 }
 const galleryEnd=tail.indexOf("<!-- RELATED BLOG ARTICLES");if(galleryEnd<0)fail("related marker missing");
 const imageBlock=tail.slice(0,galleryEnd),imgs=[...imageBlock.matchAll(/<img\b[^>]*>/g)].map(m=>m[0]);
 if(!imgs.length)fail("missing gallery");
 const galleryHtml='<section class="wf-detail-section" aria-labelledby="wf-detail-gallery"><div class="wf-info-heading"><span class="wf-collection-kicker">Inspiration</span><h2 id="wf-detail-gallery">Design inspiration</h2><p>Explore finishes and interior ideas. Images are illustrative.</p></div><div class="wf-info-gallery">'+imgs.map(img=>'<figure>'+clean(img)+'<figcaption>'+(img.match(/alt="([^"]*)"/)?.[1]||"Design inspiration")+'</figcaption></figure>').join("")+'</div></section>';
 const ps=tail.indexOf("<!-- wf-seo-planning-start -->"),pe=tail.indexOf("<!-- wf-seo-planning-end -->");
 if(ps<0||pe<ps)fail("planning missing");
 const plan=tail.slice(ps,pe+"<!-- wf-seo-planning-end -->".length);
 const planLinks=[...plan.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)];
 const calc=planLinks.find(x=>/calculator\.html/.test(x[1])),guide=planLinks.find(x=>/^blog-/.test(x[1])),contact=planLinks.find(x=>x[1]==="contact-us.html");if(!calc||!guide||!contact)fail("planning links missing");
 const planTile=(x,label,action)=>'<a class="wf-plan-card" href="'+x[1]+'"><span class="wf-plan-label">'+label+'</span><h3>'+x[2]+'</h3><span class="wf-plan-action">'+action+' <span aria-hidden="true">&#8599;</span></span></a>';
 const planHtml='<section class="wf-seo-planning wf-collection-planning wf-detail-planning" id="wf-detail-planning" aria-labelledby="wf-detail-plan-title"><div class="wf-plan-intro"><span class="wf-collection-kicker">Project planning</span><h2 id="wf-detail-plan-title">Plan your selection</h2><p>Estimate your budget, explore the buying guide or discuss your requirements with our team.</p></div><div class="wf-plan-grid">'+planTile(calc,"ESTIMATE","Calculate estimate")+planTile(guide,"DESIGN GUIDE","Read the guide")+planTile(contact,"CONSULTATION","Contact our team")+'</div><a class="wf-detail-back" href="'+parentPage+'">Explore the wider '+escape(parentName)+' collection</a></section>';
 let after=tail.slice(pe+"<!-- wf-seo-planning-end -->".length);
 const lastCTA=after.lastIndexOf("<div style=\"text-align:center; padding:");if(lastCTA<0)fail("CTA boundary missing");
 let blogs=after.slice(0,lastCTA).trim(),ct=after.slice(lastCTA),ctTitle=ct.match(/<h3\b[^>]*>([\s\S]*?)<\/h3>/)?.[1],ctDesc=ct.match(/<p\b[^>]*>([\s\S]*?)<\/p>/)?.[1];
 if(!ctTitle||!ctDesc||!blogs.includes("subcat-blogs-grid"))fail("related/CTA template missing");
 blogs=blogs.replace(/<div class="subcat-blogs-header">[\s\S]*?<\/div>/,'<div class="wf-info-heading"><span class="wf-collection-kicker">The journal</span><h2 id="wf-detail-guides">Related design guides</h2><p>Explore practical material advice and inspiration.</p></div>');
 const cta='<section class="wf-info-cta" aria-labelledby="wf-detail-quote"><div><span class="wf-collection-kicker">Let us discuss your space</span><h2 id="wf-detail-quote">'+ctTitle+'</h2><p>'+ctDesc+'</p></div><div class="wf-info-cta-actions"><a href="'+quote[1]+'" target="_blank" rel="noopener noreferrer" class="wf-btn wf-btn--primary">Get a free quote</a><a href="'+parentPage+'" class="wf-info-secondary">Back to '+escape(parentName)+'</a></div></section>';
 const menu=[...nav.filter(x=>!x[0].includes("faq")),["wf-detail-gallery","Inspiration"],["wf-detail-planning","Planning"],...nav.filter(x=>x[0].includes("faq"))];
 const navHtml='<nav class="wf-collection-nav wf-detail-nav" aria-label="Product page sections"><div class="wf-collection-wrap">'+menu.map(x=>'<a href="#'+x[0]+'">'+x[1]+'</a>').join("")+'</div></nav>';
 const flow='<div class="wf-info-flow wf-detail-flow"><div class="wf-collection-wrap">'+blocks.filter(x=>!x.includes('wf-detail-section wf-detail-faq')).join("")+galleryHtml+planHtml+blocks.filter(x=>x.includes('wf-detail-section wf-detail-faq')).join("")+'<section class="wf-info-section wf-info-related" aria-labelledby="wf-detail-guides">'+blogs+'</section>'+cta+'</div></div>';
 let out=head.replace(hero,heroHTML)+navHtml+flow+"\n"+c.slice(footer);
 out=out.replace("</head>",'<link rel="stylesheet" href="assets/css/collection-editorial.css?v=5">\n<link rel="stylesheet" href="assets/css/product-detail.css?v=1">\n</head>').replace("</body>",'<script src="assets/js/collection-navigation.js?v=1" defer></script>\n</body>');
 const tag=(x,n)=>x.match(new RegExp("<"+n+"\\b[^>]*>[\\s\\S]*?<\\/"+n+">"))?.[0];
 if(tag(c,"header")!==tag(out,"header")||tag(c,"footer")!==tag(out,"footer"))fail("header/footer changed");
 for(const n of ["details","tr","li","img"]){let count=x=>(x.match(new RegExp("<"+n+"\\b","g"))||[]).length;if(count(c)!==count(out))fail(n+" count "+count(c)+" -> "+count(out));}
 for(const m of out.matchAll(/href="#(wf-detail-[^"]+)"/g)){if((out.match(new RegExp('id="'+m[1]+'"','g'))||[]).length!==1)fail("anchor "+m[1]);}
 return out;
}
