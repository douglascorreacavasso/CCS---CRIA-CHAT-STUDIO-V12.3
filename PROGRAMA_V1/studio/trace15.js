'use strict';
const fs=require('fs'),vm=require('vm');let buf='';process.stdin.on('data',c=>buf+=c);process.stdin.on('end',()=>{
 const p=JSON.parse(buf),source=fs.readFileSync(require('path').join(__dirname,'../web/motor.js'),'utf8');
 function trace(config,turns){let i=0;let math=Object.create(Math);math.random=()=>((++i*7919)%100000)/100000;class FixedDate extends Date{constructor(...args){super(...(args.length?args:[1700000000000]));}static now(){return 1700000000000;}}const ctx=vm.createContext({Math:math,Date:FixedDate});vm.runInContext(source,ctx,{timeout:1000});const m=ctx.CriaChatMotor.criar(config);let r=m.inicio(),arr=[r.respostas];for(const t of turns){r=m.responder(r.estado,t);arr.push(r.respostas)}return JSON.stringify({respostas:arr,etapa:r.estado.etapa,pedido:r.estado.pedido,finalizado:r.estado.finalizado||false});}
 let results=p.cases.map((c,i)=>({index:i+1,nome:c.nome,ok:trace(p.chat,c.turnos)===trace(p.exported,c.turnos)}));console.log(JSON.stringify({total:results.length,equivalentes:results.filter(r=>r.ok).length,results}));
});
