'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),http=require('node:http');
const {convert}=require('./convert'),R1=require('../ccs-nodered-r1/convert');
const root=path.resolve(process.argv[2]),P=R1.compiler(root),A=require(path.join(root,'PROGRAMA_V1/studio/automation_core.js'));
const chat={id:'get-r3',nome:'GET synthetic lab',flow_v10:{start:'menu',nodes:[{id:'menu',type:'menu',text:'Menu',options:[{label:'status',target:'api'},{label:'pedido hoje',target:'api'},{label:'ajuda',target:'help'}]},{id:'api',type:'end',text:'Resultado: {value}',options:[]},{id:'help',type:'end',text:'Digite status ou pedido hoje.',options:[]}]}};
const config={version:1,channel:'webhook',fallback:'help',actions:{api:{kind:'get_json',method:'GET',url:'https://example.com/api/status',param:'q',field:'item.status',error:'Sem disponibilidade.'}}};
const input={chat,config,workflow:P.compile(chat,config).workflow},r=convert(root,input);
let checks=0;
function check(fn){fn();checks++}
check(()=>assert.equal(r.flow[0].disabled,true));
check(()=>assert.equal(r.flow.filter(n=>n.type==='http request').length,1));
check(()=>assert.equal(r.flow.find(n=>n.type==='http request').method,'GET'));check(()=>assert.equal(r.flow.find(n=>n.type==='http request').senderr,true));
check(()=>assert.equal(r.flow.find(n=>n.type==='catch').scope[0],r.flow.find(n=>n.type==='http request').id));
check(()=>assert.deepEqual(convert(root,input),r));
for(const mutate of [
 x=>x.workflow.active=true,x=>x.workflow.nodes.push({type:'unknown'}),x=>x.workflow.nodes.find(n=>n.type==='n8n-nodes-base.httpRequest').parameters.method='POST',x=>x.workflow.nodes.find(n=>n.type==='n8n-nodes-base.httpRequest').parameters.url='https://another.example.com',x=>x.workflow.nodes[0].credentials={id:'x'},x=>x.config.channel='telegram',x=>x.config.actions.api.field='item.__proto__',x=>x.config.actions.api.url='http://127.0.0.1/test',x=>x.config.actions.api.param='token',x=>x.config.fallback='api'
])check(()=>{const x=structuredClone(input);mutate(x);assert.throws(()=>convert(root,x));});
check(()=>{const cfg={...config,actions:{}};assert.throws(()=>convert(root,{chat,config:cfg,workflow:P.compile(chat,cfg).workflow}));});
const runtime=process.env.CCS_NODE_RED_MODULE;
async function main(){
 const log=[];const oldLog=console.log;console.log=(...args)=>{log.push(args.join(' '));oldLog(...args)};const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ccs-nodered-r3-'));let mock,server,RED;
 try{
  let scenario={status:200,body:{item:{status:'ok'}}},seen=[];
  mock=http.createServer((req,res)=>{
   const u=new URL(req.url,'http://127.0.0.1');
   seen.push({path:u.pathname,query:u.searchParams.get('q'),method:req.method,headers:req.headers});
   if(u.pathname==='/redirect-target'){res.statusCode=200;res.end(JSON.stringify({item:{status:'should not happen'}}));return;}
   const send=()=>{res.statusCode=scenario.status;res.setHeader('content-type','application/json');if(scenario.redirect)res.setHeader('location','/redirect-target');res.end(scenario.raw??JSON.stringify(scenario.body));};
   if(scenario.delay)setTimeout(send,scenario.delay);else send();
  });
  await new Promise((resolve,reject)=>{mock.once('error',reject);mock.listen(0,'127.0.0.1',resolve)});
  process.env.CCS_NR_GET_BASE='http://127.0.0.1:'+mock.address().port;
  process.env.CCS_NR_GET_SOURCE=config.actions.api.url;
  process.env.CCS_NR_HEADER_NAME='x-test';process.env.CCS_NR_HEADER_VALUE='local-fixture-only';
  const flow=structuredClone(r.flow);flow[0].disabled=false;fs.writeFileSync(path.join(dir,'flows.json'),JSON.stringify(flow));
  RED=require(runtime);server=http.createServer();RED.init(server,{userDir:dir,flowFile:'flows.json',httpAdminRoot:false,httpNodeRoot:'/',disableEditor:true,diagnostics:{enabled:false},logging:{console:{level:'info'}},functionExternalModules:false,proxyOptions:{env:{no_proxy:'127.0.0.1'},excludeNpm:true}});
  server.on('request',RED.httpNode);await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve)});
  const ready=new Promise(resolve=>RED.events.once('flows:started',resolve));await RED.start();await ready;
  const url='http://127.0.0.1:'+server.address().port+'/ccs-project-get-r3';
  async function call(message,withKey=true){
   const resp=await fetch(url,{method:'POST',headers:{'content-type':'application/json','authorization':'fixture-auth-must-not-forward','cookie':'fixture-cookie=never',...(withKey?{'x-test':'local-fixture-only'}:{})},body:JSON.stringify({message,url:'https://unapproved.invalid',headers:{authorization:'no'}}),signal:AbortSignal.timeout(4000)});
   return {status:resp.status,body:await resp.json()};
  }
  let directed=0;
  for(const sc of [
   {status:200,body:{item:{status:'disponível'}}},{status:200,body:{item:{status:0}}},{status:200,body:{item:{status:false}}},
   {status:200,body:{item:{status:''}}},{status:200,body:{item:{status:'a'.repeat(501)}}},{status:200,body:{item:{status:{a:1}}}},
   {status:200,body:{item:{notStatus:1}}},{status:404,body:{item:{status:'should not'}}},{status:500,body:{item:{status:'should not'}}},
   {status:302,redirect:true,body:{item:{status:'should not'}}},{status:200,raw:'not-json'},{status:200,body:{item:{status:'slow'}},delay:1500}
  ]){
   scenario=sc;const before=seen.length,got=await call('  STATUS  '),fixture={statusCode:sc.delay?0:sc.status,body:sc.raw?undefined:sc.body};
   const reference=P.simulate(chat,config,'  STATUS  ',{http:fixture}),ok=A.lookupResult(fixture,config.actions.api.field).ok;
   assert.deepEqual(got,{status:200,body:{message:reference.message,ok}},JSON.stringify(sc));assert.equal(seen.length,before+1);directed++;
  }
  scenario={status:200,body:{item:{status:'segundo'}}};
  const before=seen.length,alias=await call('PEDIDO    HOJE');assert.deepEqual(alias,{status:200,body:{message:'Resultado: segundo',ok:true}});assert.equal(seen[before].query,'pedido hoje');directed++;
  for(const m of ['ajuda','https://evil.invalid','status?x=1','arbitrary free text']){let b=seen.length;assert.deepEqual(await call(m),{status:200,body:{message:P.simulate(chat,config,m).message,ok:true}});assert.equal(seen.length,b);directed++;}
  let b=seen.length;assert.equal((await call('status',false)).status,401);assert.equal(seen.length,b);directed++;
  process.env.CCS_NR_GET_SOURCE='https://other.example.com';assert.deepEqual(await call('status'),{status:200,body:{message:config.actions.api.error,ok:false}});assert.equal(seen.length,b);directed++;
  process.env.CCS_NR_GET_SOURCE=config.actions.api.url;process.env.CCS_NR_GET_BASE='https://example.com';assert.deepEqual(await call('status'),{status:200,body:{message:config.actions.api.error,ok:false}});assert.equal(seen.length,b);directed++;
  assert(seen.every(x=>x.path==='/api/status'&&x.method==='GET'&&['status','pedido hoje'].includes(x.query)&&!x.headers.authorization&&!x.headers.cookie&&!x.headers['x-test']));directed++;
  assert(!log.some(x=>x.includes('ERR_HTTP_HEADERS_SENT')));directed++;console.log(JSON.stringify({converter_checks:checks,runtime_checks:directed,mock_requests:seen.length,version:require(path.join(runtime,'package.json')).version,sourceSha256:r.sourceSha256,outputSha256:r.outputSha256,result:'PASS'}));
 }finally{if(RED)await RED.stop();if(server){server.closeAllConnections();await new Promise(r=>server.close(r))}if(mock){mock.closeAllConnections();await new Promise(r=>mock.close(r))}fs.rmSync(dir,{recursive:true,force:true})}
}
main().catch(e=>{console.error(e);process.exitCode=1})
