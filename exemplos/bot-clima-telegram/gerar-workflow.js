"use strict";
const fs=require("node:fs"),crypto=require("node:crypto"),L=require("./logica.js");
const id=()=>crypto.randomUUID();
const nodes=[],connections={};
function add(name,type,typeVersion,position,parameters,extra={}){nodes.push({parameters,id:id(),name,type:"n8n-nodes-base."+type,typeVersion,position,...extra});return name;}
function link(from,to,branch=0){connections[from]??={main:[]};while(connections[from].main.length<=branch)connections[from].main.push([]);connections[from].main[branch].push({node:to,type:"main",index:0});}
function boolIF(name,field,pos){return add(name,"if",2.2,pos,{conditions:{options:{caseSensitive:true,leftValue:"",typeValidation:"strict",version:2},conditions:[{id:id(),leftValue:"={{ $json."+field+" }}",rightValue:"",operator:{type:"boolean",operation:"true",singleValue:true}}],combinator:"and"},options:{}});}
const src=names=>"const STATES = "+JSON.stringify(L.STATES)+";\nconst NOT_FOUND = "+JSON.stringify(L.NOT_FOUND)+";\nconst AMBIGUOUS = "+JSON.stringify(L.AMBIGUOUS)+";\n"+names.map(n=>L[n].toString()).join("\n");
function code(name,pos,fnames,last){return add(name,"code",2,pos,{mode:"runOnceForAllItems",jsCode:src(fnames)+"\n"+last});}
function http(name,pos,url,params){return add(name,"httpRequest",4.2,pos,{method:"GET",url,sendQuery:true,queryParameters:{parameters:params.map(([name,value])=>({name,value}))},options:{redirect:{redirect:{followRedirects:false}},timeout:10000,response:{response:{fullResponse:true,neverError:true,responseFormat:"json"}}}},{onError:"continueRegularOutput"});}
const appid=["appid","={{ $env.OPENWEATHER_API_KEY }}"],units=["units","metric"],lang=["lang","pt_br"];
const t=add("Telegram Trigger","telegramTrigger",1.2,[0,300],{updates:["message"],additionalFields:{}},{webhookId:id()});
const set=add("Capturar queue","set",3.4,[220,300],{assignments:{assignments:[{id:id(),name:"queue",value:"={{ typeof $json.message?.text === 'string' ? $json.message.text : '' }}",type:"string"},{id:id(),name:"chat_id",value:"={{ String($json.message?.chat?.id ?? '') }}",type:"string"}]},options:{}});
const norm=code("Normalizar e validar",[440,300],["fold","stateCode","normalizeInput"],"return [{json:normalizeInput($input.first().json)}];");
const chat=boolIF("Chat válido?","chat_ok",[660,300]);
const input=boolIF("Entrada válida?","input_ok",[880,220]);
const geo=http("HTTP - Geocodificar",[1100,100],"https://api.openweathermap.org/geo/1.0/direct",[["q","={{ $json.queue }}"],["limit","5"],appid]);
const choose=code("Confirmar cidade e UF",[1320,100],["fold","stateCode","httpStatus","serviceMessage","distanceKm","selectGeo"],"return [{json:selectGeo($input.first().json,$('Normalizar e validar').first().json)}];");
const geoOk=boolIF("Localização confirmada?","geo_ok",[1540,100]);
const qOK=boolIF("Nome único?","use_q",[1760,0]);
const q=http("HTTP - Clima por queue (compatível)",[1980,-180],"https://api.openweathermap.org/data/2.5/weather",[["q","={{ $json.queue }}"],units,lang,appid]);
const evalQ=code("Validar clima por nome",[2200,-180],["httpStatus","serviceMessage","distanceKm","weatherResult"],"return [{json:weatherResult($input.first().json,$('Confirmar cidade e UF').first().json,'q')}];");
const fallback=boolIF("Precisa coordenadas?","needs_coords",[2420,-180]);
const coords=http("HTTP - Clima por coordenadas",[2640,40],"https://api.openweathermap.org/data/2.5/weather",[["lat","={{ $('Confirmar cidade e UF').first().json.lat }}"],["lon","={{ $('Confirmar cidade e UF').first().json.lon }}"],units,lang,appid]);
const evalCoord=code("Extrair temperatura e validar HTTP",[2860,40],["httpStatus","serviceMessage","distanceKm","weatherResult"],"return [{json:weatherResult($input.first().json,$('Confirmar cidade e UF').first().json,'coords')}];");
const ok=boolIF("Resposta válida?","ok",[3080,100]);
const sendParams={resource:"message",operation:"sendMessage",chatId:"={{ $json.chat_id }}",text:"={{ $json.message }}",additionalFields:{appendAttribution:false}};
const good=add("Telegram - Temperatura","telegram",1.2,[3300,-40],sendParams);
const bad=add("Telegram - Mensagem de erro","telegram",1.2,[3300,380],sendParams);
link(t,set);link(set,norm);link(norm,chat);link(chat,input);link(input,geo);link(input,bad,1);link(geo,choose);link(choose,geoOk);link(geoOk,qOK);link(geoOk,bad,1);
link(qOK,q);link(qOK,coords,1);link(q,evalQ);link(evalQ,fallback);link(fallback,coords);link(fallback,ok,1);link(coords,evalCoord);link(evalCoord,ok);link(ok,good);link(ok,bad,1);
const wf={name:"Bot do Clima BR · Telegram",nodes,connections,active:false,settings:{executionOrder:"v1",saveDataErrorExecution:"none",saveDataSuccessExecution:"none",saveManualExecutions:false,saveExecutionProgress:false},pinData:{},tags:[]};
const json=JSON.stringify(wf,null,2)+"\n";for(const n of ["workflow-chatbot-telegram.json","workflow-telegram-chatbot.json"])fs.writeFileSync(n,json);
console.log("Workflow exportável:",nodes.length,"nós");
