// CI-only validation: actual NSIS installer, isolated installation and data directory.
const { _electron: electron }=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process');
(async()=>{
 if(process.platform!=='win32'||process.arch!=='x64')throw Error('Windows x64 required');
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'CCS-native-'));
 const target=path.join(dir,'Installed'),data=path.join(dir,'UserData');
 let app;
 try{
  const installer=path.resolve('dist/CriaChat-win-x64.exe');
  assert(fs.existsSync(installer));
  const r=spawnSync(installer,['/S','/D='+target],{stdio:'inherit',timeout:180000});
  assert.equal(r.error,undefined);assert.equal(r.status,0);
  const executablePath=path.join(target,'Cria Chat Studio.exe');
  assert(fs.existsSync(executablePath),'Installed executable missing');
  assert(fs.existsSync(path.join(target,'resources','backend','backend.exe')));
  app=await electron.launch({executablePath,args:['--user-data-dir='+data],timeout:60000});
  const page=await app.firstWindow({timeout:60000});
  await page.getByRole('button',{name:'Configurações',exact:true}).click({timeout:30000});
  await page.getByLabel('Idioma da interface').selectOption('en');
  await page.getByRole('button',{name:'Salvar idioma',exact:true}).click();
  await page.getByRole('heading',{name:'Settings',exact:true}).waitFor();
  assert.equal(await page.locator('html').getAttribute('lang'),'en');
  await app.close();app=null;
  app=await electron.launch({executablePath,args:['--user-data-dir='+data],timeout:60000});
  const second=await app.firstWindow({timeout:60000});
  await second.getByRole('button',{name:'Settings',exact:true}).click({timeout:30000});
  assert.equal(await second.getByLabel('Interface language').inputValue(),'en');
  await app.close();app=null;
  console.log('APROVADO: instalação NSIS silenciosa, janela Electron do aplicativo instalado, inglês persistido após reinício.');
 }finally{if(app)await app.close().catch(()=>{});fs.rmSync(dir,{recursive:true,force:true,maxRetries:5,retryDelay:500})}
})().catch(e=>{console.error(e);process.exitCode=1});
