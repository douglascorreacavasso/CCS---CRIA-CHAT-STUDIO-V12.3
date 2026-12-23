"use strict";
// All data are synthetic and intentionally do not represent today's weather.
const geo=(name,state,lat,lon,country="BR",extra={})=>({name,state,lat,lon,country,...extra});
const weather=(lat,lon,temp,country="BR")=>({statusCode:200,body:{cod:200,coord:{lat,lon},main:{temp},sys:{country}}});
const okGeo=(...body)=>({statusCode:200,body});
const BH=geo("Belo Horizonte","Minas Gerais",-19.9167,-43.9345);
const SP=geo("São Paulo","São Paulo",-23.5505,-46.6333);
const CUR=geo("Curitiba","Paraná",-25.4284,-49.2733);
const SAME1=geo("Santa Helena","Paraná",-24.86,-54.3);
const SAME2=geo("Santa Helena","Maranhão",-2.24,-45.3);
const expected=(city,uf,temp)=>"🌤️ A temperatura em "+city+" ("+uf+") é de "+temp+"°C.";
module.exports=[
 {name:"BH + espaços/minúsculas",text:"  BELO  horizonte , mg , br ",geo:okGeo(BH),q:weather(BH.lat,BH.lon,24.6),want:expected("Belo Horizonte","MG",25),route:"q"},
 {name:"São Paulo + acentos",text:"São Paulo,SP,BR",geo:okGeo(SP),q:weather(SP.lat,SP.lon,30.48),want:expected("São Paulo","SP",30),route:"q"},
 {name:"Curitiba + UF por extenso",text:"Curitiba, Paraná, BR",geo:okGeo(CUR),q:weather(CUR.lat,CUR.lon,15.51),want:expected("Curitiba","PR",16),route:"q"},
 {name:"homônimo UF distinto (não chama q weather)",text:"Santa Helena,MA,BR",geo:okGeo(SAME1,SAME2),coords:weather(SAME2.lat,SAME2.lon,29),want:expected("Santa Helena","MA",29),route:"coords"},
 {name:"q retorna local incorreto, fallback seguro",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:weather(SP.lat,SP.lon,30),coords:weather(CUR.lat,CUR.lon,16),want:expected("Curitiba","PR",16),route:"q,coords"},
 {name:"q 404, fallback coordenadas",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:{statusCode:404,body:{cod:404}},coords:weather(CUR.lat,CUR.lon,16),want:expected("Curitiba","PR",16),route:"q,coords"},
 {name:"cidade inexistente",text:"Cidade Imaginária,SP,BR",geo:okGeo(),want:"NOT_FOUND",route:"none"},
 {name:"UF de outro município",text:"Curitiba,SP,BR",geo:okGeo(CUR),want:"NOT_FOUND",route:"none"},
 {name:"duas localizações no mesmo estado",text:"Santa Helena,PR,BR",geo:okGeo(SAME1,geo("Santa Helena","PR",-22.0,-52.0)),want:"AMBIGUOUS",route:"none"},
 {name:"formato inválido",text:"Curitiba",want:"NOT_FOUND",route:"none"},
 {name:"país inválido",text:"Curitiba,PR,US",want:"NOT_FOUND",route:"none"},
 {name:"mensagem não textual",text:null,want:"NOT_FOUND",route:"none"},
 {name:"entrada com URL ou query injetada",text:"Curitiba&appid=123,PR,BR",want:"NOT_FOUND",route:"none"},
 {name:"geocode 401",text:"Curitiba,PR,BR",geo:{statusCode:401,body:{message:"informação interna não deve aparecer"}},want:"❌ Serviço de clima indisponível por configuração. Tente novamente mais tarde.",route:"none"},
 {name:"weather 429",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:{statusCode:429,body:{message:"detalhes internos"}},want:"⏳ Limite de consultas do clima atingido. Tente novamente daqui a alguns minutos.",route:"q"},
 {name:"weather timeout",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:{error:"fixture timeout URL may be sensitive"},want:"❌ Não consegui consultar o clima agora. Tente novamente em instantes.",route:"q"},
 {name:"weather JSON inválido e fallback inválido",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:{statusCode:200,body:{cod:200}},coords:{statusCode:200,body:{cod:200}},want:"❌ Não consegui consultar o clima agora. Tente novamente em instantes.",route:"q,coords"},
 {name:"geocode HTTP 200 corpo inválido",text:"Curitiba,PR,BR",geo:{statusCode:200,body:{unexpected:true}},want:"❌ Não consegui consultar o clima agora. Tente novamente em instantes.",route:"none"},
 {name:"geocode sem estado não adivinha",text:"Curitiba,PR,BR",geo:okGeo({...CUR,state:undefined}),want:"NOT_FOUND",route:"none"},
 {name:"temperatura zero válido",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:weather(CUR.lat,CUR.lon,0),want:expected("Curitiba","PR",0),route:"q"},
 {name:"temperatura negativa",text:"Curitiba,PR,BR",geo:okGeo(CUR),q:weather(CUR.lat,CUR.lon,-3.6),want:expected("Curitiba","PR",-4),route:"q"}
];
