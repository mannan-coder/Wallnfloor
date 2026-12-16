function upgrade(c,path){
 const old=c, start=c.indexOf("</header>"), end=c.indexOf("<footer",start);
 if(start<0||end<0)throw Error(path+" missing shell");
 const before=c.slice(0,start),part=c.slice(start,end),after=c.slice(end);
 let s=part.replace(/<section\b([^>]*?)class="([^"]+)"([^>]*?)>/,(_,a,b,d)=>'<section'+a+'class="'+b+' wf-blog-premium"'+d+'>');
 if(!s.includes("wf-blog-premium")||!s.includes("<h1"))throw Error(path+" root");
 if(path==="blog.html"){
 s=s.replace('<!-- journal-feature-start -->','<span class="wf-blog-feature-label">FEATURED STORIES</span><!-- journal-feature-start -->');
 }
 c=before+s+after;
 c=c.replace(/styles-batch04-85b249dabe27\.css\?v=unified-2/g,"styles-batch04-85b249dabe27.css?v=unified-3");
 c=c.replace("</head>",'<link rel="stylesheet" href="assets/css/blog-premium.css?v=1">\n</head>');
 if(!c.includes("blog-premium.css?v=1"))throw Error(path+" style");
 const tag=(x,n)=>x.match(new RegExp("<"+n+"\\b[^>]*>[\\s\\S]*?<\\/"+n+">"))?.[0];
 for(const n of ["header","footer","title"])if(tag(c,n)!==tag(old,n))throw Error(path+" changed "+n);
 const grab=(x,re)=>JSON.stringify([...x.matchAll(re)].map(m=>m[0]));
 for(const re of [/<h[1-6]\b[^>]*>[\s\S]*?<\/h[1-6]>/g,/<img\b[^>]*>/g,/<script\b[^>]*>[\s\S]*?<\/script>/g,/<meta\b[^>]*>/g,/<details\b[^>]*>[\s\S]*?<\/details>/g])if(grab(c,re)!==grab(old,re))throw Error(path+" content changed "+re);
 const hrefs=x=>[...x.matchAll(/href="([^"]+)"/g)].map(m=>m[1]).filter(x=>!x.includes("styles-batch04-85b249dabe27.css")&&!x.includes("blog-premium.css"));
 if(JSON.stringify(hrefs(c))!==JSON.stringify(hrefs(old)))throw Error(path+" links changed");
 return c;
}