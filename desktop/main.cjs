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
 child.stdout.on('data',d=>{buffer+=String(d);const m=buffer.match(/READY (\d+)/);if(!m||started)return;started=true;clearTimeout(timeout);const url='http://127.0.0.1:'+m[1];win=new BrowserWindow({width:1280,height:850,minWidth:620,minHeight:450,icon:path.join(root,'icon.png'),webPreferences:{contextIsolation:true,nodeIntegration:false,sandbox:true}});win.webContents.setWindowOpenHandler(()=>({action:'deny'}));win.webContents.on('will-navigate',(e,u)=>{if(new URL(u).origin!==url)e.preventDefault()});win.loadURL(url).catch(e=>fail(e.message));});
});
app.on('window-all-closed',()=>app.quit());app.on('before-quit',()=>{closing=true;if(child)child.kill()});
