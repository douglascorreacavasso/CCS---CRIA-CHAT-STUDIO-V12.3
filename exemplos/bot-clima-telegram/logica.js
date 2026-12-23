"use strict";
// Deterministic business logic, copied verbatim into the n8n Code nodes.
// No network/filesystem/external imports. Input values never become code.
const STATES = {
 AC:["Acre"],AL:["Alagoas"],AP:["Amapá"],AM:["Amazonas"],BA:["Bahia"],CE:["Ceará"],DF:["Distrito Federal","Federal District"],ES:["Espírito Santo"],GO:["Goiás"],MA:["Maranhão"],MT:["Mato Grosso"],MS:["Mato Grosso do Sul"],MG:["Minas Gerais"],PA:["Pará"],PB:["Paraíba"],PR:["Paraná"],PE:["Pernambuco"],PI:["Piauí"],RJ:["Rio de Janeiro"],RN:["Rio Grande do Norte"],RS:["Rio Grande do Sul"],RO:["Rondônia"],RR:["Roraima"],SC:["Santa Catarina"],SP:["São Paulo"],SE:["Sergipe"],TO:["Tocantins"]
};
const NOT_FOUND = "❌ Cidade não encontrada. Use o formato Cidade,UF,BR (ex.: São Paulo,SP,BR).";
const AMBIGUOUS = "❌ Localização ambígua. Confira o município e use o formato Cidade,UF,BR (ex.: São Paulo,SP,BR).";
function fold(v){return typeof v==="string"?v.normalize("NFD").replace(/[\u0300-\u036f]/g,"").trim().replace(/\s+/g," ").toLowerCase():"";}
function stateCode(v){const key=fold(v).replace(/^br-/,"").toUpperCase();if(Object.hasOwn(STATES,key))return key;for(const [uf,names] of Object.entries(STATES))if(names.some(n=>fold(n)===fold(v)))return uf;return null;}
function normalizeInput(input){
 const raw=typeof input?.queue==="string"?input.queue.trim():"";
 const chat_id=String(input?.chat_id??"");
 const chat_ok=/^-?[1-9]\d{0,15}$/.test(chat_id);
 const parts=raw.split(",").map(v=>v.trim().replace(/\s+/g," "));
 const city=parts[0]||"",uf=stateCode(parts[1]),country=parts.length===2?"BR":String(parts[2]||"").toUpperCase();
 const cityValid=city.length>=2&&city.length<=100&&/^[\p{L}\p{N}][\p{L}\p{N} .'-]*$/u.test(city);
 const input_ok=chat_ok&&raw.length<=180&&(parts.length===2||parts.length===3)&&cityValid&&!!uf&&country==="BR";
 if(!input_ok)return {chat_id,chat_ok,input_ok:false,queue:"",message:NOT_FOUND};
 return {chat_id,chat_ok,input_ok:true,queue:fold(city)+",BR",queueCompleta:fold(city)+","+uf+",BR",city,uf,country};
}
function httpStatus(response){const n=Number(response?.statusCode??response?.status??0);return Number.isInteger(n)?n:0;}
function serviceMessage(status){
 if(status===401||status===403)return "❌ Serviço de clima indisponível por configuração. Tente novamente mais tarde.";
 if(status===429)return "⏳ Limite de consultas do clima atingido. Tente novamente daqui a alguns minutos.";
 if(status===404)return NOT_FOUND;
 return "❌ Não consegui consultar o clima agora. Tente novamente em instantes.";
}
function distanceKm(a,b){
 const r=Math.PI/180,lat1=a.lat*r,lat2=b.lat*r,dLat=(b.lat-a.lat)*r,dLon=(b.lon-a.lon)*r;
 const h=Math.sin(dLat/2)**2+Math.cos(lat1)*Math.cos(lat2)*Math.sin(dLon/2)**2;
 return 6371*2*Math.asin(Math.sqrt(Math.min(1,h)));
}
function selectGeo(response,input){
 const failure=(message)=>({chat_id:input.chat_id,geo_ok:false,message});
 const status=httpStatus(response);if(status!==200)return failure(serviceMessage(status));
 const data=response.body;if(!Array.isArray(data))return failure(serviceMessage(0));
 const exact=data.filter(r=>r&&r.country==="BR"&&[r.name,r.local_names?.pt,r.local_names?.pt_br,r.local_names?.ascii].some(n=>fold(n)===fold(input.city)));
 const hits=exact.filter(r=>stateCode(r.state)===input.uf&&typeof r.lat==="number"&&typeof r.lon==="number"&&Number.isFinite(r.lat)&&Number.isFinite(r.lon)&&r.lat>=-34&&r.lat<=6&&r.lon>=-74&&r.lon<=-28);
 if(!hits.length)return failure(NOT_FOUND);
 const first=hits[0];if(hits.some(h=>distanceKm(first,h)>2))return failure(AMBIGUOUS);
 const cityName=[first.local_names?.pt,first.local_names?.pt_br,first.name,input.city].find(n=>fold(n)===fold(input.city)&&typeof n==="string"&&n.length<=100&&/^[\p{L}\p{N}][\p{L}\p{N} .'-]*$/u.test(n))||input.city;
 // A q-based current-weather lookup is permitted only for unambiguous name candidates;
 // its coordinates are verified again and location mismatch falls back to lat/lon.
 const use_q=exact.length===1&&data.length<5;
 return {chat_id:input.chat_id,geo_ok:true,queue:input.queue,queueCompleta:input.queueCompleta,city:cityName,uf:input.uf,lat:first.lat,lon:first.lon,use_q};
}
function weatherResult(response,geo,mode){
 const status=httpStatus(response),body=response?.body;
 const failure=(message,needs_coords=false)=>({chat_id:geo.chat_id,ok:false,needs_coords,message});
 if(status!==200){
  if(mode==="q"&&status===404)return failure(NOT_FOUND,true);
  return failure(serviceMessage(status));
 }
 const cod=Number(body?.cod);
 const temp=body?.main?.temp;
 const coord=body?.coord;
 const valid=cod===200&&typeof temp==="number"&&Number.isFinite(temp)&&temp>=-100&&temp<=100&&body?.sys?.country==="BR"&&typeof coord?.lat==="number"&&typeof coord?.lon==="number"&&Number.isFinite(coord.lat)&&Number.isFinite(coord.lon)&&distanceKm(coord,geo)<=5;
 if(!valid)return failure(serviceMessage(0),mode==="q");
 let rounded=Math.round(temp);if(Object.is(rounded,-0))rounded=0;
 return {chat_id:geo.chat_id,ok:true,needs_coords:false,message:"🌤️ A temperatura em "+geo.city+" ("+geo.uf+") é de "+rounded+"°C."};
}
module.exports={STATES,NOT_FOUND,AMBIGUOUS,fold,stateCode,normalizeInput,httpStatus,serviceMessage,distanceKm,selectGeo,weatherResult};
