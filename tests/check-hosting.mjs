// Node 20+. Run after deployment: node tests/check-hosting.mjs
import assert from 'node:assert/strict';
const base='https://www.wallnfloor.com';
const request=(path,options={})=>fetch(base+path,{signal:AbortSignal.timeout(15000),...options});
const get=async(path,accept)=>{
  const response=await request(path,{headers:{Accept:accept}});
  assert.equal(response.status,200,path);
  assert(response.headers.get('content-type')?.includes(accept),path+' content type');
  return response;
};
for(const path of ['/','/roman.html','/flooring-calculator.html']){
  const page=await get(path,'text/html');
  assert.equal(((await page.text()).match(/<h1\b/gi)||[]).length,1);
  if(path==='/')assert(page.headers.get('link')?.includes('llms.txt'));
  const guide=await get(path,'text/markdown');
  assert.match(guide.headers.get('vary')||'',/accept/i);
  assert.match(await guide.text(),/^# /);
  const again=await request(path,{headers:{Accept:'text/html, */*'}});
  assert.match(again.headers.get('content-type')||'',/text\/html/);
}
assert.match(await (await get('/robots.txt','text/plain')).text(),/Content-Signal:/i);
assert.match(await (await get('/llms.txt','text/plain')).text(),/roman.markdown/);
const card=await (await get('/.well-known/mcp/server-card.json','application/json')).json();
assert.equal(card.transport.url,base+'/mcp.php');
let id=0;
async function rpc(method,params,notification=false){
  const response=await request('/mcp.php',{method:'POST',
    headers:{'content-type':'application/json','Accept':'application/json, text/event-stream','MCP-Protocol-Version':'2025-11-25'},
    body:JSON.stringify({jsonrpc:'2.0',id:notification?undefined:++id,method,params})});
  if(notification){assert.equal(response.status,202);return;}
  assert.equal(response.status,200);
  const data=await response.json();
  assert.equal(data.id,id);
  assert(!data.error && !data.result.isError);
  return data.result;
}
const init=await rpc('initialize',{protocolVersion:card.protocolVersion,capabilities:{},clientInfo:{name:'wf-check',version:'1.0'}});
assert.deepEqual(init.serverInfo,card.serverInfo);
await rpc('notifications/initialized',{},true);
assert.equal((await rpc('tools/list',{})).tools.length,2);
const result=await rpc('tools/call',{name:'search_wallnfloor',arguments:{query:'roman blinds'}});
assert(JSON.parse(result.content[0].text).some(row=>row.slug==='roman'));
const guide=await rpc('tools/call',{name:'read_wallnfloor',arguments:{slug:'roman'}});
assert.match(guide.content[0].text,/^# Roman Blinds/);
console.log('Hosting, Markdown and MCP checks passed.');
