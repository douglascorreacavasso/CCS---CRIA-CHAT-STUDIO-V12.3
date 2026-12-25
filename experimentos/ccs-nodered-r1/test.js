'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm'),cp=require('node:child_process'),path=require('node:path');
const {convert,compiler}=require('./convert');
const root=path.resolve(process.argv[2]||'../ccs-n8n-target-ui-r2');
const P=compiler(root);
const chat={id:'lab-reply-r1',nome:'Laboratório FAQ sintético',flow_v10:{start:'menu',nodes:[
{id:'menu',type:'menu',text:'Menu',options:[{label:'Olá',target:'hello'},{label:'bom dia',target:'hello'},{label:'ajuda',target:'help'},{label:'sair',target:'bye'}]},
{id:'hello',type:'end',text:'Oi! Tudo bem?',options:[]},{id:'help',type:'end',text:'Ajuda: digite olá ou sair.',options:[]},{id:'bye',type:'end',text:'Até logo!',options:[]}
]}};
const config={version:1,channel:'webhook',fallback:'help',actions:{}};
const input={chat,config,workflow:P.compile(chat,config).workflow};
const r=convert(root,input),flow=r.flow;
let count=0;
function check(fn){fn();count++;}
check(()=>assert.equal(flow[0].disabled,true));
check(()=>assert.equal(flow.find(n=>n.type==='http in').url,'/ccs-project-lab-reply-r1'));
check(()=>assert.deepEqual(convert(root,input),r));
check(()=>assert.equal(new Set(flow.map(n=>n.id)).size,flow.length));
check(()=>assert.ok(flow.every(n=>(n.wires||[]).flat().every(id=>flow.some(m=>m.id===id)))));
const types=new Set(['tab','http in','function','switch','http response']);
check(()=>assert.ok(flow.every(n=>types.has(n.type))));
function run(body,headers={},env={}){
 const msg={payload:body,req:{headers},res:{marker:true}};
 const req=msg.req,res=msg.res;
 let at=flow.find(n=>n.type==='http in');
 let port=0,steps=0;
 for(;;){
  if(++steps>flow.length)throw Error('cycle');
  if(at.type==='function'){
   const out=vm.runInNewContext('(function(msg,env){'+at.func+'})(msg,env)',{msg,env:{get:k=>env[k]}},{timeout:100});
   if(Array.isArray(out)){port=out[0]?0:1;assert.equal(out[port],msg);}else{port=0;assert.equal(out,msg);}
  }else if(at.type==='switch'){port=at.rules.findIndex(rule=>rule.v===msg[at.property]);assert.ok(port>=0);}
  else if(at.type==='http response'){assert.equal(msg.req,req);assert.equal(msg.res,res);return JSON.parse(JSON.stringify({status:msg.statusCode,body:msg.payload}));}
  else{port=0;}
  at=flow.find(n=>n.id===at.wires[port][0]);assert.ok(at);
 }
}
const env={CCS_NR_HEADER_NAME:'X-Lab',CCS_NR_HEADER_VALUE:'fixture-only-local'},headers={'x-lab':'fixture-only-local'};
for(const value of ['Olá','OLA','  olá  ','bom dia','BOM   DIA','ajuda','sair','unknown','',null,12,true,[],{},'a'.repeat(101)]){
 check(()=>{const actual=run({message:value},headers,env),expected=P.simulate(chat,config,String(value??''));assert.deepEqual(actual,{status:200,body:{message:expected.message,ok:true}})});
}
for(const body of [null,{},'hello',[],{message:0}])check(()=>assert.equal(run(body,headers,env).body.message,P.simulate(chat,config,String(body?.message??'')).message));
for(const [h,e] of [[{},env],[{'x-lab':'wrong'},env],[{'x-lab':['fixture-only-local']},env],[headers,{}],[headers,{...env,CCS_NR_HEADER_VALUE:''}],[headers,{...env,CCS_NR_HEADER_NAME:'x lab'}],[headers,{...env,CCS_NR_HEADER_VALUE:'fixture-only-locaX'}]])check(()=>assert.equal(run({message:'Olá'},h,e).status,401));
for(const mutate of [
 x=>x.workflow.active=true,x=>x.workflow.nodes[0].parameters.authentication='none',x=>x.workflow.nodes[1].parameters.jsCode+='\nthrow Error("tamper")',x=>x.workflow.nodes[0].credentials={header:{id:'test'}},x=>x.workflow.nodes.push({type:'unknown'}),x=>x.workflow.connections={},x=>x.config.channel='telegram',x=>x.config.actions={hello:{kind:'unknown'}},x=>x.workflow.tags.push('x'),x=>x.chat.flow_v10.nodes[1].text='changed'
])check(()=>{const x=structuredClone(input);mutate(x);assert.throws(()=>convert(root,x));});
const tg={...config,channel:'telegram'};
check(()=>assert.throws(()=>convert(root,{chat,config:tg,workflow:P.compile(chat,tg).workflow}),/Only webhook/));
const cli=path.join(__dirname,'convert.js');
check(()=>assert.deepEqual(JSON.parse(cp.execFileSync(process.execPath,[cli,root],{input:JSON.stringify(input),encoding:'utf8'})),flow));
check(()=>assert.equal(cp.spawnSync(process.execPath,[cli,root],{input:'{}'}).status,1));
console.log(JSON.stringify({checks:count,sourceSha256:r.sourceSha256,outputSha256:r.outputSha256,nodes:flow.length,runtime:'node:vm fixture, NOT Node-RED',result:'PASS'},null,2));
