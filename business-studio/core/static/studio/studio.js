/* Native details navigation; desktop open, mobile collapsed. */
(function(){
 "use strict";
 const nav=document.getElementById("wf-nav-details");
 if(!nav)return;
 const mq=window.matchMedia("(max-width: 900px)");
 function sync(){nav.open=!mq.matches;}
 sync();
 if(mq.addEventListener)mq.addEventListener("change",sync);
 else if(mq.addListener)mq.addListener(sync);
})();
