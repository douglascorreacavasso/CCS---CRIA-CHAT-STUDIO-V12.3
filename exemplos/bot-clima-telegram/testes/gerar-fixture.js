"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),F=require("./fixtures.js");
const base=JSON.parse(fs.readFileSync(path.join(__dirname,"..","workflow-chatbot-telegram.json"),"utf8"));
const fixture=JSON.parse(JSON.stringify(base)), uuid=()=>crypto.randomUUID();
fixture.name="TESTE LOCAL INERTE · Bot do Clima BR (sem rede)";
const start=fixture.nodes.find(n=>n.name==="Telegram Trigger");
start.name="Iniciar teste manual";start.type="n8n-nodes-base.manualTrigger";start.typeVersion=1;start.parameters={};delete start.webhookId;
const fixtureNode={id:uuid(),name:"Escolher fixture",type:"n8n-nodes-base.code",typeVersion:2,position:[100,300],parameters:{mode:"runOnceForAllItems",jsCode:"const cases = "+JSON.stringify(F)+";\nconst caseIndex = 0; // selecione 0.."+(F.length-1)+" para repetir; nenhuma rede\nconst fixture = cases[caseIndex]; if(!fixture)throw Error('Fixture inexistente'); return [{json:{message:{text:fixture.text,chat:{id:123456}},fixture}}];"}};
fixture.nodes.push(fixtureNode);
delete fixture.connections["Telegram Trigger"];
fixture.connections["Iniciar teste manual"]={main:[[{node:"Escolher fixture",type:"main",index:0}]]};fixture.connections["Escolher fixture"]={main:[[{node:"Capturar queue",type:"main",index:0}]]};
for(const n of fixture.nodes.filter(n=>n.type==="n8n-nodes-base.httpRequest")){
 const field=n.name.includes("Geocodificar")?"geo":n.name.includes("queue")?"q":"coords";
 n.type="n8n-nodes-base.code";n.typeVersion=2;n.parameters={mode:"runOnceForAllItems",jsCode:"const fixture=$('Escolher fixture').first().json.fixture; if(!fixture."+field+")throw Error('Ramo HTTP inesperado na fixture'); return [{json:fixture."+field+"}];"};delete n.onError;
}
for(const n of fixture.nodes.filter(n=>n.type==="n8n-nodes-base.telegram")){
 n.type="n8n-nodes-base.code";n.typeVersion=2;n.parameters={mode:"runOnceForAllItems",jsCode:"const fixture=$('Escolher fixture').first().json.fixture; const got=$input.first().json;const expected=fixture.want==='NOT_FOUND'?"+JSON.stringify(require("../logica.js").NOT_FOUND)+":fixture.want==='AMBIGUOUS'?"+JSON.stringify(require("../logica.js").AMBIGUOUS)+":fixture.want; if(got.message!==expected||got.chat_id!=='123456')throw Error('Resultado divergente'); return [{json:{pass:true,fixture:fixture.name,message:got.message,synthetic:true,networkCalls:0}}];"};
}
fixture.active=false;
fs.writeFileSync(path.join(__dirname,"workflow-fixture-local.json"),JSON.stringify(fixture,null,2)+"\n");
