'use strict';
const {app,BrowserWindow,dialog}=require('electron');
const {spawn}=require('node:child_process');
const path=require('node:path');
const fs=require('node:fs');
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
 win=comTopoDesktop({width:1280,height:850,minWidth:620,minHeight:450,icon:path.join(root,'assets','icon.png'),title:'Cria Chat Studio',backgroundColor:'#102219',webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});
 win.setMenuBarVisibility(false);
 let ready=false;
 const loading='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Cria Chat Studio</title><body style="background:#102219;color:#e3fae9;font:20px Segoe UI;padding:45px"><h1>Cria Chat Studio</h1><p>Iniciando o motor local...</p></body></html>';
 win.loadURL('data:text/html;charset=utf-8,'+encodeURIComponent(loading)).catch(e=>log(e.message));
 win.webContents.setWindowOpenHandler(()=>({action:'deny'}));
 const python=path.join(runtime,'python','python.exe');
 child=spawn(python,['-u',path.join(root,'desktop','source_backend.py')],{cwd:root,windowsHide:true,env:{...process.env,CRIA_CHAT_DATA:data,CRIA_CHAT_NODE:path.join(runtime,'node.exe')},stdio:['ignore','pipe','pipe']});
 timeout=setTimeout(()=>fail('O motor local não respondeu no prazo.'),60000);
 child.on('error',e=>fail(e.message));child.on('exit',code=>{if(!closing)fail('O motor local encerrou: '+code)});child.stderr.on('data',d=>log(d));
 let buffer='';child.stdout.on('data',d=>{if(ready)return;buffer+=String(d);if(buffer.length>4096)return fail('Resposta inicial inválida.');const m=buffer.match(/^READY (\d+)\r?\n/m);if(!m)return;const port=Number(m[1]);if(port<1||port>65535)return fail('Porta local inválida.');ready=true;clearTimeout(timeout);const url='http://127.0.0.1:'+port;win.webContents.on('will-navigate',(e,u)=>{try{if(new URL(u).origin!==url)e.preventDefault()}catch{e.preventDefault()}});win.loadURL(url).catch(e=>fail(e.message));});
}).catch(e=>fail(e.message));
}}

// Controles nativos do Electron no Windows. O restante do cliente é do projeto.
function comTopoDesktop(options) {
  if (process.platform !== 'win32') return new BrowserWindow(options);
  const w = new BrowserWindow({...options,titleBarStyle:'hidden',
    titleBarOverlay:{color:'#00000000',symbolColor:'#f1f5fb',height:32}});
  const shape = () => {
    if (w.isDestroyed() || typeof w.setShape !== 'function' || w.isMinimized()) return;
    if (w.isMaximized() || w.isFullScreen()) { w.setShape([]); return; }
    const [width,height] = w.getSize();
    const radius = Math.min(14,Math.floor(width/2),Math.floor(height/2));
    const rows = [];
    for (let y=0; y<radius; ++y) {
      const x = Math.round(radius-Math.sqrt(radius*radius-(radius-y-.5)**2));
      rows.push({x,y,width:width-2*x,height:1});
    }
    rows.push({x:0,y:radius,width,height:height-radius});
    w.setShape(rows);
  };
  for (const event of ['resize','maximize','unmaximize','restore','enter-full-screen','leave-full-screen','ready-to-show']) w.on(event,shape);
  shape();
  w.webContents.on('dom-ready', () => {
    if (w.isDestroyed()) return;
    w.webContents.insertCSS(`
      @media screen {
        header {box-sizing:border-box!important;padding-right:max(148px,calc(100vw - env(titlebar-area-width, 100vw) - env(titlebar-area-x, 0px)))!important;
          -webkit-app-region:drag;app-region:drag;flex-wrap:wrap}
        header :is(button,a,input,select,textarea,label,nav,[onclick],[role=button],[tabindex],[contenteditable],canvas) {
          -webkit-app-region:no-drag;app-region:no-drag}
        html:fullscreen header {padding-right:initial!important}
      }`).catch(e=>console.warn('Topo da janela',e.message));
  });
  return w;
}
