(()=>{'use strict';
function edit(f,op,D){
 D.validate(f);const g=JSON.parse(JSON.stringify(f));const find=id=>{const n=g.nodes.find(n=>n.id===id);if(!n)throw Error("Nó inexistente.");return n};
 const fresh=()=>{for(let i=1;i<=101;i++){const id="novo_"+i;if(!g.nodes.some(n=>n.id===id))return id}throw Error("Limite de nós.")};
 const menu=id=>{const n=find(id);if(n.kind!=="menu")throw Error("Selecione um menu.");return n};
 const index=(n,i)=>{if(!Number.isInteger(i)||i<0||i>=n.choices.length)throw Error("Opção inexistente.");return i};
 const prune=()=>{const seen=new Set(),todo=[g.entry];while(todo.length){const id=todo.pop();if(seen.has(id))continue;seen.add(id);for(const c of find(id).choices||[])todo.push(c.target)}return g.nodes.filter(n=>!seen.has(n.id)).map(n=>n.id)};
 if(op.type==="text")find(op.id).text=op.text;
 else if(op.type==="title")g.title=op.text;
 else if(op.type==="newBranch"){const n=menu(op.id),id=fresh();g.nodes.push({id,kind:"end",text:op.text});n.choices.push({label:op.label,aliases:op.aliases||[],target:id})}
 else if(op.type==="expand"){const n=find(op.id);if(n.kind!=="end")throw Error("Selecione uma resposta final.");const id=fresh();g.nodes.push({id,kind:"end",text:op.text});n.kind="menu";n.choices=[{label:op.label,aliases:op.aliases||[],target:id}]}
 else if(op.type==="choice"){const n=menu(op.id),i=index(n,op.index);find(op.target);n.choices[i]={label:op.label,aliases:op.aliases||[],target:op.target}}
 else if(op.type==="link"){const n=menu(op.id);find(op.target);n.choices.push({label:op.label,aliases:op.aliases||[],target:op.target})}
 else if(op.type==="remove"){const n=menu(op.id);n.choices.splice(index(n,op.index),1)}
 else if(op.type==="move"){const n=menu(op.id),i=index(n,op.index),j=index(n,i+op.delta);if(![-1,1].includes(op.delta))throw Error("Direção inválida.");[n.choices[i],n.choices[j]]=[n.choices[j],n.choices[i]]}
 else throw Error("Operação não reconhecida.");
 const dropped=prune();if(dropped.length){if(!op.confirmPrune)throw Error("A alteração deixaria nós desconectados: "+dropped.join(", ")+". Confirme a remoção destes nós.");g.nodes=g.nodes.filter(n=>!dropped.includes(n.id))}
 D.validate(g);return {flow:g,removed:dropped}
}

function graph(f,D){D.validate(f);const levels=new Map([[f.entry,0]]),queue=[f.entry];for(let i=0;i<queue.length;i++){const n=f.nodes.find(n=>n.id===queue[i]);for(const c of n.choices||[])if(!levels.has(c.target)){levels.set(c.target,levels.get(n.id)+1);queue.push(c.target)}}return [...levels.entries()].map(([id,level])=>({id,level,kind:f.nodes.find(n=>n.id===id).kind,edges:(f.nodes.find(n=>n.id===id).choices||[]).map((c,i)=>({label:(i+1)+". "+c.label,target:c.target,back:levels.get(c.target)<=level}))}))}

function normalize(channel,payload,scope){
 const p=payload,none=()=>null, id=v=>typeof v==="string"&&v.length>0&&v.length<=250&&!/[\u0000-\u001f\u007f]/.test(v), text=v=>typeof v==="string"&&v.trim()&&v.length<=500;
 if(!id(scope))throw Error("Informe o identificador da instalação de teste.");
 function msg(event,conversation,user,message,route){if(![event,conversation,user].every(id)||!text(message))return null;return {channel,scope,event,conversation,user,message,route}}
 if(!p||typeof p!=="object")return [];
 if(channel==="discord"){
 if(p.type!==2||p.data?.name!=="ccs"||p.member?.user?.bot||p.user?.bot)return [];
 const opts=p.data.options;if(!Array.isArray(opts)||opts.length!==1||opts[0]?.name!=="mensagem"||opts[0]?.type!==3)return [];
 const user=p.member?.user?.id||p.user?.id,ch=p.channel_id||p.channel?.id;
 const m=msg(p.id,JSON.stringify([p.guild_id||"dm",ch]),user,opts[0].value,{kind:"interaction",channel:ch});return m&&id(ch)?[m]:[];
 }
 if(channel==="slack"){
 const e=p.event;if(p.type!=="event_callback"||e?.type!=="message"||e.subtype||e.bot_id||e.bot_profile||e.channel_type!=="im"||!id(p.team_id)||!id(e.channel))return [];
 const m=msg(p.event_id,JSON.stringify([p.team_id,e.channel,e.thread_ts||""]),e.user,e.text,{channel:e.channel,...(id(e.thread_ts)?{thread_ts:e.thread_ts}:{})});return m?[m]:[];
 }
 if(channel==="line"){
 if(!Array.isArray(p.events)||p.events.length>100)return [];
 return p.events.flatMap(e=>{if(e?.type!=="message"||e.mode==="standby"||e.message?.type!=="text"||e.source?.type!=="user"||!id(e.replyToken))return [];const m=msg(e.webhookEventId,e.source.userId,e.source.userId,e.message.text,{kind:"reply"});return m?[m]:[]});
 }
 if(channel==="matrix"){
 if(p.type!=="m.room.message"||p.content?.msgtype!=="m.text"||p.unsigned?.redacted_because||p.content?.["m.relates_to"]?.rel_type||!id(p.room_id)||!id(p.sender)||!id(p.event_id))return [];
 const m=msg(p.event_id,p.room_id,p.sender,p.content.body,{room:p.room_id});return m?[m]:[];
 }
 throw Error("Canal desconhecido.")
}

function preview(m,result){
 const t=result.message;if(typeof t!=="string"||!t)throw Error("Resposta inválida.");
 if(m.channel==="discord"){if(t.length>2000)throw Error("Resposta excede limite conservador Discord.");return {type:4,data:{content:t,flags:64,allowed_mentions:{parse:[]}}}}
 if(m.channel==="slack"){if(t.length>4000)throw Error("Resposta excede limite conservador Slack.");return {channel:m.route.channel,text:t,mrkdwn:false,parse:"none",unfurl_links:false,unfurl_media:false,...(m.route.thread_ts?{thread_ts:m.route.thread_ts}:{})}}
 if(m.channel==="line"){if(t.length>5000)throw Error("Resposta excede limite LINE.");return {replyToken:"<obtido do evento autenticado; não armazenar>",messages:[{type:"text",text:t}]}}
 if(m.channel==="matrix")return {method:"PUT",path:"/_matrix/client/v3/rooms/"+encodeURIComponent(m.route.room)+"/send/m.room.message/<txnId>",body:{msgtype:"m.text",body:t}};
 throw Error("Canal desconhecido.")
}

function fixture(channel,seq="1",user="1",message="/start"){
 if(channel==="discord")return {type:2,id:"100"+seq,application_id:"123",guild_id:"1234",channel_id:"2345",member:{user:{id:"10"+user,bot:false}},data:{name:"ccs",options:[{name:"mensagem",type:3,value:message}]}};
 if(channel==="slack")return {type:"event_callback",team_id:"TDEMO",event_id:"Ev"+seq,event:{type:"message",channel_type:"im",channel:"D"+user,user:"U"+user,text:message}};
 if(channel==="line")return {events:[{type:"message",mode:"active",webhookEventId:"E"+seq,replyToken:"SIMULACAO",source:{type:"user",userId:"U"+user},message:{type:"text",text:message}}]};
 if(channel==="matrix")return {type:"m.room.message",room_id:"!demo:example.invalid",event_id:"$"+seq,sender:"@u"+user+":example.invalid",content:{msgtype:"m.text",body:message}};
 throw Error("Canal desconhecido.")
}

function lab(D,f,limit=500){
 D.validate(f);if(!Number.isInteger(limit)||limit<1||limit>5000)throw Error("Limite inválido.");const snapshot=JSON.parse(JSON.stringify(f)),sessions=new Map(),seen=new Set();
 return {handle(channel,payload,scope="demo",ownUser=""){const out=[];for(const m of normalize(channel,payload,scope)){if(ownUser&&m.user===ownUser)continue;const event=JSON.stringify([m.channel,m.scope,m.event]);if(seen.has(event))continue;const key=JSON.stringify([m.channel,m.scope,m.conversation,m.user]);const r=D.turn(snapshot,{state:sessions.get(key)||null,message:m.message});const body=preview(m,r);if(seen.size>=limit||(!sessions.has(key)&&sessions.size>=limit))throw Error("Bancada cheia; reinicie a simulação.");seen.add(event);if(r.ended)sessions.delete(key);else sessions.set(key,r.state);out.push({response:r,preview:body})}return out},reset(){sessions.clear();seen.clear()},stats(){return {sessions:sessions.size,events:seen.size}}}
}
const api={edit,graph,normalize,preview,fixture,lab};if(typeof module!=='undefined')module.exports=api;else window.CCSChannelLab=api;})();
