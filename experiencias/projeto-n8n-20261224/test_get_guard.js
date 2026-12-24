'use strict';
const assert=require('node:assert/strict'),path=require('node:path'),P=require('../../PROGRAMA_V1/studio/project_n8n_core.js');
const p=require('./catalogo-webhook.json'),c=p.chat,config=c.n8n_v32;
let n=0;function check(x,label){assert(x,label);n++}
const r=P.compile(c,config),node=r.workflow.nodes.find(n=>n.name.includes('Interpretar entrada')),http=r.workflow.nodes.find(n=>n.type==='n8n-nodes-base.httpRequest');
const evalInput=msg=>new Function('$input',node.parameters.jsCode)({first:()=>({json:{body:{message:msg}}})})[0].json;
check(http.parameters.queryParameters.parameters.every(p=>!String(p.value).includes('$json.message')),'No raw input mapped to GET');
check(evalInput(' STATUS ').queryCommand==='status','Configured literal matched from normalized command');
for(const s of ['senha privada teste','', 'x'.repeat(101),'/start desconhecido']){
 const o=evalInput(s);
 check(o.route===config.fallback&&o.queryCommand===null,'Unknown, empty or oversized input not sent to GET');
}
check(P.simulate(c,config,'senha privada teste',{http:{statusCode:200,body:{status:'forbidden'}}}).target===config.fallback,'Unknown input local fallback');
try{P.compile(c,{...config,fallback:'resultado'});assert.fail('GET fallback accepted')}catch(e){check(/fallback local/.test(e.message),'GET fallback rejected')}
console.log(n+'/8 external GET privacy guard tests');
