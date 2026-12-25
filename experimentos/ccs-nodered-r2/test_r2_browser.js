const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
(async()=>{
const url=process.argv[2],browser=await chromium.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
const ctx=await browser.newContext({viewport:{width:1440,height:1000},acceptDownloads:true});await ctx.route('**/*',r=>r.request().url().startsWith(url+'/')?r.continue():r.abort());
const page=await ctx.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
try{
await page.goto(url+'/');await page.getByRole('button',{name:'Abrir',exact:true}).first().click();
await page.getByRole('button',{name:'Mesas do projeto · Chat e integração n8n',exact:true}).click();
const box=page.locator('#nodeRedTargetR2'),dest=box.getByLabel('Destino offline',{exact:true}),review=box.getByRole('button',{name:'Validar subset Node-RED'}),confirm=box.getByRole('checkbox'),prepare=box.getByRole('button',{name:'Preparar pacote Node-RED desativado'}),download=box.getByRole('button',{name:'Baixar fluxo importável Node-RED'});
assert(await review.isDisabled());assert(await prepare.isDisabled());assert(await download.isDisabled());
await dest.selectOption('node-red');await review.click();await box.locator('pre').filter({hasText:'selection_digest'}).waitFor();assert(await prepare.isDisabled());
await confirm.check();assert(await prepare.isEnabled());await dest.selectOption('');assert(await prepare.isDisabled());
await dest.selectOption('node-red');await review.click();await box.locator('pre').filter({hasText:'selection_digest'}).waitFor();await confirm.check();await prepare.click();await box.locator('pre').filter({hasText:'Pacote local desativado'}).waitFor();assert(await download.isEnabled());
const event=page.waitForEvent('download');await download.click();const dl=await event;const bytes=fs.readFileSync(await dl.path());const f=JSON.parse(bytes);assert(f[0].disabled===true);assert.equal(f[0].type,'tab');fs.writeFileSync(process.argv[3],bytes);assert.equal(errors.length,0);assert.equal(await page.locator('#n8nTargetPickerR2').count(),1);await box.screenshot({path:process.argv[4]});console.log(JSON.stringify({browser:'chromium real',guards:8,download:true,native_n8n_preserved:true,page_errors:0,nodes:f.length}));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
