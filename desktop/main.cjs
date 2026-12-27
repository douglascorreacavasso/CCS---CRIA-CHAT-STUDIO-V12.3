const {app,BrowserWindow,dialog}=require('electron');
const {spawn}=require('node:child_process');const path=require('node:path');
let child,win,closing=false;
if(!app.requestSingleInstanceLock())app.quit();
app.on('second-instance',()=>{if(win){if(win.isMinimized())win.restore();win.focus()}});
app.whenReady().then(()=>{
 const root=process.resourcesPath, backend=path.join(root,'backend',process.platform==='win32'?'backend.exe':'backend');
 const node=path.join(root,'runtime',process.platform==='win32'?'node.exe':'node');
 child=spawn(backend,['--port','0'],{windowsHide:true,env:{...process.env,CRIA_CHAT_DATA:path.join(app.getPath('userData'),'dados_studio'),CRIA_CHAT_NODE:node},stdio:['ignore','pipe','pipe']});
 let buffer='',started=false; const timeout=setTimeout(()=>fail('Tempo de inicialização excedido.'),30000);
 function fail(message){if(closing)return;clearTimeout(timeout);dialog.showErrorBox('Cria Chat Studio',message);app.quit()}
 child.on('error',e=>fail(e.message));child.on('exit',code=>{if(!closing)fail('Motor local encerrou: '+code)});child.stderr.on('data',d=>console.error(String(d)));
 child.stdout.on('data',d=>{buffer+=String(d);const m=buffer.match(/READY (\d+)/);if(!m||started)return;started=true;clearTimeout(timeout);const url='http://127.0.0.1:'+m[1];win=comTopoDesktop({width:1280,height:850,minWidth:620,minHeight:450,icon:path.join(root,'icon.png'),webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});win.webContents.setWindowOpenHandler(()=>({action:'deny'}));win.webContents.on('will-navigate',(e,u)=>{if(new URL(u).origin!==url)e.preventDefault()});win.loadURL(url).catch(e=>fail(e.message));});
});
app.on('window-all-closed',()=>app.quit());app.on('before-quit',()=>{closing=true;if(child)child.kill()});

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
