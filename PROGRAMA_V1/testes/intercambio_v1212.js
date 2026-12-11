'use strict';
const X=require('../studio/interchange_core.js'),A=require('../studio/automation_core.js');
function test(X,A){
 let n=0;const ok=(x,msg)=>{if(!x)throw Error(msg);n++},bad=(f,msg)=>{let fail=false;try{f()}catch{fail=true}ok(fail,msg)};
 const c={id:"cliente_1",dados:{faq:[{pergunta:"Horário?",resposta:"9h às 18h"},{pergunta:"Teste",resposta:"<img src=x onerror=alert(1)>"}]}};
 const p=X.portable(c,A);ok(X.classify(p)==="ccs-faq","portable");ok(JSON.stringify(X.toChat(X.parse(JSON.stringify(p)),A))===JSON.stringify(c),"roundtrip");const web=X.webPackage(p,A);new Function(web.code);ok(web.html.includes(web.tag)&&!web.html.includes("onerror"),"web");ok(!web.code.includes("innerHTML"),"DOM safe");ok(web.code.includes("textContent"),"DOM text");
 const n8=A.n8nBuild("faq-webhook",c),nr=A.nodeRedBuild(c),make={name:"Make",flow:[{id:1,module:"http:ActionSendData",version:3,routes:[{flow:[{id:2,module:"util:SetVariable"}]}]}],metadata:{foo:7}};
 for(const [format,doc] of [["n8n",n8],["nodered",nr],["make",make]]){const x=X.parse(JSON.stringify(doc));ok(X.classify(x)===format,"detect");ok(X.inventory(x).rows.length>=2,"inventory");const before=JSON.stringify(x),d=X.nativeDraft(x,{label:"Novo"});ok(JSON.stringify(x)===before,"immutability");ok(X.classify(d)===format,"same platform");ok(X.audit(d).length===0,"no secret")}
 ok(X.nativeDraft({...n8,active:true}).active===false,"inactive");ok(X.nativeDraft(nr)[0].disabled===true,"disabled");ok(X.nativeDraft(make).metadata.foo===7,"opaque");
 ok(X.nativeDraft(n8,{node:0,x:8,y:9}).nodes[0].position[0]===8,"position");
 for(const secret of [{credentials:{telegram:{id:"ref"}}},{pinData:{a:[1]}},{password:"secret"},{extra:"Bearer abcdefghijklmnop"},{extra:"https://example.com?appid=12345"}]){const doc={...n8,...secret};ok(X.audit(doc).length>0,"secret");bad(()=>X.nativeDraft(doc),"block")}
 for(const str of ["{","[]","{\"__proto__\":1}"," ".repeat(2000001)])bad(()=>{const x=X.parse(str);X.classify(x)},"malformed");
 bad(()=>X.toChat({...p,clientId:"../escape"},A),"path");bad(()=>X.toChat({...p,faq:[]},A),"empty");bad(()=>X.nativeDraft(n8,{node:99,x:0,y:0}),"node");bad(()=>X.nativeDraft(n8,{node:0,x:"NaN",y:0}),"coordinate");
 for(let i=0;i<300;i++){const d={...n8,unknown:{version:i,foo:["x",i,{keep:true}]}};const y=X.nativeDraft(X.parse(JSON.stringify(d)),{label:"v"+i});ok(JSON.stringify(y.unknown)===JSON.stringify(d.unknown),"unknown field "+i)}
 return n
}
console.log(test(X,A)+' verificações de intercâmbio aprovadas');
