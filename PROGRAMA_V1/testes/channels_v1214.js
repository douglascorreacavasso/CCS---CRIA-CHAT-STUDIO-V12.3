'use strict';
const D=require('../studio/dialogue_core.js'),C=require('../studio/channel_core.js');
function tests(D,C){
 let count=0;const ok=(v,m)=>{if(!v)throw Error(m);count++},bad=(f,m)=>{let thrown=false;try{f()}catch{thrown=true}ok(thrown,m)};const f=D.sample(),before=JSON.stringify(f);
 let g=C.edit(f,{type:"newBranch",id:"inicio",label:"Contato",text:"Contato fictício"},D).flow;ok(g.nodes.length===5,"new branch");ok(JSON.stringify(f)===before,"immutable");ok(D.turn(g,{state:"inicio",message:"3"}).message==="Contato fictício","navigation");
 g=C.edit(g,{type:"expand",id:"novo_1",label:"Continuar",text:"Fim"},D).flow;ok(g.nodes.length===6,"expand");ok(D.turn(g,{state:"novo_1",message:"1"}).ended,"expand turn");
 g=C.edit(g,{type:"move",id:"inicio",index:2,delta:-1},D).flow;ok(D.turn(g,{state:"inicio",message:"2"}).state==="novo_1","move");
 bad(()=>C.edit(g,{type:"remove",id:"inicio",index:1},D),"prune confirm");let r=C.edit(g,{type:"remove",id:"inicio",index:1,confirmPrune:true},D);ok(r.removed.length===2&&r.flow.nodes.length===4,"prune");
 bad(()=>C.edit(f,{type:"link",id:"inicio",label:"Horários",target:"equipe"},D),"duplicate");bad(()=>C.edit(f,{type:"choice",id:"inicio",index:0,label:"A",target:"unknown"},D),"missing");bad(()=>C.edit(f,{type:"text",id:"inicio",text:""},D),"empty");
 ok(C.graph(f,D).find(n=>n.id==="suporte").edges.some(e=>e.back),"back edge");
 const channels=["discord","slack","line","matrix"];
 for(const c of channels){
 let a=C.lab(D,f,500);const send=(n,u,msg,scope="demo")=>a.handle(c,C.fixture(c,String(n),String(u),msg),scope);
 ok(send(1,1,"/start")[0].response.state==="inicio",c+" start");ok(send(2,1,"2")[0].response.state==="suporte",c+" state");ok(send(2,1,"2").length===0,c+" duplicate");ok(send(3,2,"1")[0].response.state==="inicio",c+" isolation user");ok(send(4,1,"1","other")[0].response.state==="inicio",c+" isolation scope");ok(send(5,1,"humano")[0].response.ended,c+" end");ok(send(6,1,"1")[0].response.state==="inicio",c+" restart after end");a.reset();ok(a.stats().events===0,c+" reset");
 const p=C.fixture(c,"8","1","/start"),m=C.normalize(c,p,"scope")[0];ok(m&&m.channel===c&&!JSON.stringify(m).includes("SIMULACAO"),c+" normalized");ok(a.handle(c,p,"scope",m.user).length===0,c+" own user");
 for(let i=0;i<100;i++){
 let b=C.lab(D,f);const uid=String(i+10),scope="s"+i,steps=["/start",i%2?"1":"2",i%2?"reinicio":"voltar","2","humano"];let expected=null;
 for(let j=0;j<steps.length;j++){const result=D.turn(f,{state:expected,message:steps[j]});expected=result.state;const z=b.handle(c,C.fixture(c,String(j+100),uid,steps[j]),scope);ok(z.length===1&&JSON.stringify(z[0].response)===JSON.stringify(result),c+" parity "+i+"/"+j)}
 }
 }
 let p=C.fixture("discord");p.member.user.bot=true;ok(C.normalize("discord",p,"s").length===0,"discord bot");p=C.fixture("slack");p.event.bot_id="B1";ok(C.normalize("slack",p,"s").length===0,"slack bot");p=C.fixture("slack");p.event.channel_type="channel";ok(C.normalize("slack",p,"s").length===0,"slack public");p=C.fixture("line");p.events[0].mode="standby";ok(C.normalize("line",p,"s").length===0,"line standby");p=C.fixture("line");p.events[0].source.type="group";ok(C.normalize("line",p,"s").length===0,"line group");p=C.fixture("matrix");p.type="m.room.encrypted";ok(C.normalize("matrix",p,"s").length===0,"matrix encrypted");
 const l=C.lab(D,f,1);l.handle("slack",C.fixture("slack","1"),"s");bad(()=>l.handle("slack",C.fixture("slack","2"),"s"),"capacity");ok(l.stats().events===1,"no evict");return count
}
console.log(tests(D,C)+' verificações de edição e canais aprovadas');
