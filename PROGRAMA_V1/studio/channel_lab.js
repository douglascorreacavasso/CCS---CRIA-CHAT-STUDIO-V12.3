'use strict';
function renderVisual24(parent,source,reset){
 const D=window.CCSDialogo,C=window.CCSChannelLab,X=window.CCSIntercambio;
 const root=el('article',undefined,parent);el('h3','Editor visual por cartões',root);el('p','Carregue o JSON atual. Edite os cartões; as operações válidas atualizam o JSON sem tocar no cliente original. Não é o editor geral do CCS.',root);
 const controls=el('div',undefined,root);controls.className='row';const cards=el('div',undefined,root);let draft=null,stamp=null,history=[],future=[];
 function ready(){if(!draft||stamp!==source.value)throw Error('Carregue novamente o JSON atual.');return draft}
 function sync(){source.value=JSON.stringify(draft,null,2);stamp=source.value;reset();draw()}
 function apply(op){const prior=ready();const r=C.edit(prior,op,D);if(X.audit(r.flow).length)throw Error('Revise possíveis segredos.');history.push(prior);if(history.length>50)history.shift();future=[];draft=r.flow;sync()}
 btn('Carregar no editor',()=>{draft=D.validate(X.parse(source.value));if(X.audit(draft).length){draft=null;throw Error('Revise possíveis segredos.')}stamp=source.value;history=[];future=[];draw()},controls);
 btn('Desfazer edição',()=>{ready();if(history.length){future.push(draft);draft=history.pop();sync()}},controls);
 btn('Refazer edição',()=>{ready();if(future.length){history.push(draft);draft=future.pop();sync()}},controls);
 const alias=v=>v.split(',').map(x=>x.trim()).filter(Boolean);
 function draw(){cards.replaceChildren();if(!draft)return;const title=field('Título do fluxo',draft.title,'input',cards);btn('Salvar título',()=>apply({type:'title',text:title.value}),cards);
 for(const item of C.graph(draft,D)){const n=draft.nodes.find(v=>v.id===item.id),card=el('article',undefined,cards);el('h4',(n.id===draft.entry?'Entrada · ':'')+'Nível '+item.level+' · '+n.id+' · '+(n.kind==='menu'?'Menu':'Final'),card);
 const t=field('Mensagem de '+n.id,n.text,'textarea',card);btn('Salvar mensagem',()=>apply({type:'text',id:n.id,text:t.value}),card);
 for(const [i,c] of (n.choices||[]).entries()){const row=el('fieldset',undefined,card);el('legend','Opção '+(i+1)+(item.edges[i].back?' · retorna a nível anterior':''),row);const label=field('Rótulo',c.label,'input',row),aliases=field('Alternativas separadas por vírgula',c.aliases.join(', '),'input',row),target=select('Destino',draft.nodes.map(v=>[v.id,v.id+' · '+v.text.slice(0,45)]),row);target.value=c.target;
 const prune=el('label',undefined,row),cb=el('input',undefined,prune);cb.type='checkbox';el('span','Autorizo remover nós que ficarem desconectados.',prune);
 btn('Salvar opção',()=>apply({type:'choice',id:n.id,index:i,label:label.value,aliases:alias(aliases.value),target:target.value,confirmPrune:cb.checked}),row);
 if(i>0)btn('Subir',()=>apply({type:'move',id:n.id,index:i,delta:-1}),row);if(i<n.choices.length-1)btn('Descer',()=>apply({type:'move',id:n.id,index:i,delta:1}),row);if(n.choices.length>1)btn('Remover opção',()=>apply({type:'remove',id:n.id,index:i,confirmPrune:cb.checked}),row)}
 const label=field('Rótulo da nova opção','','input',card),response=field('Texto do novo nó final','','textarea',card);btn(n.kind==='menu'?'Adicionar ramificação':'Transformar em menu',()=>apply({type:n.kind==='menu'?'newBranch':'expand',id:n.id,label:label.value,text:response.value}),card);
 if(n.kind==='menu'){const existing=select('Conectar a nó existente',draft.nodes.map(v=>[v.id,v.id]),card);btn('Adicionar conexão existente',()=>apply({type:'link',id:n.id,label:label.value,target:existing.value}),card)}
 }}
}
function renderChannel24(parent=panel){
 const D=window.CCSDialogo,C=window.CCSChannelLab,X=window.CCSIntercambio;
 const root=el('article',undefined,parent);el('h2','Laboratório multicanal',root);el('p','Simula formatos de eventos e respostas, sem rede, sem autenticar webhooks e sem enviar mensagens. Use somente dados fictícios. Não cole tokens ou eventos reais.',root);
 const src=field('Fluxo portátil',JSON.stringify(D.sample(),null,2),'textarea',root);src.rows=8;
 const platform=select('Canal',[['discord','Discord · comando /ccs'],['slack','Slack · mensagens diretas'],['line','LINE · mensagens individuais'],['matrix','Matrix · salas sem criptografia']],root);
 const uid=field('Usuário fictício','1','input',root),scope=field('Instalação fictícia','demo','input',root),msg=field('Mensagem','/start','input',root);
 const input=field('Evento simulado (JSON)','','textarea',root);input.rows=7;const out=el('pre','Inicialize a bancada.',root);let seq=0,engine=null,stamp=null;
 function fresh(){input.value=JSON.stringify(C.fixture(platform.value,String(++seq),uid.value,msg.value),null,2)}
 btn('Inicializar / reiniciar sessões',()=>{engine=null;stamp=null;const f=D.validate(X.parse(src.value));if(X.audit(f).length)throw Error('Revise dados fictícios.');engine=C.lab(D,f);stamp=src.value;seq=0;fresh();out.textContent='Sessões reiniciadas.'},root);
 btn('Gerar evento fictício',fresh,root);
 btn('Processar evento em simulação',()=>{if(!engine||stamp!==src.value)throw Error('Reinicialize a bancada após editar o fluxo.');const event=X.parse(input.value);const findings=X.audit(event).filter(s=>!s.includes('.replyToken'));if(findings.length)throw Error('Não use segredos ou dados de execução.');if(platform.value==='line'&&event.events?.some(e=>e.replyToken!=='SIMULACAO'))throw Error('Use somente token fictício SIMULACAO.');const result=engine.handle(platform.value,event,scope.value);out.textContent=JSON.stringify({result,stats:engine.stats()},null,2)},root);
 el('p','Discord: registrar comando e validar assinatura Ed25519 antes de processar. Slack: validar assinatura HMAC e timestamp, responder rapidamente e usar chat.postMessage. LINE: validar assinatura do corpo e usar reply token uma vez. Matrix: cliente autorizado, filtro de usuário próprio, salas sem E2EE nesta etapa. Em produção, persistir sessões/eventos, impor limites e autorização, tratar falhas e retries. Esta tela não é servidor de produção.',root);
}
