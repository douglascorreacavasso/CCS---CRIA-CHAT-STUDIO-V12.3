'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),http=require('node:http'),cp=require('node:child_process');
const {convert,compiler}=require('./convert');
const root=path.resolve(process.argv[2]);
const chat={id:'runtime-lab-r1',nome:'Runtime sintético',flow_v10:{start:'m',nodes:[{id:'m',type:'menu',text:'Menu',options:[{label:'Olá',target:'h'},{label:'sair',target:'b'}]},{id:'h',type:'end',text:'Oi!',options:[]},{id:'b',type:'end',text:'Até logo!',options:[]}]}};
const config={version:1,channel:'webhook',fallback:'h',actions:{}},P=compiler(root);
const exported=convert(root,{chat,config,workflow:P.compile(chat,config).workflow}).flow;
async function main(){
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'ccs-nodered-r1-'));
 try{
 const enabled=process.argv[3]==='enabled';if(enabled)exported[0].disabled=false;
 fs.writeFileSync(path.join(temp,'flows.json'),JSON.stringify(exported));
 const RED=require('./runtime/node_modules/node-red');
 const server=http.createServer();
 RED.init(server,{userDir:temp,flowFile:'flows.json',httpAdminRoot:false,httpNodeRoot:'/',disableEditor:true,diagnostics:{enabled:false},logging:{console:{level:'info'}},functionExternalModules:false});
 // Node-RED HTTP nodes are mounted into our private listener only.
 server.on('request',RED.httpNode);
 process.env.CCS_NR_HEADER_NAME='X-Test';
 process.env.CCS_NR_HEADER_VALUE='local-fixture-only';
 await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve)});
 try{
  const ready=new Promise(resolve=>RED.events.once('flows:started',resolve)); await RED.start(); await ready;
  const url='http://127.0.0.1:'+server.address().port+'/ccs-project-runtime-lab-r1';
  async function post(message,value){
   const r=await fetch(url,{method:'POST',headers:{'content-type':'application/json',...(value?{'x-test':value}:{})},body:JSON.stringify({message})});return {status:r.status,text:await r.text()};
  }
  let checks=0;
  if(!enabled){const r=await post('Olá','local-fixture-only');assert.equal(r.status,404);checks++;}
  else{
    for(const m of ['Olá','OLA','sair','unknown','']){const r=await post(m,'local-fixture-only');assert.equal(r.status,200);assert.deepEqual(JSON.parse(r.text),{message:P.simulate(chat,config,m).message,ok:true});checks++;}
    for(const v of [undefined,'incorrect','local-fixture-onlX']){assert.equal((await post('Olá',v)).status,401);checks++;}
  }
  console.log(JSON.stringify({runtime:require('./runtime/node_modules/node-red/package.json').version,enabled,checks,result:'PASS'}));
 }finally{await RED.stop();await new Promise(resolve=>server.close(resolve));}
 }finally{fs.rmSync(temp,{recursive:true,force:true});}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
