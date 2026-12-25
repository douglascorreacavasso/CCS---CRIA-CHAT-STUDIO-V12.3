'use strict';
const {app,BrowserWindow,dialog}=require('electron');
const {spawn}=require('node:child_process');
const path=require('node:path');
const fs=require('node:fs');
const root=path.resolve(__dirname,'..');
const data=process.env.CRIA_CHAT_DATA;
const runtime=process.env.CRIA_CHAT_RUNTIME;
const logs=process.env.CRIA_CHAT_LOGS;
const smoke=process.env.CCS_R37_SMOKE==='1';
if(smoke)app.disableHardwareAcceleration();
if(!data||!runtime||!logs){dialog.showErrorBox('Cria Chat Studio','Abra o aplicativo pelo executável Cria Chat Studio.');app.exit(1);}
else {
app.setName('Cria Chat Studio');
const profile=path.join(path.dirname(data),'electron-profile');fs.mkdirSync(profile,{recursive:true});app.setPath('userData',profile);
app.setAppUserModelId('br.com.criachat.studio');
let child,win,closing=false,timeout;
const log=(s)=>{try{fs.appendFileSync(path.join(logs,'studio.log'),new Date().toISOString()+' '+String(s)+'\n')}catch{}};
const lock=app.requestSingleInstanceLock();
if(!lock){if(smoke)app.exit(2);else app.quit();}else{
app.on('second-instance',()=>{if(win&&!smoke){if(win.isMinimized())win.restore();win.show();win.focus()}});
function fail(message){if(closing)return;clearTimeout(timeout);closing=true;if(child&&!child.killed)child.kill();log(message);if(!smoke)dialog.showErrorBox('Cria Chat Studio',String(message)+'\nRegistro: '+path.join(logs,'studio.log'));app.exit(1);}
app.on('before-quit',()=>{closing=true;clearTimeout(timeout);if(child&&!child.killed)child.kill()});
app.on('window-all-closed',()=>app.quit());
app.whenReady().then(()=>{
 win=new BrowserWindow({width:1280,height:850,show:!smoke,minWidth:620,minHeight:450,icon:path.join(root,'assets','icon.png'),title:'Cria Chat Studio',frame:false,titleBarStyle:'hidden',titleBarOverlay:{color:'#163b2c',symbolColor:'#e1f8ea',height:48},backgroundColor:'#102219',webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});
 win.setMenuBarVisibility(false);
 // Windows 10: explicitly shape the native window. Maximize restores a rectangle.
 let shape42={mode:'unsupported',radius:0,rectangles:0};
 function round42(){
  if(process.platform!=='win32'||typeof win.setShape!=='function')return;
  const [w,h]=win.getSize(); const r=18;
  if(win.isMaximized()||win.isFullScreen()||w<2*r||h<2*r){win.setShape([]);shape42={mode:'rectangular-maximized',radius:0,rectangles:0};return;}
  const rects=[];for(let y=0;y<r;y++){const inset=Math.ceil(r-Math.sqrt(r*r-(r-y-.5)**2));rects.push({x:inset,y,width:w-2*inset,height:1});}rects.push({x:0,y:r,width:w,height:h-r});win.setShape(rects);shape42={mode:'native-window-shape',radius:r,bottom:'straight',frame:false,rectangles:rects.length,width:w,height:h};
 }
 for(const event of ['resize','maximize','unmaximize','enter-full-screen','leave-full-screen','show'])win.on(event,round42);
 round42();
 let ready=false;
 const loading='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Cria Chat Studio</title><body style="background:#102219;color:#e3fae9;font:20px Segoe UI;padding:45px"><h1>Cria Chat Studio</h1><p>Iniciando o motor local...</p></body></html>';
 win.loadURL('data:text/html;charset=utf-8,'+encodeURIComponent(loading)).catch(e=>log(e.message));
 win.webContents.setWindowOpenHandler(()=>({action:'deny'}));
 const python=path.join(runtime,'python','python.exe');
 child=spawn(python,['-u',path.join(root,'desktop','source_backend.py')],{cwd:root,windowsHide:true,env:{...process.env,CRIA_CHAT_DATA:data,CRIA_CHAT_NODE:path.join(runtime,'node.exe'),PYTHONUTF8:'1'},stdio:['ignore','pipe','pipe']});
 timeout=setTimeout(()=>fail('O motor local não respondeu no prazo.'),60000);
 child.on('error',e=>fail(e.message));child.on('exit',code=>{if(!closing)fail('O motor local encerrou: '+code)});child.stderr.on('data',d=>log(d));
 let buffer='';child.stdout.on('data',d=>{if(ready)return;buffer+=String(d);if(buffer.length>4096)return fail('Resposta inicial inválida.');const m=buffer.match(/^READY (\d+)\r?\n/m);if(!m)return;const port=Number(m[1]);if(port<1||port>65535)return fail('Porta local inválida.');ready=true;clearTimeout(timeout);const url='http://127.0.0.1:'+port;win.webContents.on('will-navigate',(e,u)=>{try{if(new URL(u).origin!==url)e.preventDefault()}catch{e.preventDefault()}});win.loadURL(url).then(async()=>{if(!smoke){if(process.env.CCS_R41_OPEN_PROJECT==='clima-br-telegram'){try{await win.webContents.executeJavaScript(`(async()=>{for(let i=0;i<100&&(!window.document.querySelector('#desknav33')||busy);i++)await new Promise(r=>setTimeout(r,80));p=await api('abrir',{id:'clima-br-telegram'});await deskOpen(3)})()`)}catch(err){log('R41 open project: '+err.message)}}return;}try{
 const result=await win.webContents.executeJavaScript(`new Promise((resolve,reject)=>{let n=0;const t=setInterval(()=>{const desks=document.querySelectorAll('#desknav33 [data-desk]').length;const menu=document.querySelectorAll('#nav button').length;const logo=document.querySelector('header img');const css=getComputedStyle(document.querySelector('#panel'));if(desks===6&&menu>=22&&logo?.naturalWidth){clearInterval(t);resolve({desks,menu,logo:logo.naturalWidth,glass:css.backgroundImage.includes('gradient'),shadow:css.boxShadow!=='none',scrollbar:getComputedStyle(document.querySelector('#desknav33')).scrollbarColor,scrollbarWidth:getComputedStyle(document.querySelector('#desknav33')).scrollbarWidth,rootScrollbar:getComputedStyle(document.documentElement).scrollbarColor,icons:document.querySelectorAll('.deskicon38[aria-hidden=true]').length,loopback:location.hostname==='127.0.0.1'})}else if(++n>160){clearInterval(t);reject(new Error('UI not ready'))}},100)})`);
 if(!result.glass||!result.shadow||!result.loopback||!result.scrollbar.includes('rgb(99, 157, 122)')||result.scrollbarWidth==='none'||result.rootScrollbar!==result.scrollbar||result.icons!==6)throw Error('R37 glass/loopback not verified');
 fs.writeFileSync(path.join(logs,'r37-smoke.json'),JSON.stringify(result,null,2));
 // R41 records screenshots after the interactive workbench test.
 if(process.env.CCS_R37_SMOKE_PROJECT==='clima-br-telegram'){
 const split=await win.webContents.executeJavaScript(`(async()=>{p=await api('abrir',{id:'clima-br-telegram'});await deskOpen(3);await new Promise(r=>setTimeout(r,350));const shell=document.querySelector('.workspaceShell18.split33');const sim=document.querySelector('.sim20');return {workspace:!!shell,simulator:!!sim,grid:shell?getComputedStyle(shell).gridTemplateColumns:null,graph:!!document.querySelector('svg'),preview:!!document.querySelector('.phone20')}})()`);
 if(!split.workspace||!split.simulator||!split.graph||!split.preview||!split.grid?.includes(' '))throw Error('split workspace not verified: '+JSON.stringify(split));
 fs.writeFileSync(path.join(logs,'r37-split.json'),JSON.stringify(split,null,2));
 // R41 captures the tested split view below.
 await require('./r41_qa.cjs').validateR41(win,logs);
 if(shape42.mode!=='native-window-shape'||shape42.radius!==18||shape42.bottom!=='straight')throw Error('R42 native corners not applied');
 fs.writeFileSync(path.join(logs,'r42-native-shape.json'),JSON.stringify(shape42,null,2));
 const identity=await win.webContents.executeJavaScript(`({title:document.title,brand:document.querySelector("header strong").textContent,overlay:!!navigator.windowControlsOverlay?.visible,geometry:navigator.windowControlsOverlay?.getTitlebarAreaRect()?.toJSON()})`);if(identity.title!=='Cria Chat Studio'||identity.brand!=='CRIA CHAT STUDIO'||!identity.overlay)throw Error('Visible revision label persisted');fs.writeFileSync(path.join(logs,'r42-brand-proof.json'),JSON.stringify(identity,null,2));
 }
 app.quit();
 }catch(e){fail(e.message)}}).catch(e=>fail(e.message));});
}).catch(e=>fail(e.message));
}}
