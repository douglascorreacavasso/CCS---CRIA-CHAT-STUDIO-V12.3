'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),util=require('node:util');
const R1=require('../ccs-nodered-r1/convert.js');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function convert(root,input){
 const P=R1.compiler(root),v=P.validate(input.chat,input.config);
 const get=v.leaves.filter(n=>v.config.actions[n.id].kind==='get_json');
 if(v.config.channel!=='webhook'||get.length!==1||v.leaves.some(n=>!['reply','get_json'].includes(v.config.actions[n.id].kind)))throw Error('R3 only webhook with one controlled GET and terminal replies');
 const original=P.compile(input.chat,input.config).workflow;
 if(!util.isDeepStrictEqual(original,input.workflow))throw Error('Native inactive graph mismatch');
 const leaf=get[0],a=v.config.actions[leaf.id],id=label=>hash(input.chat.id+'\0'+label).slice(0,16);
 // Reuse already-tested R1 ingress/auth/reply graph. The original compiled graph, not this
 // local projected skeleton, is the input verified above and the source digest below.
 const cfg={...input.config,actions:{...input.config.actions,[leaf.id]:{kind:'reply'}}};
 const skeleton=R1.convert(root,{chat:input.chat,config:cfg,workflow:P.compile(input.chat,cfg).workflow}).flow;
 const z=skeleton[0].id,response=id('response'),format=id('get:format'),request=id('get:request');
 const handler=skeleton.find(n=>n.id===id('leaf:'+leaf.id));
 const normalize=skeleton.find(n=>n.id===id('normalize'));
 normalize.func=normalize.func.replace('msg.ccsRoute=routes.find(r=>r.label===command)?.target||','const match=routes.find(r=>r.label===command);msg.ccsQuery=match?.label||null;\nmsg.ccsRoute=match?.target||');
 const allowed=v.routes.filter(r=>r.target===leaf.id).map(r=>r.label);
 // R3 deliberately only permits an administrator-controlled loopback bridge for the
 // declared source URL. A caller cannot provide a URL, header, or arbitrary query.
 const sourcePath=new URL(a.url).pathname;
 if(!/^\/[a-zA-Z0-9_./~-]*$/.test(sourcePath)||sourcePath.split('/').includes('..'))throw Error('Unsupported source path');
 handler.name='Controlled GET '+leaf.id;
 handler.outputs=2;
 handler.func=`const source=${JSON.stringify(a.url)},base=env.get('CCS_NR_GET_BASE'),bound=env.get('CCS_NR_GET_SOURCE');
const allowed=${JSON.stringify(allowed)};
if(bound!==source||typeof base!=='string'||!/^http:\\/\\/127\\.0\\.0\\.1:[1-9][0-9]{0,4}$/.test(base)||Number(base.split(':').pop())>65535||!allowed.includes(msg.ccsQuery)){
 msg.ccsGetFailure=true;return [null,msg];
}
msg.url=base+${JSON.stringify(sourcePath)}+'?'+${JSON.stringify(a.param)}+'='+encodeURIComponent(msg.ccsQuery);
msg.payload=undefined;msg.headers={'accept':'application/json'};msg.followRedirects=false;msg.requestTimeout=1000;delete msg.cookies;delete msg.auth;
return [msg,null];`;
 handler.wires=[[request],[format]];
 skeleton.push({id:request,type:'http request',z,name:'GET through controlled loopback',method:'GET',ret:'txt',paytoqs:'ignore',url:'',tls:'',persist:false,proxy:'',insecureHTTPParser:false,authType:'',senderr:true,headers:[],x:1250,y:150,wires:[[format]]},
 {id:id('get:catch'),type:'catch',z,name:'GET transport failure',scope:[request],uncaught:false,x:1250,y:230,wires:[[format]]},
 {id:format,type:'function',z,name:'Validate status and JSON field',func:`const status=Number(msg.statusCode);let value;
if(msg.ccsGetFailure!==true&&!msg.error&&status===200&&typeof msg.payload==='string'&&msg.payload.length<=262144){try{value=JSON.parse(msg.payload)}catch(e){}}
for(const key of ${JSON.stringify(a.field.split('.'))}){if(value===null||typeof value!=='object'||!Object.prototype.hasOwnProperty.call(value,key)){value=undefined;break;}value=value[key];}
const ok=['string','number','boolean'].includes(typeof value)&&String(value).length<=500&&!!String(value).trim();
const text=ok?${JSON.stringify(leaf.text)}.replace(/\\{([a-zA-Z]+)\\}/g,(_,k)=>k==='value'?String(value):''):${JSON.stringify(a.error)};
msg.statusCode=200;msg.payload={message:text,ok};msg.headers={'content-type':'application/json'};delete msg.url;delete msg.ccsQuery;return msg;`,outputs:1,noerr:0,initialize:'',finalize:'',libs:[],x:1490,y:150,wires:[[response]]});
 if(new Set(skeleton.map(n=>n.id)).size!==skeleton.length)throw Error('Node ID collision');
 return {flow:skeleton,sourceSha256:hash(JSON.stringify(original)),outputSha256:hash(JSON.stringify(skeleton)),status:'disabled-import-candidate',scope:'single-get-loopback-bridge'};
}
if(require.main===module){try{if(process.argv.length!==3)throw Error('Usage: node convert.js <CCS-checkout> < input.json');const r=convert(process.argv[2],JSON.parse(fs.readFileSync(0,'utf8')));process.stdout.write(JSON.stringify(r.flow,null,2)+'\n')}catch(e){console.error(e.message);process.exitCode=1}}
module.exports={convert};
