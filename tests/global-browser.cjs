// Run offline with Playwright and Chromium. Stub Google so tests never send traffic.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const site=path.resolve(__dirname,'..');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 try{
 for(const width of [360,390,1366]){
  const page=await browser.newPage({viewport:{width,height:800}});
  let loads=0;
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/*',r=>{
   const u=new URL(r.request().url());
   if(u.hostname==='pagead2.googlesyndication.com')return r.fulfill({contentType:'application/javascript',body:`const fc=window.googlefc;fc.ConsentModePurposeStatusEnum={NOT_APPLICABLE:3};fc.getGoogleConsentModeValues=()=>({analyticsStoragePurposeConsentStatus:3});fc.callbackQueue[0].CONSENT_MODE_DATA_READY();`})
   if(u.hostname==='www.googletagmanager.com'){loads++;return r.fulfill({contentType:'application/javascript',body:'/* stub */'})}
   const file=path.join(site,u.pathname==='/'?'index.html':u.pathname);
   if(u.hostname==='www.wallnfloor.com'&&/\.(css|html)$|gtm-config\.js$/.test(file)&&fs.existsSync(file))return r.fulfill({path:file});
   return r.abort();
  });
  await page.goto('https://www.wallnfloor.com/?text=secret');
  const banner=page.locator('#wf-cookie-banner');
  assert.equal(await banner.count(),0);
  const settings=page.locator('button.wf-consent-footer-link').first();
  await settings.click({timeout:3000});
  await banner.waitFor({timeout:3000});
  assert.equal(loads,1);
  assert.ok(await banner.evaluate(b=>b.scrollWidth<=b.clientWidth+1));
  assert.ok(await page.evaluate(()=>!JSON.stringify(window.dataLayer).includes('secret')&&!window.WFTrack('get_quote_click')));
  await banner.locator('.wf-dismiss').click();
  await settings.click({timeout:3000});
  await banner.getByText('Allow analytics',{exact:true}).click();
  assert.equal(loads,1);
  assert.ok(await page.evaluate(()=>window.WFTrack('get_quote_click')));
  await settings.click();
  await Promise.all([page.waitForNavigation(),banner.getByText('Essential only',{exact:true}).click()]);
  assert.equal(loads,1);
  assert.ok(await page.evaluate(()=>!window.WFTrack('get_quote_click')));
  assert.deepEqual(errors,[]);
  await page.close();
  console.log(width,'passed');
 }
 }finally{await browser.close()}
})()
