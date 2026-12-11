'use strict';
const A=require('../studio/automation_core.js');
const n=A.testAll();
const assert=require('node:assert/strict');
const chat={id:'fixture',dados:{faq:[{pergunta:'Oi',resposta:'Olá'}]}};
for(const model of ['faq-webhook','faq-telegram','weather','https']){const w=A.n8nBuild(model,chat,{url:'https://example.com/orders',field:'status'});for(const n of w.nodes.filter(n=>n.type.endsWith('.code')))assert.doesNotThrow(()=>new Function('$input','$',n.parameters.jsCode));}
const f=A.nodeRedBuild(chat).find(n=>n.type==='function');const run=new Function('msg',f.func);assert.deepEqual(run({payload:'OI'}),[{payload:{message:'Olá'}},null]);assert.equal(run({payload:{message:'oi'},req:{}})[1].payload.message,'Olá');
console.log(n+' verificações de lógica/estrutura + sintaxe dos Code nodes e execução do Function Node-RED.');
