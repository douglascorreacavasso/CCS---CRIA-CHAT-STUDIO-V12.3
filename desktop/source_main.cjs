'use strict';
const {app,BrowserWindow,dialog}=require('electron');
const {spawn}=require('node:child_process');
const path=require('node:path');
const fs=require('node:fs');
const {shellOptions,decorateWindow}=require('./window-shell.cjs');
const root=path.resolve(__dirname,'..');
const data=process.env.CRIA_CHAT_DATA;
const runtime=process.env.CRIA_CHAT_RUNTIME;
const logs=process.env.CRIA_CHAT_LOGS;
if(!data||!runtime||!logs){dialog.showErrorBox('Cria Chat Studio','Abra o aplicativo pelo executável Cria Chat Studio.');app.exit(1);}
else {
app.setName('Cria Chat Studio');
const profile=path.join(path.dirname(data),'electron-profile');fs.mkdirSync(profile,{recursive:true});app.setPath('userData',profile);
app.setAppUserModelId('br.com.criachat.studio');
let child,win,closing=false,timeout;
const log=(s)=>{try{fs.appendFileSync(path.join(logs,'studio.log'),new Date().toISOString()+' '+String(s)+'\n')}catch{}};
const lock=app.requestSingleInstanceLock();
if(!lock){app.quit();}else{
app.on('second-instance',()=>{if(win){if(win.isMinimized())win.restore();win.show();win.focus()}});
function fail(message){if(closing)return;clearTimeout(timeout);log(message);dialog.showErrorBox('Cria Chat Studio',String(message)+'\nRegistro: '+path.join(logs,'studio.log'));app.exit(1);}
app.on('before-quit',()=>{closing=true;clearTimeout(timeout);if(child&&!child.killed)child.kill()});
app.on('window-all-closed',()=>app.quit());
app.whenReady().then(()=>{
 win=new BrowserWindow({width:1280,height:850,minWidth:620,minHeight:450,icon:path.join(root,'assets','icon.png'),title:'Cria Chat Studio',...(process.platform==='win32'?shellOptions():{}),backgroundColor:'#102219',webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true,...(process.platform==='win32'?{preload:path.join(__dirname,'window-preload.cjs')}:{})}});
 win.setMenuBarVisibility(false);
 let ready=false,allowedOrigin=null;
 const loading='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Cria Chat Studio</title><body style="background:#102219;color:#e3fae9;font:20px Segoe UI;padding:45px"><h1>Cria Chat Studio</h1><p>Iniciando o motor local...</p></body></html>';
 const loadingUrl='data:text/html;charset=utf-8,'+encodeURIComponent(loading);
 if(process.platform==='win32')decorateWindow(win,u=>{try{return u===loadingUrl||(allowedOrigin!==null&&new URL(u).origin===allowedOrigin)}catch{return false}});
 win.loadURL(loadingUrl).catch(e=>log(e.message));
 win.webContents.setWindowOpenHandler(()=>({action:'deny'}));
 const python=path.join(runtime,'python','python.exe');
 child=spawn(python,['-u',path.join(root,'desktop','source_backend.py')],{cwd:root,windowsHide:true,env:{...process.env,CRIA_CHAT_DATA:data,CRIA_CHAT_NODE:path.join(runtime,'node.exe')},stdio:['ignore','pipe','pipe']});
 timeout=setTimeout(()=>fail('O motor local não respondeu no prazo.'),60000);
 child.on('error',e=>fail(e.message));child.on('exit',code=>{if(!closing)fail('O motor local encerrou: '+code)});child.stderr.on('data',d=>log(d));
 let buffer='';child.stdout.on('data',d=>{if(ready)return;buffer+=String(d);if(buffer.length>4096)return fail('Resposta inicial inválida.');const m=buffer.match(/^READY (\d+)\r?\n/m);if(!m)return;const port=Number(m[1]);if(port<1||port>65535)return fail('Porta local inválida.');ready=true;clearTimeout(timeout);const url='http://127.0.0.1:'+port;allowedOrigin=url;win.webContents.on('will-navigate',(e,u)=>{try{if(new URL(u).origin!==url)e.preventDefault()}catch{e.preventDefault()}});win.loadURL(url).catch(e=>fail(e.message));});
}).catch(e=>fail(e.message));
}}
