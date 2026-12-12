(()=>{'use strict';
function normal(s){return String(s??"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim().replace(/\s+/g," ")}

function validate(f){
 const fail=m=>{throw Error(m)},isObj=v=>v&&typeof v==="object"&&!Array.isArray(v),keys=(v,allowed)=>{if(!isObj(v)||Object.keys(v).some(k=>!allowed.includes(k)))fail("Campo desconhecido ou estrutura inválida.")},id=v=>typeof v==="string"&&/^[a-zA-Z0-9_-]{1,60}$/.test(v)&&!["__proto__","constructor","prototype"].includes(v),txt=(v,max=1000)=>typeof v==="string"&&v.trim().length>0&&v.length<=max;
 keys(f,["format","version","id","title","entry","nodes"]);
 if(f.format!=="ccs.dialogue"||f.version!==1||!id(f.id)||!txt(f.title,150)||!id(f.entry)||!Array.isArray(f.nodes)||f.nodes.length<1||f.nodes.length>100)fail("Formato, título, entrada ou quantidade de nós inválida.");
 const by=new Map();
 for(const n of f.nodes){keys(n,n?.kind==="menu"?["id","kind","text","choices"]:["id","kind","text"]);if(!id(n.id)||by.has(n.id)||!txt(n.text)||!["menu","end"].includes(n.kind))fail("Nó inválido ou duplicado.");by.set(n.id,n);if(n.kind==="menu"){if(!Array.isArray(n.choices)||!n.choices.length||n.choices.length>10)fail("Menu deve ter de 1 a 10 opções.");const seen=new Set();for(const [i,c] of n.choices.entries()){keys(c,["label","aliases","target"]);if(!txt(c.label,100)||!id(c.target)||!Array.isArray(c.aliases)||c.aliases.length>10||c.aliases.some(a=>!txt(a,100)))fail("Opção inválida.");const names=new Set([normal(c.label),...c.aliases.map(normal),String(i+1)]);for(const a of names){if(!a||["/start","/restart"].includes(a)||seen.has(a)||(/^\d+$/.test(a)&&a!==String(i+1)))fail("Opções ou números ambíguos.");seen.add(a)}}}}
 if(!by.has(f.entry))fail("Entrada inexistente.");for(const n of by.values())for(const c of n.choices||[])if(!by.has(c.target))fail("Destino inexistente: "+c.target);
 const visited=new Set(),todo=[f.entry];while(todo.length){const k=todo.pop();if(visited.has(k))continue;visited.add(k);for(const c of by.get(k).choices||[])todo.push(c.target)}if(visited.size!==by.size)fail("Há nós inacessíveis.");
 const exits=new Set([...by.values()].filter(n=>n.kind==="end").map(n=>n.id));let changed=true;while(changed){changed=false;for(const n of by.values())if(!exits.has(n.id)&&(n.choices||[]).some(c=>exits.has(c.target))){exits.add(n.id);changed=true}}if(exits.size!==by.size)fail("Há caminhos sem possibilidade de encerramento.");
 return f
}

function turn(f,request){
 validate(f);const nodes=new Map(f.nodes.map(n=>[n.id,n])),r=request&&typeof request==="object"?request:{},v=typeof r.message==="string"?normal(r.message.slice(0,500)):"",current=typeof r.state==="string"?nodes.get(r.state):null;
 let n=nodes.get(f.entry),invalid=false;
 if(current?.kind==="menu"&&!["/start","/restart"].includes(v)){const match=current.choices.find((c,i)=>[String(i+1),normal(c.label),...c.aliases.map(normal)].includes(v));if(match)n=nodes.get(match.target);else{n=current;invalid=true}}
 return {message:(invalid?"Escolha uma opção válida.\n":"")+n.text+(n.kind==="menu"?"\n"+n.choices.map((c,i)=>`${i+1}. ${c.label}`).join("\n"):""),state:n.kind==="menu"?n.id:null,ended:n.kind==="end",invalid}
}

function sample(){return {format:"ccs.dialogue",version:1,id:"atendimento_demo",title:"Atendimento de demonstração",entry:"inicio",nodes:[{id:"inicio",kind:"menu",text:"Como posso ajudar?",choices:[{label:"Horários",aliases:["horario","abertura"],target:"horario"},{label:"Suporte",aliases:["ajuda"],target:"suporte"}]},{id:"horario",kind:"end",text:"Exemplo fictício: atendemos de segunda a sexta, das 9h às 18h."},{id:"suporte",kind:"menu",text:"Qual assunto?",choices:[{label:"Falar com a equipe",aliases:["humano"],target:"equipe"},{label:"Voltar",aliases:["menu"],target:"inicio"}]},{id:"equipe",kind:"end",text:"Consulte o canal de suporte informado pela empresa."}]}}

function compile(f,target,X){
 validate(f);if(X.audit(f).length)throw Error("Possíveis segredos: revise antes de exportar.");
 const code=[normal,validate,turn].map(fn=>fn.toString()).join("\n")+"\nconst flow="+JSON.stringify(f)+";\n";
 if(target==="n8n"){
 const nodes=[{id:"00000000-0000-4000-8000-000000000001",name:"Receber diálogo",type:"n8n-nodes-base.webhook",typeVersion:2,position:[0,0],webhookId:"ccs-dialogue-"+f.id,parameters:{httpMethod:"POST",path:"ccs-dialogue-"+f.id,authentication:"headerAuth",responseMode:"responseNode",options:{}}},{id:"00000000-0000-4000-8000-000000000002",name:"Interpretar diálogo",type:"n8n-nodes-base.code",typeVersion:2,position:[250,0],parameters:{mode:"runOnceForAllItems",jsCode:code+"return [{json:turn(flow,$input.first().json.body)}];"}},{id:"00000000-0000-4000-8000-000000000003",name:"Responder",type:"n8n-nodes-base.respondToWebhook",typeVersion:1.4,position:[500,0],parameters:{respondWith:"json",responseBody:"={{ $json }}",options:{}}}];
 return {name:f.title,nodes,connections:{"Receber diálogo":{main:[[{node:"Interpretar diálogo",type:"main",index:0}]]},"Interpretar diálogo":{main:[[{node:"Responder",type:"main",index:0}]]}},active:false,settings:{executionOrder:"v1"},pinData:{},tags:[]};
 }
 if(target==="nodered"){
 let hash=2166136261;for(const c of f.id)hash=Math.imul(hash^c.charCodeAt(0),16777619)>>>0;const k=i=>hash.toString(16).padStart(8,"0")+String(i).padStart(8,"0"),z=k(0);
 return [{id:z,type:"tab",label:f.title,disabled:true,info:"Demonstração local somente; não publica endpoint HTTP."},{id:k(1),z,type:"inject",name:"Iniciar",props:[{p:"payload"}],payload:"{}",payloadType:"json",repeat:"",crontab:"",once:false,x:100,y:80,wires:[[k(3)]]},{id:k(2),z,type:"inject",name:"Escolher opção 1",props:[{p:"payload"}],payload:JSON.stringify({state:f.entry,message:"1"}),payloadType:"json",repeat:"",crontab:"",once:false,x:140,y:160,wires:[[k(3)]]},{id:k(3),z,type:"function",name:"Interpretar diálogo",func:code+"msg.payload=turn(flow,msg.payload);return msg;",outputs:1,noerr:0,initialize:"",finalize:"",libs:[],x:380,y:120,wires:[[k(4)]]},{id:k(4),z,type:"debug",name:"Resposta",active:true,tosidebar:true,console:false,complete:"payload",targetType:"msg",x:600,y:120,wires:[]}];
 }
 throw Error("Destino não suportado.");
}

function compare(a,b){validate(a);validate(b);const left=new Map(a.nodes.map(n=>[n.id,n])),right=new Map(b.nodes.map(n=>[n.id,n]));const added=[],removed=[],changed=[];for(const [k,n] of right){if(!left.has(k))added.push(k);else if(JSON.stringify(left.get(k))!==JSON.stringify(n))changed.push(k)}for(const k of left.keys())if(!right.has(k))removed.push(k);return {entryChanged:a.entry!==b.entry,titleChanged:a.title!==b.title,idChanged:a.id!==b.id,added,removed,changed}}
const api={validate,turn,sample,compile,compare};if(typeof module!=='undefined')module.exports=api;else window.CCSDialogo=api;})();
