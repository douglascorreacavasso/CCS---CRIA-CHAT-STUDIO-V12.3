'use strict';
const M=require('../studio/imports_core.js'),X=require('../studio/interchange_core.js');
function tests(M,X){
 let count=0;const ok=(v,m)=>{if(!v)throw Error(m);count++},bad=(f,m)=>{let thrown=false;try{f()}catch{thrown=true}ok(thrown,m)},clone=v=>JSON.parse(JSON.stringify(v));
 for(const k of ["activepieces","dify","flowise","langflow"]){const s=M.sample(k),r=M.inspect(k,s,X);ok(r.rows.length===2&&r.edges.length===1,k+" graph");ok(!r.conversion.automatic&&r.conversion.unmapped.length===2,k+" loss");ok(!r.secrets.length,k+" clean");const orig=JSON.stringify(s);for(let i=0;i<200;i++){const d=clone(s);d.extra={version:i,values:[1,"a",{unknown:true}]};const v=M.revision(k,d,X,k==="activepieces"?{title:"Rev "+i}:{node:"end",x:i,y:-i});ok(JSON.stringify(v.extra)===JSON.stringify(d.extra),k+" preserve");const b=M.inspect(k,v,X);ok(b.rows.length===r.rows.length&&b.edges.length===r.edges.length,k+" structure");}ok(JSON.stringify(s)===orig,k+" immutable");
 for(const value of [{apiKey:"fake-secret"},{authorization:"Bearer abcdefghijklmnop"},{sampleData:{x:1}}]){const d={...s,extra:value};ok(M.inspect(k,d,X).secrets.length>0,k+" detect");bad(()=>M.revision(k,d,X),k+" block")}
 bad(()=>M.inspect(k,{},X),k+" invalid");const changed=clone(s);if(k==="activepieces")changed.flows[0].trigger.nextAction.displayName="Alterado";else{const g=k==="dify"?changed.workflow.graph:k==="langflow"?changed.data:changed;const d=g.nodes[1].data;if(k==="dify")d.title="Alterado";else if(k==="langflow")d.display_name="Alterado";else d.label="Alterado";}
 ok(M.compare(k,s,changed,X).inventoryChanged.length===1,k+" diff");
 }
 const s=M.sample("flowise"),wrapped={name:"Demo",flowData:JSON.stringify(s)};ok(M.inspect("flowise",wrapped,X).shape==="flowData","wrapped");ok(JSON.parse(M.revision("flowise",wrapped,X,{title:"B",node:"end",x:10,y:20}).flowData).nodes[1].position.y===20,"wrapped edit");
 const secret=clone(s);secret.nodes[1].data.inputs={apiKey:"abc"};bad(()=>M.revision("flowise",{flowData:JSON.stringify(secret)},X),"nested secret");
 const d=clone(s);d.edges[0].target="absent";ok(M.inspect("flowise",d,X).warnings.some(x=>x.includes("ausente")),"dangling");
 const p=M.sample("activepieces");p.flows[0].trigger.nextAction.children=[{name:"branch_1",type:"PIECE",settings:{pieceName:"piece-a"}}];ok(M.inspect("activepieces",p,X).rows.length===3,"branch");
 const q=clone(s);q.nodes[1].id=q.nodes[0].id;bad(()=>M.compare("flowise",q,s,X),"duplicate");
 bad(()=>M.revision("flowise",s,X,{node:"end",x:1e100,y:1}),"coordinate");
 return count
}
console.log(tests(M,X)+' verificações de importadores aprovadas');
