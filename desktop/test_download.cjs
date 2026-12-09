const assert=require('node:assert/strict');const fs=require('node:fs');const vm=require('node:vm');const path=require('node:path');const {detectPlatform,chooseDownload,repoFor}=require('../assets/download.js');
assert.equal(detectPlatform({platform:'Win32',ua:'Windows NT 10.0; Win64; x64'}).key,'win-x64.exe');
assert.equal(detectPlatform({platform:'Windows',architecture:'arm',bitness:'64'}).key,'win-arm64.exe');
assert.equal(detectPlatform({platform:'MacIntel',ua:'Macintosh; Intel Mac OS X'}).key,null);
assert.equal(detectPlatform({platform:'Linux x86_64',ua:'Android',mobile:true}).key,null);
assert.equal(chooseDownload('win-x64.exe',[]).href,'INICIAR.exe');
assert.equal(chooseDownload('win-arm64.exe',[]).href,'INICIAR-ARM64.exe');
assert.equal(chooseDownload('mac-x64.dmg',[]),null);
assert.equal(chooseDownload('win-x64.exe',[{name:'CriaChat-win-x64.exe',browser_download_url:'https://example.invalid/native.exe'}]).href,'https://example.invalid/native.exe');
assert.equal(repoFor({hostname:'user.github.io',pathname:'/repo/index.html'}),'user/repo');
assert.equal(repoFor({hostname:'user.github.io',pathname:'/index.html'}),'user/user.github.io');
const js=fs.readFileSync(path.join(__dirname,'../assets/download.js'),'utf8');
async function simulate(location,fetchImpl,arch='x86'){
 let cb; const items={};function elem(id){return items[id]||=( {attrs:{},textContent:'',value:'',hidden:true,setAttribute(k,v){this.attrs[k]=v},removeAttribute(k){delete this.attrs[k];if(k==='href')delete this.href},getAttribute(k){return k==='href'?this.href:this.attrs[k]}} );}
 const ctx={document:{addEventListener(n,f){cb=f},getElementById:elem},window:{},navigator:{platform:'Win32',userAgent:'Windows NT 10.0; Win64; x64',userAgentData:{platform:'Windows',mobile:false,getHighEntropyValues:async()=>({architecture:arch,bitness:'64'})}},location,fetch:fetchImpl,setTimeout,clearTimeout,AbortController};vm.runInNewContext(js,ctx);await cb();return items;
}
(async()=>{let x=await simulate({protocol:'file:',hostname:'',pathname:'/C:/CriaChat/index.html'},()=>{throw Error('file must not fetch')});assert.equal(x.download.href,'INICIAR.exe');assert.equal(x['local-note'].hidden,false);x=await simulate({protocol:'https:',hostname:'user.github.io',pathname:'/repo/'},async()=>{throw Error('network')},'arm');assert.equal(x.download.href,'INICIAR-ARM64.exe');x=await simulate({protocol:'https:',hostname:'user.github.io',pathname:'/repo/'},async()=>({ok:false,status:404}));assert.equal(x.download.href,'INICIAR.exe');x=await simulate({protocol:'https:',hostname:'user.github.io',pathname:'/repo/'},async()=>({ok:true,json:async()=>({assets:[{name:'CriaChat-win-x64.exe',browser_download_url:'https://github.com/user/repo/releases/download/v0.12.1/CriaChat-win-x64.exe'}]})}));assert.match(x.download.href,/github.com\/user\/repo\/releases/);console.log('14 verificações: seleção, fallback sem release, arquivo local, falha de API e prioridade da release — OK');})().catch(e=>{console.error(e);process.exitCode=1});
