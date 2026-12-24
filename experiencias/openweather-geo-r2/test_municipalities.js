'use strict';
const assert=require('assert'),{execFileSync}=require('child_process'),Module=require('module'),path=require('path');
const core=path.resolve(__dirname,'../../PROGRAMA_V1/studio/project_n8n_core.js');
const P=require(core);const A=require(path.join(path.dirname(core),'automation_core.js'));
const checks=[];const ck=(v,m)=>{assert(v,m);checks.push(m)};
const error='⚠️ Serviço de clima indisponível.';
const missing='❌ Cidade não encontrada. Use o formato Cidade,UF,BR (ex.: São Paulo,SP,BR).';
const leaf=(id,text)=>({id,type:'end',text,options:[]});
const chat={id:'geo-fixture',nome:'Clima municipal fixture',flow_v10:{start:'inicio',nodes:[{id:'inicio',type:'menu',text:'Olá',options:[{label:'/start',target:'bem_vindo'},{label:'Cidade,UF,BR',target:'clima'}]},leaf('bem_vindo','Olá'),leaf('clima','Agora em {city}/{uf}: {temp} {unit}.')]}};
const strict={version:1,channel:'telegram',fallback:'clima',actions:{clima:{kind:'weather',method:'GET',geoUrl:'https://api.openweathermap.org/geo/1.0/direct',weatherUrl:'https://api.openweathermap.org/data/2.5/weather',params:{units:'metric',lang:'pt_br',geoLimit:5},decimals:0,invalid:missing,notFound:missing,error,authMode:'environment'}}};
const ranked=structuredClone(strict);ranked.actions.clima.geoMode='municipality_ranked';
const bh=[
 {name:'Belo Horizonte',state:'Minas Gerais',country:'BR',lat:-19.9227318,lon:-43.9450948,local_names:{pt:'Belo Horizonte'}},
 {name:'Belo Horizonte',state:'Rio Grande do Norte',country:'BR',lat:-5.66925825,lon:-35.90163},
 {name:'Belo Horizonte',state:'Rio de Janeiro',country:'BR',lat:-22.4916089,lon:-44.12068},
 {name:'Belo Horizonte',state:'São Paulo',country:'BR',lat:-22.5793011,lon:-46.69396},
 {name:'Belo Horizonte',state:'Minas Gerais',country:'BR',lat:-17.378381,lon:-44.9682433}
];
const geo=rows=>({statusCode:200,body:rows});
const weather=(c,temp)=>({statusCode:200,body:{cod:200,sys:{country:'BR'},coord:{lat:c.lat,lon:c.lon},main:{temp}}});
const wf=P.compile(chat,ranked).workflow;
const locate=wf.nodes.find(n=>n.name.endsWith('Confirmar município e UF'));
const normalize=wf.nodes.find(n=>n.name.endsWith('Normalizar cidade'));
const format=wf.nodes.find(n=>n.name.endsWith('Transformar resposta de clima'));
const run=(node,input,refs)=>new Function('$input','$',node.parameters.jsCode)({first:()=>({json:input})},()=>({first:()=>({json:refs})}))[0].json;
const nrm=run(normalize,{message:' Belo Horizonte , MG , BR ',chatId:'fixture'});
const selected=run(locate,geo(bh),nrm);
ck(nrm.queue==='belo horizonte,MG,BR','normalization of queue in generated Code node');
ck(selected.located&&selected.lat===bh[0].lat&&selected.lon===bh[0].lon,'BH real public geocoding fixture chooses first valid MG candidate');
ck(P.simulate(chat,strict,'Belo Horizonte,MG,BR',{geo:geo(bh),weather:weather(bh[0],24.6)}).message===missing,'unchanged strict default rejects multiple coordinates');
const realfixture={geo:geo(bh),weather:weather(bh[4],99),coords:weather(bh[0],24.6)};
const sim=P.simulate(chat,ranked,'Belo Horizonte,MG,BR',realfixture);
ck(sim.message==='Agora em Belo Horizonte/MG: 25 °C.','BH named result at other MG point rejected; coordinates fallback correctly simulated');
ck(run(format,realfixture.weather,selected).ok===false,'actual exported Code node rejects weather from wrong coordinates');
ck(run(format,realfixture.coords,selected).message===sim.message,'same generated Code result as CCS simulation');
ck(P.simulate(chat,ranked,'Belo Horizonte,MG,BR',{geo:{statusCode:429,body:{}},weather:weather(bh[0],24.6)}).message===error,'rate limit geocode fails service error');
ck(P.simulate(chat,ranked,'Belo Horizonte,MG,BR',{geo:geo(bh),weather:{statusCode:429,body:{}},coords:realfixture.coords}).message===error,'rate limit weather never fallback');
ck(run(locate,geo([bh[1],bh[2],bh[3],bh[0],bh[4]]),nrm).lat===bh[0].lat,'wrong states ignored even before desired candidate');
ck(run(locate,geo([{...bh[0],country:'US'},bh[4]]),nrm).lat===bh[4].lat,'foreign country cannot outrank correct BR');
ck(run(locate,geo([{...bh[0],lat:999},bh[4]]),nrm).lat===bh[4].lat,'invalid latitude rejected');
ck(!run(locate,geo([bh[1],bh[2],bh[3]]),nrm).located,'no exact UF fails closed');
ck(!run(locate,geo([{...bh[0],name:'Belo Horizontezinho',local_names:{pt:'Outro'}}]),nrm).located,'partial foreign name rejected');
const unknown={name:'Cidade Imaginária',state:'São Paulo',country:'BR',lat:-23,lon:-46};
ck(P.simulate(chat,ranked,'Cidade Imaginária,SP,BR',{geo:geo([unknown]),weather:weather(unknown,24)}).message===missing,'unknown official municipality rejected even when geocoder echoes locality');
ck(P.simulate(chat,ranked,'Belo Horizonte,RN,BR',{geo:geo([bh[1]]),weather:weather(bh[1],24)}).message===missing,'nonmunicipal namesake rejected by official UF list');
ck(!run(locate,geo([...bh,bh[0]]),nrm).located,'provider result above documented five-row limit rejected');
ck(P.simulate(chat,ranked,'Curitiba,ZZ,BR',{geo:geo(bh)}).message===missing,'invalid UF remains denied');
for(const [name,state,uf,lat,lon,temp,expect] of [
 ['Curitiba','Paraná','PR',-25.43,-49.27,20.4,'20 °C'],['São Paulo','São Paulo','SP',-23.55,-46.63,25.6,'26 °C'],['Brasília','Distrito Federal','DF',-15.79,-47.88,28.6,'29 °C']]){
 const c={name,state,country:'BR',lat,lon};ck(P.simulate(chat,ranked,name+','+uf+',BR',{geo:geo([c]),weather:weather(c,temp)}).message.endsWith(expect+'.'), name+' official municipality + rounded fixture');
}
ck(wf.nodes.filter(n=>n.type==='n8n-nodes-base.httpRequest').every(n=>n.parameters.authentication==='none'&&n.parameters.queryParameters.parameters.some(q=>q.name==='appid'&&q.value==='={{ $env.OPENWEATHER_API_KEY }}')),'all OpenWeather HTTP nodes preserve env authentication');
ck(wf.active===false&&!wf.nodes.some(n=>n.credentials),'draft portable and inactive');
const named=wf.nodes.find(n=>n.name.endsWith('Clima por nome'));
ck(named.parameters.queryParameters.parameters.some(q=>q.name==='q'&&q.value==='={{ $json.queue }}'),'academic query queue preserved');
for(const bad of [null,'random','arbitrary']){
 const x=structuredClone(ranked);x.actions.clima.geoMode=bad;assert.throws(()=>P.compile(chat,x))
}ck(true,'arbitrary geo modes rejected');
const badlimit=structuredClone(ranked);badlimit.actions.clima.params.geoLimit=2;assert.throws(()=>P.compile(chat,badlimit));ck(true,'ranked mode enforces provider maximum five');
const exstrict=structuredClone(strict);exstrict.actions.clima.geoMode='strict';ck(JSON.stringify(P.compile(chat,exstrict))===JSON.stringify(P.compile(chat,strict)),'explicit strict normalizes to legacy no-field default');
// Compare with prior R1 source without creating an intermediate source file.
const r1=execFileSync('git',['show','d8b66d2ce6005b3c47e4c80bb573100eb6649bc6:PROGRAMA_V1/studio/project_n8n_core.js'],{cwd:path.resolve(__dirname,'../..'),encoding:'utf8'});
const mod=new Module(core,module);mod.filename=core;mod.paths=module.paths;mod._compile(r1,core);
ck(JSON.stringify(mod.exports.compile(chat,strict))===JSON.stringify(P.compile(chat,strict)),'R1 strict environment graph byte identical');
const vault=structuredClone(strict);delete vault.actions.clima.authMode;
ck(JSON.stringify(mod.exports.compile(chat,vault))===JSON.stringify(P.compile(chat,vault)),'R1 strict vault graph byte identical');
const result={passed:checks.length,checks,scope:'Node compiler, actual generated Code nodes with synthetic weather and exact public provider geocode fixture; no live calls',workflow_bytes:Buffer.byteLength(JSON.stringify(wf)),bh_selected:{lat:selected.lat,lon:selected.lon},mode:'municipality_ranked'};
console.log(JSON.stringify(result,null,2));
