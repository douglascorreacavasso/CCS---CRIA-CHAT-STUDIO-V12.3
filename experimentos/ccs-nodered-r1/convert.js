'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),util=require('node:util');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const pins={project_n8n_core:'b3a623b36c135eb680126e2641fb19de675eab7327cbf6b26d1cfc85c75dcc93',automation_core:'0c12e38ed47e609efbadd8ced4f0c9e352c24e71db48cf429d6ac9bc7a60762f',interchange_core:'0c6d662dbf3ca321f54084bbaebc71988ff920c910cee02439c43811ab4f5cfa'};
function compiler(root){
 const dir=path.resolve(root,'PROGRAMA_V1/studio');
 for(const [f,s] of Object.entries(pins)){
  const bytes=fs.readFileSync(path.join(dir,f+'.js'));
  // Git/Windows line ending difference only.
  const normalized=bytes.toString('utf8').replace(/\r?\n/g,'\r\n');
  if(hash(bytes)!==s&&hash(normalized)!==s)throw Error('R2 source integrity mismatch: '+f);
 }
 return require(path.join(dir,'project_n8n_core.js'));
}
const authCode=`const name=env.get('CCS_NR_HEADER_NAME'),secret=env.get('CCS_NR_HEADER_VALUE');
let valid=typeof name==='string'&&/^[a-zA-Z0-9-]{1,100}$/.test(name)&&typeof secret==='string'&&secret.trim().length>0&&secret.length<=4096;
const value=valid?msg.req?.headers?.[name.toLowerCase()]:undefined;
valid=valid&&typeof value==='string'&&value.length===secret.length;
if(valid){let mismatch=0;for(let i=0;i<secret.length;i++)mismatch|=secret.charCodeAt(i)^value.charCodeAt(i);valid=mismatch===0;}
if(!valid){msg.statusCode=401;msg.payload={ok:false,message:'Unauthorized'};msg.headers={'content-type':'application/json'};return [null,msg];}
return [msg,null];`;
function convert(root,input){
 if(!input||!input.chat||!input.config||!input.workflow)throw Error('Expected chat, config, workflow');
 const P=compiler(root),v=P.validate(input.chat,input.config);
 if(v.config.channel!=='webhook'||Object.values(v.config.actions).some(a=>a.kind!=='reply'))throw Error('Only webhook terminal replies supported (no Telegram, external GET, or other actions)');
 const canonical=P.compile(input.chat,input.config).workflow;
 if(!util.isDeepStrictEqual(canonical,input.workflow))throw Error('Not the exact inactive CCS R2 native graph');
 const id=label=>hash(input.chat.id+'\0'+label).slice(0,16),z=id('flow'),reply=id('response'),route=id('switch');
 const node=(label,type,opts)=>({id:id(label),type,z,...opts});
 const nodes=[{id:z,type:'tab',label:input.chat.nome,disabled:true,info:'CCS R2 Node-RED candidate; disabled until manually configured and enabled.'},
 node('in','http in',{name:'POST CCS',url:'/ccs-project-'+input.chat.id,method:'post',upload:false,swaggerDoc:'',x:120,y:80,wires:[[id('auth')]]}),
 node('auth','function',{name:'Header auth (environment)',func:authCode,outputs:2,noerr:0,initialize:'',finalize:'',libs:[],x:370,y:80,wires:[[id('normalize')],[reply]]}),
 node('normalize','function',{name:'Normalize and route',func:`const routes=${JSON.stringify(v.routes)};
const input=String(msg.payload?.message??'');
const command=input.length<=100?input.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim().replace(/\\s+/g,' '):null;
msg.ccsRoute=routes.find(r=>r.label===command)?.target||${JSON.stringify(v.config.fallback)};
return msg;`,outputs:1,noerr:0,initialize:'',finalize:'',libs:[],x:610,y:80,wires:[[route]]}),
 node('switch','switch',{name:'Route',property:'ccsRoute',propertyType:'msg',rules:v.leaves.map(n=>({t:'eq',v:n.id,vt:'str'})),checkall:'false',repair:false,outputs:v.leaves.length,x:850,y:80,wires:v.leaves.map(n=>[id('leaf:'+n.id)])}),
 ...v.leaves.map((n,i)=>node('leaf:'+n.id,'function',{name:'Reply '+n.id,func:`msg.statusCode=200;msg.payload={message:${JSON.stringify(n.text)},ok:true};msg.headers={'content-type':'application/json'};return msg;`,outputs:1,noerr:0,initialize:'',finalize:'',libs:[],x:1070,y:100+i*50,wires:[[reply]]})),
 node('response','http response',{name:'HTTP JSON response',statusCode:'',headers:{},x:1310,y:80,wires:[]})];
 if(new Set(nodes.map(n=>n.id)).size!==nodes.length)throw Error('Generated node ID collision');
 return {flow:nodes,sourceSha256:hash(JSON.stringify(canonical)),outputSha256:hash(JSON.stringify(nodes)),status:'disabled-import-candidate'};
}
if(require.main===module){try{
 if(process.argv.length!==3)throw Error('Usage: node convert.js <CCS-R2-checkout> < input.json');
 const r=convert(process.argv[2],JSON.parse(fs.readFileSync(0,'utf8')));process.stdout.write(JSON.stringify(r.flow,null,2)+'\n');
}catch(e){console.error(e.message);process.exitCode=1;}}
module.exports={convert,compiler};
