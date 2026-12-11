'use strict';
const M=require('../studio/api_core.js'),X=require('../studio/interchange_core.js');
function tests(M,X){
 let n=0;const ok=(v,m)=>{if(!v)throw Error(m);n++},bad=(fn,m)=>{let threw=false;try{fn()}catch{threw=true}ok(threw,m)},copy=x=>JSON.parse(JSON.stringify(x));
 const rows=M.inventory(M.sample());ok(rows.length===2&&!rows[0].reasons.length&&rows[1].reasons.length,"inventory");const c=M.fromOperation(rows[0],"https://example.com","demo","status");ok(M.request(c,{id:"A1",loja:"São Paulo & filial"}).url==="https://example.com/produtos/A1?loja=S%C3%A3o%20Paulo%20%26%20filial","encoding");
 for(const x of [{},{id:"../x"},{id:"%2f"},{id:"a/b"},{id:"a?x"},{id:"https://evil.com"},{id:3},{id:"X",extra:"x"},{id:"X",loja:null}])bad(()=>M.request(c,x),"invalid input");
 for(const base of ["http://example.com","https://127.0.0.1","https://localhost","https://a.internal","https://user:pw@example.com","https://example.com:80","https://example.com?x=1","https://example.com/../x","https://a..com"])bad(()=>M.validate({...c,base}),"bad origin");
 for(const s of [401,404,429,500])ok(!M.result(c,{statusCode:s,body:{status:"ok"}}).ok,"http "+s);
 for(const body of [{},{status:null},{status:{}},{status:[]},{status:""},{status:"x".repeat(201)}])ok(!M.result(c,{statusCode:200,body}).ok,"body");
 for(const v of [0,false,"em estoque","$&","$`"])ok(M.result(c,{statusCode:200,body:{status:v}}).message==="Resultado: "+String(v),"primitive");
 ok(!M.result({...c,expected:"ok"},{statusCode:200,body:{status:"bad"}}).ok,"condition");ok(M.result({...c,expected:false},{statusCode:200,body:{status:false}}).ok,"boolean condition");
 const sec=M.sample();sec.security=[{key:[]}];bad(()=>M.fromOperation(M.inventory(sec)[0],"https://example.com","demo","status"),"auth");
 const ref=M.sample();ref.paths["/produtos/{id}"].get.parameters[0].schema={$ref:"#/components/schemas/Id"};ok(M.inventory(ref)[0].reasons.length>0,"ref");
 const v32=M.sample();v32.openapi="3.2.1";ok(M.inventory(v32)[0].reasons.length>0,"3.2 inventory");
 bad(()=>M.validate({...c,field:"constructor.name"}),"prototype");bad(()=>M.validate({...c,field:"access_token"}),"sensitive");bad(()=>M.validate({...c,params:[...c.params,{name:"api_key",where:"query",type:"string",required:false}]}),"sensitive param");
 const w=M.compile(c,X);ok(w.active===false&&w.nodes.length===6,"draft");ok(!w.nodes.some(x=>x.credentials),"no credentials");const prepare=new Function("$input",w.nodes[1].parameters.jsCode),extract=new Function("$input",w.nodes[4].parameters.jsCode);
 for(let i=0;i<1000;i++){const input={id:"P"+i,loja:"Filial "+(i%23)},response={statusCode:i%4?200:429,body:{status:i%3===0?0:i%3===1?false:"estoque "+i}};ok(prepare({first:()=>({json:{body:input}})})[0].json.url===M.request(c,input).url,"request parity");ok(JSON.stringify(extract({first:()=>({json:response})})[0].json)===JSON.stringify(M.result(c,response)),"result parity")}
 ok(!prepare({first:()=>({json:{body:{id:"../"}}})})[0].json.valid,"invalid generated");return n
}
console.log(tests(M,X)+' verificações de APIs aprovadas');

for(const x of [1,'',false,[]]){const d=M.sample();d.security=[x];if(!M.inventory(d)[0].reasons.length)throw Error('Segurança malformada aceita');}console.log('4 verificações adicionais de segurança aprovadas');
