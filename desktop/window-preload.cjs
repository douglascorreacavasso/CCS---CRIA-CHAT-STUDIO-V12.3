'use strict';
const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('ccsWindowShell',Object.freeze({
 minimize:()=>ipcRenderer.invoke('ccs-shell:window-action','minimize'),
 toggleMaximize:()=>ipcRenderer.invoke('ccs-shell:window-action','maximize'),
 close:()=>ipcRenderer.invoke('ccs-shell:window-action','close'),
 resizeBy:(dx,dy)=>ipcRenderer.invoke('ccs-shell:window-action','resize',dx,dy)
}));
