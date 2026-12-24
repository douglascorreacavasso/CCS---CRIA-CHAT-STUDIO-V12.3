/* Compile the saved CCS customer flow into native n8n nodes.
   Scope: single-turn command router with terminal replies/authorized GET operations.
   Not a multi-turn Telegram state store; unsupported structures fail closed. */
'use strict';
(()=>{
const A=typeof module!=='undefined'?require('./automation_core.js'):window.CCSAutomacao;
const X=typeof module!=='undefined'?require('./interchange_core.js'):window.CCSIntercambio;
const GEO='https://api.openweathermap.org/geo/1.0/direct', WEATHER='https://api.openweathermap.org/data/2.5/weather';
const ENV_APPID='={{ $env.OPENWEATHER_API_KEY }}';
const id=s=>typeof s==='string'&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,59}$/.test(s);
const obj=v=>v&&typeof v==='object'&&!Array.isArray(v);
const exact=(v,keys)=>obj(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const fail=m=>{throw Error(m)};
function text(v,max=1500){return typeof v==='string'&&v.trim()&&v.length<=max&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(v)}
function template(txt,fields){
 if(!text(txt)||/\{[^{}]*\}/g.test(txt)&&[...txt.matchAll(/\{([^{}]*)\}/g)].some(m=>!fields.includes(m[1])))fail('Modelo de resposta contém campo não permitido.');
 return txt;
}
function validate(chat,config){
 if(!obj(chat)||!id(chat.id)||!text(chat.nome,300)||!obj(chat.flow_v10))fail('Salve primeiro o fluxo de um cliente real.');
 const f=chat.flow_v10;
 const tone=chat.tone_v36??'normal';if(!['normal','natural_br'].includes(tone))fail('Perfil de tom inválido.');
 if(f.nodes?.some(n=>n?.ref18))fail('Referência de fonte exige resolução explícita; texto bruto não é exportado.');
 if(!Array.isArray(f.nodes)||f.nodes.length<2||f.nodes.length>18)fail('Escopo: 2 a 18 blocos de turno único.');
 const by=new Map();
 for(const n of f.nodes){if(!id(n.id)||by.has(n.id)||!text(n.text)||!Array.isArray(n.options))fail('Bloco inválido.');by.set(n.id,n)}
 const entry=by.get(f.start);
 if(entry?.type!=='menu'||!entry.options.length)fail('Início deve ser menu/roteador de turno único.');
 const leaves=f.nodes.filter(n=>n.id!==f.start);
 if(leaves.some(n=>n.type!=='end'||n.options.length))fail('Fluxos em vários turnos exigem estado persistente; não foram convertidos.');
 const ids=new Set(leaves.map(n=>n.id));
 const routes=[],labels=new Set(),targetIds=new Set();
 for(const o of entry.options){
   if(!exact(o,['label','target'])||!text(o.label,100)||!ids.has(o.target))fail('Somente opções diretas para blocos finais, sem condições de estado.');
   const label=A.norm(o.label);if(labels.has(label))fail('Comandos equivalentes em conflito.');
   labels.add(label);targetIds.add(o.target);routes.push({label,target:o.target});
 }
 if(targetIds.size!==ids.size)fail('Bloco final não alcançável pelo menu.');
 if(!exact(config,['version','channel','fallback','actions'])||config.version!==1||!['telegram','webhook'].includes(config.channel)||!ids.has(config.fallback)||!obj(config.actions)||Object.keys(config.actions).some(k=>!ids.has(k)))fail('Configuração de canal, fallback ou ações inválida.');
 const actions={};
 for(const leaf of leaves){
   const a=config.actions[leaf.id]||{kind:'reply'};
   if(a.kind==='reply'){
      if(!exact(a,['kind']))fail('Resposta simples inválida.');actions[leaf.id]={kind:'reply'};
   }else if(a.kind==='weather'){
      const fields=['kind','method','geoUrl','weatherUrl','params','decimals','invalid','notFound','error'];
      if(!exact(a,Object.hasOwn(a,'authMode')?[...fields,'authMode']:fields)||a.method!=='GET'||a.geoUrl!==GEO||a.weatherUrl!==WEATHER||Object.hasOwn(a,'authMode')&&!['vault','environment'].includes(a.authMode))fail('Clima exige os endpoints oficiais OpenWeather GET.');
      if(!exact(a.params,['units','lang','geoLimit'])||!['metric','imperial'].includes(a.params.units)||!['pt_br','en'].includes(a.params.lang)||!Number.isInteger(a.params.geoLimit)||a.params.geoLimit<1||a.params.geoLimit>5||!Number.isInteger(a.decimals)||a.decimals<0||a.decimals>2)fail('Parâmetros ou transformação de clima inválidos.');
      for(const k of ['invalid','notFound','error'])if(!text(a[k]))fail('Mensagens de clima obrigatórias.');
      template(leaf.text,['city','uf','temp','unit']);
      actions[leaf.id]={...a};
      // Keep legacy persisted config and digest byte-compatible for vault mode.
      if(a.authMode==='vault')delete actions[leaf.id].authMode;
   }else if(a.kind==='get_json'){
      if(!exact(a,['kind','method','url','param','field','error'])||a.method!=='GET'||!text(a.error))fail('Consulta pública GET inválida.');
      if(config.fallback===leaf.id||routes.filter(r=>r.target===leaf.id).some(r=>!/^[-a-z0-9][a-z0-9 _/-]{0,99}$/.test(r.label)))fail('GET público exige comando explícito permitido e fallback local; não encaminha texto livre.');
      const normalized=A.lookupConfig({url:a.url,param:a.param,field:a.field});
      if(/token|secret|password|api_?key|appid|authorization/i.test(a.param)||/token|secret|password|api_?key|appid|authorization/i.test(a.field))fail('Campo sensível não permitido.');
      template(leaf.text,['value']);
      actions[leaf.id]={...a,...normalized};
   }else fail('Ação desconhecida.');
 }
 const clean={version:1,channel:config.channel,fallback:config.fallback,actions};
 if(X.audit({chat:{id:chat.id,nome:chat.nome,flow_v10:f},config:clean}).length)fail('Possíveis segredos no projeto; remova antes de salvar.');
 const styled=leaves.map(n=>{const a=actions[n.id];if(tone==='natural_br'&&a.kind==='weather'&&a.params.lang==='pt_br'){const placeholders=[...n.text.matchAll(/\{([^{}]+)\}/g)].map(m=>m[1]);if(placeholders.length===4&&new Set(placeholders).size===4&&['city','uf','temp','unit'].every(k=>placeholders.includes(k))&&/^(?:🌤️?\s*)?(?:(?:[Cc]lima|[Tt]emperatura|[Aa]gora) (?:em )?)?\{city\}(?:\s*[/,-]\s*|\s+)\{uf\}\s*[:,-]?\s*\{temp\}\s*\{unit\}[.!]?$/u.test(n.text.trim()))return {...n,text:'Agora em {city}/{uf}: {temp} {unit}.'};}return n});
 return {entry,leaves:styled,routes,config:clean};
}
function matchedCommand(v,routes){if(typeof v!=='string'||v.length>100)return null;const command=v.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim().replace(/\s+/g,' ');return routes.find(r=>r.label===command)||null}
function routeMessage(v,routes,fallback){return matchedCommand(v,routes)?.target||fallback}
function substitute(t,values){return t.replace(/\{([a-zA-Z]+)\}/g,(_,k)=>Object.hasOwn(values,k)?String(values[k]):'')}
function weatherResult(city,res,a,txt){
 const b=res?.body,status=Number(res?.statusCode);
 const ok=city.located&&status===200&&Number(b?.cod)===200&&b?.sys?.country==='BR'&&Number.isFinite(b?.main?.temp)&&Number.isFinite(b?.coord?.lat)&&Number.isFinite(b?.coord?.lon)&&Math.abs(b.coord.lat-city.lat)<=0.01&&Math.abs(b.coord.lon-city.lon)<=0.01;
 return {chatId:city.chatId,ok,status,message:ok?substitute(txt,{city:city.cityName,uf:city.uf,temp:b.main.temp.toFixed(a.decimals),unit:a.params.units==='metric'?'°C':'°F'}):a.error};
}
function compile(chat,config){
 const v=validate(chat,config),cfg=v.config;
 const nodes=[],connections={},mapping={};
 function add(src,part,type,typeVersion,parameters,x,y,extra={}){
   const name=src+' · '+part;
   if(nodes.some(n=>n.name===name))fail('Nome de nó duplicado.');
   nodes.push({id:'00000000-0000-4000-8000-'+String(nodes.length+1).padStart(12,'0'),name,type:'n8n-nodes-base.'+type,typeVersion,parameters,position:[x,y],...extra});
   (mapping[src]??=[]).push(name);return name;
 }
 function wire(from,to,branch=0){const c=connections[from]??={main:[]};while(c.main.length<=branch)c.main.push([]);c.main[branch].push({node:to,type:'main',index:0})}
 function code(src,part,js,x,y){return add(src,part,'code',2,{mode:'runOnceForAllItems',jsCode:js},x,y)}
 function nodeRef(name){return '$('+JSON.stringify(name)+').first().json'}
 function branch(src,part,expr,x,y){return add(src,part,'if',2.2,{conditions:{options:{caseSensitive:true,leftValue:'',typeValidation:'strict',version:2},conditions:[{id:'00000000-0000-4000-8000-000000000001',leftValue:expr,rightValue:'',operator:{type:'boolean',operation:'true',singleValue:true}}],combinator:'and'},options:{}},x,y)}
 function output(src,part,x,y){
   return cfg.channel==='telegram'?add(src,part,'telegram',1.2,{resource:'message',operation:'sendMessage',chatId:'={{ $json.chatId }}',text:'={{ $json.message }}',additionalFields:{appendAttribution:false}},x,y):add(src,part,'respondToWebhook',1.4,{respondWith:'json',responseBody:'={{ { message:$json.message, ok:$json.ok } }}',options:{}},x,y);
 }
 function http(src,part,url,params,x,y,auth){
   if(auth==='environment'){if(![GEO,WEATHER].includes(url)||params.some(([k])=>k==='appid'))fail('Referência de ambiente OpenWeather inválida.');params=[...params,['appid',ENV_APPID]];}
   return add(src,part,'httpRequest',4.2,{method:'GET',url,sendQuery:true,queryParameters:{parameters:params.map(([name,value])=>({name,value}))},...(auth==='environment'?{authentication:'none'}:auth?{authentication:'genericCredentialType',genericAuthType:'httpQueryAuth'}:{}),options:{timeout:10000,redirect:{redirect:{followRedirects:false}},response:{response:{fullResponse:true,neverError:true,responseFormat:'json'}}}},x,y,{onError:'continueRegularOutput'});
 }
 const start=v.entry.id;
 const trigger=cfg.channel==='telegram'?add(start,'Receber Telegram','telegramTrigger',1.2,{updates:['message'],additionalFields:{}},0,0):add(start,'Webhook','webhook',2,{httpMethod:'POST',path:'ccs-project-'+chat.id,authentication:'headerAuth',responseMode:'responseNode',options:{}},0,0,{webhookId:'ccs-project-'+chat.id});
 const extract=cfg.channel==='telegram'?"String(row.message?.text??''),chatId=String(row.message?.chat?.id??'')":"String(row.body?.message??''),chatId=''";
 const first=code(start,'Interpretar entrada e comandos',matchedCommand.toString()+'\n'+routeMessage.toString()+'\nconst row=$input.first().json;const message='+extract+';const match=matchedCommand(message,'+JSON.stringify(v.routes)+');return [{json:{message,chatId,queryCommand:match?.label||null,route:match?.target||'+JSON.stringify(cfg.fallback)+'}}];',240,0);
 wire(trigger,first);
 const terminals={};
 const baseX=Math.max(720,480+v.routes.length*220);
 for(const [j,leaf] of v.leaves.entries()){
   const a=cfg.actions[leaf.id],s=leaf.id,y=(j-(v.leaves.length-1)/2)*540;
   if(a.kind==='reply'){
      const c=code(s,'Resposta', 'const r=$input.first().json;return [{json:{chatId:r.chatId,ok:true,message:'+JSON.stringify(leaf.text)+'}}];',baseX,y);
      const out=output(s,'Enviar resposta',baseX+240,y);wire(c,out);terminals[s]=c;
   }else if(a.kind==='get_json'){
      const h=http(s,'GET API',a.url,[[a.param,'={{ $json.queryCommand }}']],baseX,y,false);
      const c=code(s,'Transformar JSON',A.lookupResult.toString()+'\n'+substitute.toString()+'\nconst r=lookupResult($input.first().json,'+JSON.stringify(a.field)+');const original='+nodeRef(first)+';return [{json:{chatId:original.chatId,ok:r.ok,message:r.ok?substitute('+JSON.stringify(leaf.text)+',{value:r.message}):'+JSON.stringify(a.error)+'}}];',baseX+240,y);
      wire(h,c);wire(c,output(s,'Enviar resposta',baseX+480,y));terminals[s]=h;
   }else{
      const norm=code(s,'Normalizar cidade',A.norm.toString()+'\n'+A.normalizeCity.toString()+'\nconst r=$input.first().json;const c=normalizeCity(r.message,r.chatId);if(!c.valid)c.message='+JSON.stringify(a.invalid)+';return [{json:c}];',baseX,y);
      const valid=branch(s,'Cidade válida?','={{ $json.valid }}',baseX+240,y);
      const auth=a.authMode==='environment'?'environment':true;
      const geo=http(s,'Geocodificação',a.geoUrl,[['q','={{ $json.geoQuery }}'],['limit',String(a.params.geoLimit)]],baseX+480,y-120,auth);
      const locate=code(s,'Confirmar município e UF',A.norm.toString()+'\n'+A.locate.toString()+'\nconst c=locate('+nodeRef(norm)+',$input.first().json);if(!c.located)c.message='+JSON.stringify(a.notFound)+(a.authMode==='environment'?';if(!c.located&&Number($input.first().json.statusCode)!==404&&(Number($input.first().json.statusCode)!==200||!Array.isArray($input.first().json.body)))c.message='+JSON.stringify(a.error):'')+';return [{json:c}];',baseX+720,y-120);
      const found=branch(s,'Município confirmado?','={{ $json.located }}',baseX+960,y-120);
      // Try city name first; if mismatch/nonfatal error, retry exact verified coordinates.
      const named=http(s,'Clima por nome',a.weatherUrl,[['q','={{ $json.queue }}'],['units',a.params.units],['lang',a.params.lang]],baseX+1200,y-220,auth);
      const js=substitute.toString()+'\n'+weatherResult.toString()+'\nreturn [{json:weatherResult('+nodeRef(locate)+',$input.first().json,'+JSON.stringify(a)+','+JSON.stringify(leaf.text)+')}];';
      const formatted=code(s,'Transformar resposta de clima',js,baseX+1440,y-220);
      const ok=branch(s,'Temperatura válida?','={{ $json.ok }}',baseX+1680,y-220);
      const retry=branch(s,'Permite nova tentativa?','={{ ![401,403,429].includes($json.status) }}',baseX+1920,y-40);
      const coords=http(s,'Clima por coordenadas',a.weatherUrl,[['lat','={{ '+nodeRef(locate)+'.lat }}'],['lon','={{ '+nodeRef(locate)+'.lon }}'],['units',a.params.units],['lang',a.params.lang]],baseX+2160,y-40,auth);
      const format2=code(s,'Transformar coordenadas',js,baseX+2400,y-40);
      const out=output(s,'Enviar clima ou orientação',baseX+2700,y);
      wire(norm,valid);wire(valid,geo);wire(valid,out,1);wire(geo,locate);wire(locate,found);wire(found,named);wire(found,out,1);wire(named,formatted);wire(formatted,ok);wire(ok,out);wire(ok,retry,1);wire(retry,coords);wire(retry,out,1);wire(coords,format2);wire(format2,out);
      terminals[s]=norm;
   }
 }
 // One actual IF per declared menu option, with exact deterministic matching; no hidden template graph.
 let prev=first,port=0;
 for(const [i,r] of v.routes.entries()){
   const test=branch(start,'Comando '+(i+1)+' → '+r.target,'={{ $json.route === '+JSON.stringify(r.target)+' }}',480+i*220,i*100);
   wire(prev,test,port);wire(test,terminals[r.target]);prev=test;port=1;
 }
 wire(prev,terminals[cfg.fallback],port);
 // The native structural validator requires trigger first and enforces the tested 50-node cap.
 const workflow={name:chat.nome,nodes,connections,active:false,settings:{executionOrder:'v1'},pinData:{},tags:[]};
 A.validateWorkflow(workflow);if(X.audit(workflow).length)fail('Fluxo compilado contém possível segredo.');
 return {workflow,mapping,config:cfg};
}
function simulate(chat,config,input,fixture={}){
 const v=validate(chat,config),target=routeMessage(input,v.routes,v.config.fallback),leaf=v.leaves.find(n=>n.id===target),a=v.config.actions[target];
 if(a.kind==='reply')return {target,message:leaf.text,mode:'fixture'};
 if(a.kind==='get_json'){const r=A.lookupResult(fixture.http,a.field);return {target,message:r.ok?substitute(leaf.text,{value:r.message}):a.error,mode:'fixture'}}
 const c=A.normalizeCity(input,'fixture');
 if(!c.valid)return {target,message:a.invalid,mode:'fixture'};
 const city=A.locate(c,fixture.geo);if(!city.located)return {target,message:a.authMode==='environment'&&Number(fixture.geo?.statusCode)!==404&&(Number(fixture.geo?.statusCode)!==200||!Array.isArray(fixture.geo?.body))?a.error:a.notFound,mode:'fixture'};
 let r=weatherResult(city,fixture.weather,a,leaf.text);
 if(!r.ok&&![401,403,429].includes(r.status))r=weatherResult(city,fixture.coords,a,leaf.text);
 return {target,message:r.message,mode:'fixture'};
}
const api={validate,compile,simulate};if(typeof module!=='undefined')module.exports=api;else window.CCSProjectN8n=api;
})();
