'use strict';
const D=require('../studio/dialogue_core.js'),X=require('../studio/interchange_core.js');
function tests(D,X){
 let count=0;const ok=(v,m)=>{if(!v)throw Error(m);count++},bad=(f,m)=>{let thrown=false;try{f()}catch{thrown=true}ok(thrown,m)};const f=D.sample(),copy=x=>JSON.parse(JSON.stringify(x));
 ok(D.validate(f)===f,"valid");const start=D.turn(f,{});ok(start.state==="inicio"&&!start.ended,"start");const h=D.turn(f,{state:start.state,message:"  HORÁRIO  "});ok(h.ended&&h.message.includes("18h"),"alias");const s=D.turn(f,{state:"inicio",message:"2"});ok(s.state==="suporte","menu");ok(D.turn(f,{state:s.state,message:"voltar"}).state==="inicio","loop");ok(D.turn(f,{state:s.state,message:"???"}).invalid,"invalid");ok(D.turn(f,{state:"unknown",message:"1"}).state==="inicio","unknown state");ok(D.turn(f,{state:s.state,message:"/restart"}).state==="inicio","reset");
 for(const mutate of [x=>x.entry="missing",x=>x.nodes.push(copy(x.nodes[0])),x=>x.nodes[0].choices[0].target="missing",x=>x.nodes[0].choices[0].aliases.push("2"),x=>x.nodes.push({id:"hidden",kind:"end",text:"hidden"}),x=>{x.nodes=[{id:"inicio",kind:"menu",text:"loop",choices:[{label:"loop",aliases:[],target:"inicio"}]}]},x=>x.nodes[0].secret="bad",x=>x.nodes[0].choices[0].label=""]){const x=copy(f);mutate(x);bad(()=>D.validate(x),"bad structure")}
 const n=D.compile(f,"n8n",X),r=D.compile(f,"nodered",X);ok(n.active===false&&r[0].disabled===true,"inactive");ok(X.classify(n)==="n8n"&&X.classify(r)==="nodered","formats");
 const runN=new Function("$input",n.nodes[1].parameters.jsCode),runR=new Function("msg",r.find(n=>n.type==="function").func);
 for(let i=0;i<600;i++){const req=[{}, {state:"inicio",message:"1"},{state:"inicio",message:"2"},{state:"suporte",message:"voltar"},{state:"suporte",message:"humano"},{state:"suporte",message:"wrong"},{state:"bad",message:"/restart"}][i%7];const result=JSON.stringify(D.turn(f,req));ok(JSON.stringify(runN({first:()=>({json:{body:req}})})[0].json)===result,"n8n parity");ok(JSON.stringify(runR({payload:req}).payload)===result,"node red parity")}
 const b=copy(f);b.nodes[1].text="Novo";ok(D.compare(f,b).changed.join()==="horario","diff");const secret=copy(f);secret.nodes[1].text="Bearer abcdefghijklmnop";bad(()=>D.compile(secret,"n8n",X),"secret");return count
}
console.log(tests(D,X)+' verificações de diálogo aprovadas');
