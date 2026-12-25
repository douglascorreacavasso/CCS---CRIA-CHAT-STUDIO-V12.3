'use strict';
function renderAutomation21(){
 const A=window.CCSAutomacao;
 const nav=el('div');nav.className='row';const body=el('div');btn(tr('Criar automações'),()=>show(21),nav);btn(tr('Intercâmbio, canais e licenças'),()=>{while(panel.lastChild!==nav)panel.lastChild.remove();renderInterchange22(panel)},nav);btn(tr('Laboratório de fluxos portáteis'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderDialogo23(panel)},nav);btn(tr('Laboratório multicanal'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderChannel24(panel)},nav);btn(tr('Importadores avançados'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderImportadores25(panel)},nav);btn(tr('Editor de APIs e webhooks'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderApi26(panel)},nav);btn(tr('Entrega para sites e aplicativos'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderWeb27(panel)},nav);btn(tr('Implantação e licenças'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderDeploy28(panel)},nav);btn(tr('Ateliê comercial'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderBusiness29(panel)},nav);btn(tr('Academia prática'),()=>{while(panel.lastChild&&panel.lastChild!==nav)panel.lastChild.remove();renderPractice30(panel)},nav);
 el('p',tr('Crie automações externas por modelo. O motor conversacional CCS permanece independente. Exportações candidatas exigem homologação.'));
 const model=select(tr('Modelo'),[['weather',tr('Telegram · clima (OpenWeather)')],['faq-webhook',tr('FAQ confirmada · webhook')],['faq-telegram',tr('FAQ confirmada · Telegram')],['https',tr('Consulta GET HTTPS · pedido/estoque/agenda')]]);
 const conf=el('article');el('h2',tr('Configuração'),conf);const url=field(tr('URL HTTPS autorizada'),'','input',conf),param=field(tr('Nome do parâmetro'),'id','input',conf),path=field(tr('Campo JSON permitido'),'status','input',conf);
 const info=el('p');const choices=el('article');el('h2',tr('Destinos (selecione um ou mais)'),choices);const options=A.catalog.map(o=>{const l=el('label',undefined,choices),c=el('input',undefined,l);c.type='checkbox';c.checked=o.id==='n8n';el('span',o.name+' · '+o.mode,l);return [o,c]});
 const consent=el('label'),check=el('input',undefined,consent);check.type='checkbox';el('span',tr('Revisei os dados e autorizo exportar somente conteúdo necessário, sem segredos nem dados pessoais não autorizados.'),consent);
 const generated=el('article');let current=null;
 function invalidate(){current=null;generated.replaceChildren();el('p',tr('Gere os arquivos com a configuração atual.'),generated)}
 function describe(){conf.hidden=model.value!=='https';info.textContent=model.value.startsWith('faq')?tr('FAQ: somente pares de perguntas/respostas cadastrados; não converte o fluxo completo. Abra o cliente e revise os dados.'):model.value==='weather'?tr('Clima: valida UF por geocodificação e usa coordenadas se necessário. Configure Query Auth appid e Telegram no n8n.'):tr('GET sem segredo incorporado. Somente API autorizada; não use para dados pessoais, escrita ou redes internas. Proteja DNS e saída de rede no runtime.');invalidate()}
 model.onchange=describe;for(const e of [url,param,path,check,...options.map(x=>x[1])])e.addEventListener('change',invalidate);describe();
 function download(name,txt,type){let a=document.createElement('a');const u=URL.createObjectURL(new Blob([txt],{type}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 btn(tr('Gerar e validar destinos'),()=>{invalidate();const chat=p?.chat||{id:'demo'},cfg={url:url.value,param:param.value,field:path.value},selected=options.filter(([,c])=>c.checked);if(!selected.length)throw Error(tr('Selecione um destino.'));if(model.value.startsWith('faq')&&(!p||!check.checked))throw Error(tr('Abra o cliente e confirme a revisão do FAQ.'));if(model.value==='https'&&!check.checked)throw Error(tr('Confirme autorização da API.'));const artifacts=selected.map(([o])=>{if(o.id==='n8n'){const w=A.n8nBuild(model.value,chat,cfg);return {o,w,txt:JSON.stringify(w,null,2),name:'workflow-ccs-'+model.value+'.json',note:w.nodes.length+tr(' nós · inativo · associe credenciais no destino.')}}if(o.id==='nodered'&&model.value.startsWith('faq'))return {o,txt:JSON.stringify(A.nodeRedBuild(chat),null,2),name:'flows-ccs-faq.json',note:tr('Fluxo desativado; revise e habilite localmente.')};return {o,txt:A.guide(o.id,model.value),name:'guia-'+o.id+'.md',note:tr('Montagem manual, não importação nativa.')}});
 generated.replaceChildren();for(const x of artifacts){const section=el('article',undefined,generated);el('h3',x.o.name,section);el('p',x.note,section);if(x.w){current=x.w;el('p',x.w.nodes.map(n=>n.name).join(' → '),section)}const preview=el('details',undefined,section);el('summary',tr('Ver arquivo'),preview);el('pre',x.txt,preview);btn(tr('Baixar ')+x.name,()=>download(x.name,x.txt,x.name.endsWith('.json')?'application/json':'text/markdown'),section);const guide=A.guide(x.o.id,model.value);btn(tr('Baixar instruções'),()=>download('README-'+x.o.id+'.md',guide,'text/markdown'),section)}status(tr('Arquivos gerados. Nenhuma plataforma ativada.'))});
 const connected=el('article');renderConnectedN8n(connected,()=>{
   const selected=model.value,chat={id:p?.chat?.id||'demo'},cfg={};
   if(selected.startsWith('faq')){
     if(!p||!check.checked)throw Error(tr('Abra o cliente e confirme a revisão do FAQ.'));
     chat.dados={faq:structuredClone(p.chat.dados.faq.map(f=>({pergunta:f.pergunta,resposta:f.resposta})))};
   }
   if(selected==='https'){
     if(!check.checked)throw Error(tr('Confirme autorização da API.'));
     Object.assign(cfg,{url:url.value,param:param.value,field:path.value});
   }
   const spec={model:selected,chat,cfg},workflow=A.n8nBuild(selected,chat,cfg);
   return {spec,workflow};
 });
 const test=el('article');el('h2',tr('Simulação e provas'),test);let city=field(tr('Cidade de demonstração'),'Curitiba,PR,BR','input',test),result=el('pre',tr('Dados fictícios; nenhuma requisição externa.'),test);btn(tr('Simular clima'),()=>{const n=A.normalizeCity(city.value,1);const sample=[{name:'Curitiba',state:'Paraná',country:'BR',lat:-25.43,lon:-49.27},{name:'São Paulo',state:'São Paulo',country:'BR',lat:-23.55,lon:-46.63},{name:'Belo Horizonte',state:'Minas Gerais',country:'BR',lat:-19.92,lon:-43.94}];const c=A.locate(n,{statusCode:200,body:sample});result.textContent=(!n.valid?n.message:c.located?A.temperature(c,{statusCode:200,body:{cod:200,sys:{country:'BR'},coord:{lat:c.lat,lon:c.lon},main:{temp:24.6}}}).message:c.message)+tr(' (simulação)');},test);btn(tr('Executar bancada de lógica'),()=>{result.textContent=A.testAll()+tr(' verificações de lógica/estrutura aprovadas. Não é teste real de plataforma.')},test);
 const manager=el('article');el('h2',tr('n8n local — instalação e conexão'),manager);el('p',tr('Instância isolada: porta 5679, volume próprio. Docker precisa estar instalado e iniciado. Confira licença aplicável.'),manager);
 const v=field(tr('Versão fixa n8n'),'3.5.6','input',manager),term=el('label',undefined,manager),permit=el('input',undefined,term);permit.type='checkbox';el('span',tr('Autorizo instalar/iniciar a instância isolada e confirmei a licença.'),term);const m=el('pre',tr('Clique em verificar.'),manager);const act=async(a,b={})=>{m.textContent=JSON.stringify(await api('v21_'+a,b),null,2)};
 btn(tr('Verificar Docker e n8n'),()=>act('status'),manager);btn(tr('Instalar / iniciar n8n'),()=>{if(!permit.checked)throw Error(tr('Confirme autorização e licença.'));return act('install',{version:v.value,confirmed:true})},manager);btn(tr('Acompanhar instalação'),()=>act('status'),manager);btn(tr('Parar apenas instância CCS'),()=>{if(confirm(tr('Parar sem apagar dados?')))return act('stop',{confirmed:true})},manager);
 const link=el('a',tr('Abrir n8n local (5679)'),manager);link.href='http://127.0.0.1:5679/';link.target='_blank';link.rel='noopener noreferrer';el('p',tr('Se Docker não estiver instalado, utilize a página oficial:'),manager);const docker=el('a',tr('Docker — instalação oficial'),manager);docker.href='https://docs.docker.com/get-docker/';docker.target='_blank';docker.rel='noopener noreferrer';
 const key=field(tr('Chave API do n8n (não armazenada)'),'','input',manager);key.type='password';const port=select(tr('Instância de destino'),[['5679',tr('CCS isolado — 5679')],['5678',tr('n8n existente — 5678')]],manager);
 btn(tr('Importar workflow gerado como rascunho'),async()=>{if(!current)throw Error(tr('Gere o workflow n8n primeiro.'));if(!key.value)throw Error(tr('Crie chave API no n8n com permissão de criar workflow.'));if(!confirm(tr('Criar novo workflow inativo nesta instância?')))return;try{await act('import',{port:Number(port.value),key:key.value,workflow:current,confirmed:true})}finally{key.value=''}},manager);
 el('p',tr('Primeiro acesso: crie a conta proprietária no n8n. Clima: configure HTTP Query Auth (Name: appid; Value: chave OpenWeather) e Telegram. Webhook FAQ/GET: configure Header Auth. Telegram precisa de HTTPS público autorizado, sem expor o editor; não use polling e webhook no mesmo bot. O desafio acadêmico que exige $env é separado.'),manager);
 const local=el('article');el('h2','Corredor Clima — CCS → New API → n8n Docker local',local);el('p','Somente modelo clima demonstrativo, 16 nós, sem credenciais, rascunho inativo novo e leitura de volta. Destino dedicado n8n-pos-clima, localhost:5679. Requer sessão local explicitamente habilitada. Não ativa, não instala Docker, não sobrescreve o fluxo anterior.',local);
 const localLabel=el('label',undefined,local),localConsent=el('input',undefined,localLabel);localConsent.type='checkbox';el('span','Autorizo criar um novo rascunho inativo no n8n Docker dedicado, usando a API local da sessão.',localLabel);
 const localReceipt=el('pre','Aguardando ação explícita.',local);
 btn('Gerar e importar Clima pelo New API / Docker',async()=>{if(!localConsent.checked)throw Error('Marque a autorização local.');if(!confirm('Gerar modelo Clima demo e criar um novo workflow inativo em localhost:5679?'))return;localReceipt.textContent='Gerando, importando e conferindo leitura de volta...';try{const w=A.n8nBuild('weather',{id:'demo'});const r=await api('v21_weather_docker',{confirmed:true,workflow:w});localReceipt.textContent=JSON.stringify(r,null,2);const link=el('a','Abrir novo rascunho no n8n',local);link.href=r.url;link.target='_blank';link.rel='noopener noreferrer'}catch(e){localReceipt.textContent='Falha: '+e.message;throw e}},local);
 const academy=el('article');el('h2',tr('Aprender: automações passo a passo'),academy);el('p',tr('1. Escolha modelo e destinos. 2. Revise dados e autorize. 3. Gere e simule. 4. Verifique/instale runtime. 5. Importe rascunho. 6. Configure credenciais e webhooks. 7. Teste. 8. Publique após homologação. 9. Pare sem apagar o volume.'),academy);btn(tr('Abrir formação da Academia'),()=>openAcademy('course'),academy);
}

// Connected export is distinct from portable JSON and the old fixed Docker proof.
function renderConnectedN8n(root,getDraft,sendDraft=(draft,b)=>api('v21_import_connected',{...b,spec:draft.spec,workflow:draft.workflow}),buttonName='Exportar diretamente ao n8n com conectores'){
 const labels={telegramApi:'Telegram',httpQueryAuth:'OpenWeather (appid)',httpHeaderAuth:'Webhook Header Auth'};
 const typeFor=n=>{
   const t=n.type,params=n.parameters||{};
   if(['n8n-nodes-base.telegram','n8n-nodes-base.telegramTrigger'].includes(t))return 'telegramApi';
   if(t==='n8n-nodes-base.httpRequest'&&params.genericAuthType==='httpQueryAuth')return 'httpQueryAuth';
   if(t==='n8n-nodes-base.webhook'&&params.authentication==='headerAuth')return 'httpHeaderAuth';
 };
 el('h2',tr('Exportação direta n8n · conectores e credenciais'),root);
 el('p',tr('Prepare o fluxo selecionado, reutilize ou crie credenciais apenas no n8n local. O JSON portátil permanece sem segredos; o n8n recebe referências às credenciais. Não executa, ativa nem publica.'),root);
 const port=select(tr('Instância n8n local'),[['5679','127.0.0.1:5679'],['5678','127.0.0.1:5678']],root);
 el('p','Use uma chave API do próprio n8n (Configurações → n8n API) com as permissões necessárias de workflows e credenciais. Digite somente aqui: não cole em chats, relatórios ou JSON; o campo é efêmero.',root);
 const key=field(tr('Chave API n8n para esta operação'),'','input',root);key.type='password';key.autocomplete='off';
 const body=el('section',undefined,root),receipt=el('pre',tr('Prepare os conectores antes de enviar.'),root);
 let draft=null,rows=[];
 function clearSecrets(){key.value='';for(const row of rows)row.secret.value=''}
 function showRows(){
   draft=getDraft();body.replaceChildren();rows=[];
   const requirements={};
   for(const n of draft.workflow.nodes){const typ=typeFor(n);if(typ)(requirements[typ]??=[]).push(n.name)}
   if(!Object.keys(requirements).length)throw Error(tr('Nenhum conector suportado neste fluxo.'));
   el('p',draft.workflow.nodes.length+' nós · '+Object.values(draft.workflow.connections).flatMap(c=>c.main.flat()).length+' conexões · inativo',body);
   for(const [typ,names] of Object.entries(requirements)){
     const box=el('fieldset',undefined,body);el('legend',tr(labels[typ]),box);el('p',names.join(' · '),box);
     const mode=select(tr('Origem da credencial')+' · '+labels[typ],[['existing',tr('Reutilizar no n8n')],['new',tr('Criar nova no n8n')]],box);
     const existing=el('div',undefined,box),fresh=el('div',undefined,box);
     const ids=select(tr('Credencial disponível')+' · '+labels[typ],[['',tr('Escolha após consultar o catálogo')]],existing);
     const id=field(tr('ID da credencial existente')+' · '+labels[typ],'','input',existing);
     ids.onchange=()=>{id.value=ids.value};
     const name=field(tr('Nome da nova credencial')+' · '+labels[typ],'CCS '+labels[typ].replace(/\s*\(.*\)/,''),'input',fresh);
     const secret=field(tr('Segredo da nova credencial')+' · '+labels[typ],'','input',fresh);secret.type='password';secret.autocomplete='off';
     const header=typ==='httpHeaderAuth'?field(tr('Nome do cabeçalho do Webhook'),'X-CCS-Token','input',fresh):null;
     function modeChanged(){existing.hidden=mode.value!=='existing';fresh.hidden=mode.value!=='new';secret.value='';id.value='';ids.value=''}
     mode.onchange=modeChanged;modeChanged();
     rows.push({typ,mode,ids,id,name,secret,header});
   }
   receipt.textContent=tr('Conectores preparados; revise as opções antes da importação.');
 }
 btn(tr('Preparar conectores do fluxo atual'),()=>{clearSecrets();showRows()},root);
 btn(tr('Consultar credenciais existentes no n8n'),async()=>{
   if(!draft)throw Error(tr('Prepare os conectores antes de consultar.'));
   if(!key.value)throw Error(tr('Informe chave API n8n com acesso a credenciais.'));
   try{
     const result=await api('v21_connected_inventory',{port:Number(port.value),key:key.value,confirmed:true});
     for(const row of rows){
       row.ids.replaceChildren();let option=el('option',tr('Escolha a credencial'),row.ids);option.value='';
       for(const c of result.credentials.filter(c=>c.type===row.typ)){let o=el('option',c.name,row.ids);o.value=c.id}
     }
     receipt.textContent=tr('Catálogo consultado; apenas nomes, IDs e tipos. Selecione as credenciais.');
   } finally{key.value=''}
 },root);
 const consent=el('label',undefined,root),allowed=el('input',undefined,consent);allowed.type='checkbox';
 el('span',tr('Autorizo criar este rascunho inativo e, se selecionadas, novas credenciais somente no n8n local. Revisei destinatário e dados.'),consent);
 btn(tr(buttonName),async()=>{
   if(!draft||JSON.stringify(draft)!==JSON.stringify(getDraft()))throw Error(tr('Fluxo alterado; prepare os conectores novamente.'));
   if(!allowed.checked)throw Error(tr('Confirme autorização.'));
   if(!key.value)throw Error(tr('Informe a chave API n8n.'));
   const bindings={};
   for(const row of rows){
     if(row.mode.value==='existing'){
       if(!row.id.value.trim())throw Error(tr('Informe o ID de cada credencial existente.'));
       bindings[row.typ]={mode:'existing',id:row.id.value.trim()};
     }else{
       if(!row.secret.value||!row.name.value.trim())throw Error(tr('Informe o nome e o segredo de cada nova credencial.'));
       bindings[row.typ]={mode:'new',name:row.name.value.trim(),secret:row.secret.value};
       if(row.header)bindings[row.typ].header=row.header.value.trim();
     }
   }
   if(!confirm(tr('Criar workflow inativo e vincular os conectores nesta instância local? Nenhum fluxo será executado.'))){clearSecrets();return}
   receipt.textContent=tr('Enviando ao n8n e verificando o rascunho...');
   try{
     const r=await sendDraft(draft,{port:Number(port.value),key:key.value,confirmed:true,bindings});
     receipt.textContent=JSON.stringify(r,null,2);
     const l=el('a',tr('Abrir rascunho conferido no n8n'),root);l.href=r.url;l.target='_blank';l.rel='noopener noreferrer';
   } catch(e){receipt.textContent=e.message;throw e} finally{clearSecrets();allowed.checked=false;draft=null;for(const row of rows)row.secret.value=''}
 },root);
}

// Vertical workspace of the selected customer; source is the saved editable CCS flow.
function renderN8nTargetPicker(parent,projectId,revision,guard){
 const box=el('article',undefined,parent);box.id='n8nTargetPickerR2';
 el('h3','Destinos n8n · perfis existentes',box);
 el('p','Selecione um perfil do cliente já autorizado no computador. Nenhuma varredura de rede, instalação, chave salva ou troca automática de destino. O rascunho desta mesa fica local; a exportação nativa abaixo continua disponível separadamente.',box);
 const dropdown=select('Perfil de destino',[['','Carregar perfis existentes']],box);
 const endpoint=el('p','Nenhum destino selecionado.',box),out=el('pre','Carregue a lista local de perfis.',box);
 const key=field('Chave API n8n desta operação (não armazenada)','','input',box);key.type='password';key.autocomplete='off';
 const label=el('label',undefined,box),consent=el('input',undefined,label);consent.type='checkbox';el('span','Autorizo somente a operação no destino selecionado e conferi seu endereço.',label);
 let profiles=[],proof=null,bundle=null,busy=false,generation=0;
 const actions=[];
 function selected(){return profiles.find(x=>x.alias===dropdown.value)}
 function reset(){generation++;proof=null;bundle=null;key.value='';consent.checked=false;endpoint.textContent=selected()?selected().label+' · '+selected().runtime+' · '+selected().endpoint:'Nenhum destino selecionado.';out.textContent='Aguardando verificação do destino selecionado.';refresh()}
 function refresh(){for(const a of actions){a.node.disabled=busy||!a.allowed()}dropdown.disabled=busy;key.disabled=busy;consent.disabled=busy}
 function button(name,fn,allowed){const n=btn(name,fn,box);actions.push({node:n,allowed});return n}
 function base(){guard();if(!p||p.chat.id!==projectId||p.rev!==revision||!box.isConnected)throw Error('Projeto ou revisão mudou. Reabra a mesa.');return {id:projectId,rev:revision}}
 async function call(op){
   const row=selected();if(!row||!consent.checked||!key.value)throw Error('Selecione o destino, confirme o endereço e informe a chave desta operação.');
   if(op!=='probe'&&!proof)throw Error('Verifique o destino antes desta operação.');
   const body={...base(),alias:row.alias,key:key.value,confirmed:true};
   if(op!=='probe')body.selection_digest=proof.selection_digest;
   const token=++generation;
   key.value='';consent.checked=false;busy=true;bundle=null;proof=null;refresh();out.textContent='Verificando '+row.label+'…';
   try{
     const r=await api('v32_project_n8n_target_'+op,body);
     if(token!==generation||!box.isConnected)return;
     if(op==='probe'){proof=r;out.textContent=JSON.stringify(r,null,2)}
     else if(op==='export'){bundle=r.result;out.textContent='Rascunho local preparado; não enviado nem ativado.\n'+JSON.stringify({destino:r.selection.profile,revisao:bundle.revision,workflow_sha256:bundle.workflow_sha256,graph_sha256:bundle.graph_sha256,deployment:bundle.deployment},null,2)}
     else out.textContent='Nova inspeção necessária.\n'+JSON.stringify(r,null,2);
   }catch(e){if(token===generation)out.textContent=e.message+' — verifique novamente.';throw e}
   finally{body.key='';busy=false;refresh()}
 }
 button('Carregar perfis autorizados',async()=>{
   const b=base();busy=true;reset();
   try{const r=await api('v32_project_n8n_target_list',b);if(!box.isConnected)return;profiles=r.profiles;dropdown.replaceChildren();for(const row of profiles){const o=el('option',row.label+' · '+row.runtime,dropdown);o.value=row.alias}if(!profiles.length){const o=el('option','Nenhum perfil cadastrado',dropdown);o.value=''}reset();if(!profiles.length)out.textContent='Cadastre os perfis não secretos no arquivo local autorizado pelo administrador.'}
   finally{busy=false;refresh()}
 },()=>true);
 button('Verificar / conectar destino',()=>call('probe'),()=>!!selected());
 button('Iniciar apenas destino existente',()=>{if(!proof||proof.target_proof.action!=='start_existing')throw Error('Nenhuma partida autorizada.');return call('start')},()=>proof?.target_proof?.action==='start_existing');
 button('Preparar rascunho para destino verificado',()=>{if(!proof?.target_proof?.connection_verified)throw Error('Conexão não confirmada.');return call('export')},()=>proof?.target_proof?.connection_verified===true);
 button('Baixar pacote de rascunho local',()=>{base();if(!bundle||bundle.deployment!=='not_sent')throw Error('Prepare um rascunho local.');const a=document.createElement('a');const u=URL.createObjectURL(new Blob([JSON.stringify(bundle,null,2)],{type:'application/json'}));a.href=u;a.download='ccs-'+projectId+'-destino-rascunho.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)},()=>bundle?.deployment==='not_sent');
 dropdown.addEventListener('change',reset);refresh();
}

// Offline destination: separate from the existing n8n connectors.
function renderNodeRedTargetPicker(parent,projectId,revision,guard){
 const box=el('article',undefined,parent);box.id='nodeRedTargetR2';
 el('h3','Exportação multidestinos · Node-RED',box);
 el('p','Somente webhook e respostas terminais. Não conecta nem instala Node-RED; não aceita Telegram, clima, GET externo ou estados. A aba é exportada desativada. Credenciais não são solicitadas.',box);
 const destination=select('Destino offline',[['','Escolher'],['node-red','Node-RED']],box);
 const confirmLabel=el('label',undefined,box),confirmation=el('input',undefined,confirmLabel);confirmation.type='checkbox';el('span','Confirmo a revisão e a exportação desativada.',confirmLabel);
 const output=el('pre','Selecione o destino.',box);
 let generation=0,preview=null,result=null,busy=false;
 function base(){guard();if(!p||p.chat.id!==projectId||p.rev!==revision||!box.isConnected)throw Error('Projeto ou revisão mudou. Reabra a mesa.');if(destination.value!=='node-red')throw Error('Selecione Node-RED.');return {id:projectId,rev:revision,target:'node-red'}}
 function refresh(){review.disabled=busy||destination.value!=='node-red';prepare.disabled=busy||!preview||!confirmation.checked;download.disabled=busy||!result;destination.disabled=busy;confirmation.disabled=busy||!preview}
 function reset(){generation++;preview=null;result=null;confirmation.checked=false;refresh()}
 function downloadFile(){base();if(!result||result.disabled!==true||result.deployment!=='not_sent')throw Error('Prepare o pacote desativado.');const a=document.createElement('a');const u=URL.createObjectURL(new Blob([JSON.stringify(result.flow,null,2)],{type:'application/json'}));a.href=u;a.download='ccs-'+projectId+'-nodered-inativo.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 const review=btn('Validar subset Node-RED',async()=>{const body=base();reset();const g=generation;busy=true;refresh();try{const r=await api('v32_project_nodered_preview',body);if(g!==generation)return;base();preview=r;output.textContent=JSON.stringify(r,null,2)}catch(e){output.textContent=e.message;throw e}finally{busy=false;refresh()}},box);
 const prepare=btn('Preparar pacote Node-RED desativado',async()=>{const body=base();if(!preview||!confirmation.checked)throw Error('Valide e confirme a revisão.');const digest=preview.selection_digest;reset();const g=generation;busy=true;refresh();try{const r=await api('v32_project_nodered_export',{...body,confirmed:true,selection_digest:digest});if(g!==generation)return;base();result=r;output.textContent='Pacote local desativado, não enviado.\n'+JSON.stringify({revision:r.revision,flow_digest:r.flow_digest,deployment:r.deployment},null,2)}catch(e){output.textContent=e.message;throw e}finally{busy=false;refresh()}},box);
 const download=btn('Baixar fluxo importável Node-RED',downloadFile,box);
 destination.addEventListener('change',()=>{reset();output.textContent='Valide o subset selecionado.'});confirmation.addEventListener('change',refresh);refresh();
}
// Separate GET export; R2 terminal webhook remains untouched.
function renderNodeRedGetPicker(parent,projectId,revision,guard){
 const box=el('article',undefined,parent);box.id='nodeRedGetR4';
 el('h3','Node-RED · GET controlado (ponte local)',box);
 el('p','Selecione apenas o alias cadastrado para este projeto. Uma consulta GET JSON sem credenciais. Nenhuma conexão externa ou deploy; download desativado. Telegram, clima e múltiplas consultas não suportados.',box);
 const alias=select('Alias da API GET',[['','Carregar aliases']],box),info=el('pre','Aguardando cadastro local.',box);
 const label=el('label',undefined,box),consent=el('input',undefined,label);consent.type='checkbox';el('span','Confirmo o alias e a revisão para exportação desativada.',label);
 let rows=[],proof=null,bundle=null,busy=false,generation=0;
 function base(){guard();if(!p||p.chat.id!==projectId||p.rev!==revision||!box.isConnected)throw Error('Projeto ou revisão mudou. Reabra a mesa.');return{id:projectId,rev:revision,target:'node-red-get'}}
 function selected(){return rows.find(r=>r.alias===alias.value)}
 function refresh(){load.disabled=busy;review.disabled=busy||!selected();prepare.disabled=busy||!proof||!consent.checked;download.disabled=busy||!bundle;alias.disabled=busy;consent.disabled=busy||!proof}
 function reset(){generation++;proof=null;bundle=null;consent.checked=false;refresh()}
 const load=btn('Carregar aliases GET autorizados',async()=>{const body=base();rows=[];reset();busy=true;refresh();try{const r=await api('v32_project_nodered_get_list',body);base();rows=r.profiles;alias.replaceChildren();const empty=el('option','Selecione um alias',alias);empty.value='';for(const row of rows){const o=el('option',row.alias+' · '+row.source,alias);o.value=row.alias}alias.value='';info.textContent=rows.length?'Escolha um alias autorizado.':'Nenhum alias compatível cadastrado.'}catch(e){info.textContent=e.message;throw e}finally{busy=false;refresh()}},box);
 const review=btn('Validar prévia GET',async()=>{const body=base(),s=selected();if(!s)throw Error('Selecione um alias.');reset();const g=generation;busy=true;refresh();try{const r=await api('v32_project_nodered_get_preview',{...body,alias:s.alias});if(g!==generation)return;base();proof=r;info.textContent=JSON.stringify(r,null,2)}catch(e){info.textContent=e.message;throw e}finally{busy=false;refresh()}},box);
 const prepare=btn('Preparar GET Node-RED desativado',async()=>{const body=base(),s=selected();if(!s||!proof||!consent.checked)throw Error('Valide e confirme o alias.');const d=proof.selection_digest;reset();const g=generation;busy=true;refresh();try{const r=await api('v32_project_nodered_get_export',{...body,alias:s.alias,confirmed:true,selection_digest:d});if(g!==generation)return;base();bundle=r;info.textContent='Pacote GET local, desativado. '+JSON.stringify({alias:r.api_alias,revision:r.revision,digest:r.flow_digest,deployment:r.deployment})}catch(e){info.textContent=e.message;throw e}finally{busy=false;refresh()}},box);
 const download=btn('Baixar fluxo GET importável',()=>{base();if(!bundle||bundle.disabled!==true||bundle.deployment!=='not_sent')throw Error('Prepare o fluxo desativado.');const a=document.createElement('a');const u=URL.createObjectURL(new Blob([JSON.stringify(bundle.flow,null,2)],{type:'application/json'}));a.href=u;a.download='ccs-'+projectId+'-get-nodered-inativo.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)},box);
 alias.addEventListener('change',()=>{reset();info.textContent='Valide o alias selecionado.'});consent.addEventListener('change',refresh);refresh();
}
function renderProjectN8n(){
 if(flowStop16){flowStop16();flowStop16=null}
 if(!p)throw Error('Abra um cliente / projeto cadastrado.');
 const projectId=p.chat.id,rev=p.rev;panel.replaceChildren();el('h1','Mesas do projeto · '+p.chat.nome);
 el('p','Cliente '+projectId+' · revisão '+rev+' · este espaço usa os blocos já salvos em Fluxo.');
 const stages=el('article');el('h2','Mesas e etapas',stages);
 btn('1 · Clientes e projetos',()=>show(0),stages);btn('2 · Construção do chat / dados',()=>show(1),stages);
 btn('3 · Fluxograma e blocos',()=>show(3),stages);
 el('p','4 · Conectores e ações de API (nesta mesa) → 5 · Simulação (dados fictícios) → 6 · Publicação n8n (rascunho inativo e leitura de volta).',stages);
 const flow=p.chat.flow_v10;
 if(!flow){el('p','Salve o fluxograma do cliente na mesa Fluxo antes de configurar conectores.');return}
 const root=flow.nodes.find(n=>n.id===flow.start),leaves=flow.nodes.filter(n=>n.id!==flow.start);
 if(root?.type!=='menu'||!root.options.length||leaves.some(n=>n.type!=='end'||n.options.length)){
   el('p','Corte atual: conversa de turno único, menu/roteador direto para blocos finais. Este projeto contém fluxo de vários turnos; não será convertido incorretamente. Edite na mesa Fluxograma.');renderStateMachine35();return
 }
 const stored=p.chat.n8n_v32||{channel:'telegram',fallback:leaves[0]?.id,actions:{}};
 const cfgBox=el('article');el('h2','4 · Conectores deste cliente',cfgBox);
 el('p','Configure apenas referências e dados não secretos aqui. Tokens e chaves reais são digitados em campo mascarado na etapa de publicação ou reutilizados diretamente do n8n.',cfgBox);
 const channel=select('Canal deste chat',[['telegram','Telegram'],['webhook','Webhook autenticado']],cfgBox);channel.value=stored.channel;
 const fallback=select('Bloco para texto sem comando correspondente',leaves.map(n=>[n.id,n.title18||n.id]),cfgBox);fallback.value=stored.fallback;
 el('p','Rotas da revisão salva: '+root.options.map(o=>o.label+' → '+o.target).join(' | '),cfgBox);
 const inputs=[];
 for(const leaf of leaves){
   const b=el('fieldset',undefined,cfgBox);el('legend',leaf.id+' · '+(leaf.title18||'Bloco final'),b);el('p',leaf.text,b);
   const a=stored.actions[leaf.id]||{};
   const kind=select('Ação do bloco '+leaf.id,[['reply','Responder texto do bloco'],['weather','Consultar OpenWeather'],['get_json','GET público / transformar JSON']],b);kind.value=a.kind||'reply';
   const w=el('div',undefined,b),g=el('div',undefined,b);
   el('p','Operação GET · destinos oficiais OpenWeather. O texto do bloco admite os campos {city}, {uf}, {temp}, {unit}.',w);
   const geo=field('URL geocodificação',a.geoUrl||'https://api.openweathermap.org/geo/1.0/direct','input',w);
   const weather=field('URL clima',a.weatherUrl||'https://api.openweathermap.org/data/2.5/weather','input',w);
   const units=select('Unidades',[['metric','Celsius'],['imperial','Fahrenheit']],w);units.value=a.params?.units||'metric';
   const lang=select('Idioma API',[['pt_br','Português'],['en','Inglês']],w);lang.value=a.params?.lang||'pt_br';
   const limit=field('Limite geocodificação 1–5',String(a.params?.geoLimit||5),'input',w);limit.type='number';limit.min=1;limit.max=5;
   const decimals=select('Casas decimais',[['0','0'],['1','1'],['2','2']],w);decimals.value=String(a.decimals??0);
   const invalid=field('Resposta de entrada inválida',a.invalid||'Envie Cidade,UF,BR.','input',w),missing=field('Município não encontrado',a.notFound||'Município não encontrado.','input',w),err=field('Erro da API de clima',a.error||'Consulta indisponível.','input',w);
   el('p','Consulta GET de dados públicos. Texto do bloco pode usar {value}. Revise DNS, saída de rede e autorização antes de uma execução real.',g);
   const url=field('URL GET pública',a.url||'','input',g),param=field('Nome do parâmetro de consulta',a.param||'q','input',g),keyfield=field('Campo JSON permitido',a.field||'status','input',g),gerr=field('Resposta de erro GET',a.error||'Consulta indisponível.','input',g);
   const display=()=>{w.hidden=kind.value!=='weather';g.hidden=kind.value!=='get_json'};kind.onchange=display;display();
   inputs.push({leaf,kind,geo,weather,units,lang,limit,decimals,invalid,missing,err,url,param,keyfield,gerr});
 }
 function config(){
   const actions={};
   for(const x of inputs){
     const k=x.kind.value;
     if(k==='reply')actions[x.leaf.id]={kind:k};
     if(k==='weather')actions[x.leaf.id]={kind:k,method:'GET',geoUrl:x.geo.value,weatherUrl:x.weather.value,params:{units:x.units.value,lang:x.lang.value,geoLimit:Number(x.limit.value)},decimals:Number(x.decimals.value),invalid:x.invalid.value,notFound:x.missing.value,error:x.err.value};
     if(k==='get_json')actions[x.leaf.id]={kind:k,method:'GET',url:x.url.value,param:x.param.value,field:x.keyfield.value,error:x.gerr.value};
   }
   return {version:1,channel:channel.value,fallback:fallback.value,actions};
 }
 const mark=el('p','Nenhuma chave armazenada no CCS.',cfgBox);
 let dirty=false;
 cfgBox.addEventListener('input',()=>{dirty=true;mark.textContent='Alterações não salvas; salve antes de simular ou exportar.'});
 cfgBox.addEventListener('change',()=>{dirty=true;mark.textContent='Alterações não salvas; salve antes de simular ou exportar.'});
 btn('Salvar configuração n8n do projeto',async()=>{
   p=await api('v32_project_n8n_save',{id:projectId,rev:p.rev,config:config()});status('Conectores salvos neste cliente, sem chaves.');renderProjectN8n();
 },cfgBox);
 const sampleBox=el('article');el('h2','5 · Simular rota e resposta deste chat',sampleBox);const input=field('Mensagem de simulação','Curitiba,PR,BR','input',sampleBox);
 const fixture=field('Respostas HTTP fictícias (JSON)',JSON.stringify({geo:{statusCode:200,body:[{name:'Curitiba',state:'Paraná',country:'BR',lat:-25.43,lon:-49.27}]},weather:{statusCode:200,body:{cod:200,sys:{country:'BR'},main:{temp:24.6},coord:{lat:-25.43,lon:-49.27}}},http:{statusCode:200,body:{status:'disponível'}}},null,2),'textarea',sampleBox);fixture.rows=10;
 const result=el('pre','Aguardando teste fictício; nenhuma solicitação externa.',sampleBox);
 function guard(){if(dirty||!p.chat.n8n_v32)throw Error('Salve a configuração do cliente antes de continuar.')}
 btn('Simular este chat',async()=>{guard();result.textContent=JSON.stringify(await api('v32_project_n8n_simulate',{id:projectId,rev:p.rev,message:input.value,fixture:JSON.parse(fixture.value)}),null,2)},sampleBox);
 const publish=el('article');el('h2','6 · Publicação deste cliente',publish);
 el('p','Compilação de blocos nativos n8n a partir da revisão salva, confirmação e leitura de volta. Nunca ativa nem executa o fluxo.',publish);

 const existingBox=el('article',undefined,publish);el('h3','Destino n8n existente · somente partida validada',existingBox);
 el('p','Verifique primeiro o container autorizado, volumes/montagens e porta. Nenhuma instância ou volume será criada. A New API executa somente a partida de um destino existente confirmado.',existingBox);
 const destInfo=el('pre','Aguardando inspeção somente leitura.',existingBox);
 const confirmLabel=el('label',undefined,existingBox),permitStart=el('input',undefined,confirmLabel);permitStart.type='checkbox';el('span','Autorizo iniciar apenas o container existente mostrado acima, sem criar outra instância.',confirmLabel);
 let candidate=null;
 btn('Verificar destino n8n existente',async()=>{candidate=null;permitStart.checked=false;try{const r=await api('v21_existing_n8n_preflight',{});destInfo.textContent=JSON.stringify(r,null,2);candidate=r.verified!==false?r:null}catch(e){destInfo.textContent=e.message;throw e}},existingBox);
 btn('Iniciar somente n8n existente',async()=>{if(!candidate||!candidate.safe_to_start||!permitStart.checked)throw Error('Verifique o destino e confirme o início.');if(!confirm('Iniciar exclusivamente '+candidate.container+' na porta '+candidate.port+' com os dados existentes? Nenhum container/volume novo será criado.'))return;const digest=candidate.digest;candidate=null;permitStart.checked=false;try{destInfo.textContent=JSON.stringify(await api('v21_existing_n8n_start',{confirmed:true,digest}),null,2)}catch(e){destInfo.textContent=e.message;throw e}},existingBox);

 if(projectId==='clima-br-telegram'){
   const life=el('article',undefined,publish);
   el('h3','Docker Desktop e n8n · New API R1 candidata',life);
   el('p','Detectar instalação, motor Linux, identidade, imagem, porta e montagens. Falha do motor não significa ausência. Só abre o Desktop parado, inicia a instância confirmada ou cria se a ausência e a imagem local estiverem comprovadas; não baixa imagens, não sobrescreve dados nem ativa chat.',life);
   const receipt=el('pre','Aguardando diagnóstico do destino.',life);
   let plan=null;
   const label=el('label',undefined,life),permit=el('input',undefined,label);
   permit.type='checkbox';el('span','Autorizo somente a ação e as montagens mostradas no diagnóstico.',label);
   const names={open_desktop:'Abrir Docker Desktop',start_existing:'Iniciar container existente',create_and_start:'Criar e iniciar destino ausente'};
   btn('Diagnosticar Docker/n8n pelo New API',async()=>{
     plan=null;permit.checked=false;
     try{const r=await api('v21_lifecycle_preflight',{id:projectId});receipt.textContent=JSON.stringify(r,null,2);if(names[r.next_action])plan=r;else if(!r.engine&&r.installed)el('p','Motor não confirmado. Se o Docker Desktop mostra Resource Saver ou pausa, confira o destino no próprio Desktop e acorde o motor pela interface autorizada; depois repita somente o diagnóstico.',life)}
     catch(e){receipt.textContent=e.message;throw e}
   },life);
   btn('Executar ação confirmada',async()=>{
     if(!plan||!permit.checked||!names[plan.next_action])throw Error('Faça uma inspeção nova e autorize somente a ação apresentada.');
     if(!confirm(names[plan.next_action]+' para '+plan.container+' na porta '+plan.port+'? Nenhum outro destino, credencial ou fluxo será alterado.'))return;
     const payload={id:projectId,confirmed:true,digest:plan.digest,action:plan.next_action};
     plan=null;permit.checked=false;
     try{const r=await api('v21_lifecycle_apply',payload);receipt.textContent=JSON.stringify(r,null,2)+'\n'+(r.status==='healthy'?'n8n saudável; configure credenciais e exportação separadamente.':'Refaça diagnóstico; não repita às cegas.')}
     catch(e){receipt.textContent=e.message+' — refaça o diagnóstico.';throw e}
   },life);
 }
 renderN8nTargetPicker(publish,projectId,rev,guard);
 renderNodeRedTargetPicker(publish,projectId,rev,guard);
 renderNodeRedGetPicker(publish,projectId,rev,guard);
 const output=el('div',undefined,publish);
 btn('Compilar fluxograma deste chat',async()=>{
   guard();const preview=await api('v32_project_n8n_preview',{id:projectId,rev:p.rev});output.replaceChildren();
   el('p',preview.new_api_status==='completed'?'New API: compilação verificada · '+preview.new_api_operation:'New API ainda não configurada nesta sessão; compilação local CCS. A importação exige autenticação REST n8n.',output);
   el('p','Revisão '+preview.revision+' · '+preview.workflow.nodes.length+' nós · '+Object.values(preview.workflow.connections).flatMap(c=>c.main.flat()).length+' conexões · inativo',output);
   el('pre',JSON.stringify({blocos:preview.mapping,conectores:preview.requirements},null,2),output);
   const native=el('details',undefined,output);el('summary','Fluxo nativo JSON sem credenciais',native);el('pre',JSON.stringify(preview.workflow,null,2),native);
   btn('Baixar JSON portátil deste projeto',()=>{const a=document.createElement('a');const u=URL.createObjectURL(new Blob([JSON.stringify(preview.workflow,null,2)],{type:'application/json'}));a.href=u;a.download='ccs-'+projectId+'-n8n.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)},output);
   renderConnectedN8n(output,()=>{guard();if(p.rev!==preview.revision)throw Error('Revisão mudou, compile novamente.');return {workflow:preview.workflow,digest:preview.digest}},(draft,b)=>api('v32_project_n8n_export',{...b,id:projectId,rev:p.rev,digest:draft.digest}),'Exportar este chat para n8n');
 },publish);
}

function renderStateMachine35(){
 const area=el('article');el('h2','Pré-validação multi-turn · máquina de estados',area);
 el('p','Sessão local persistente isolada por projeto/revisão por até 20 minutos. Testa opções, condições, variáveis, retomada e encerramento; publicação multi-turn no n8n ainda exige homologação separada.',area);
 const log=el('pre','Aguardando sessão de teste.',area);let session=null;
 const options=el('div',undefined,area);options.className='actions16';const input=field('Escolha ou texto do teste','','input',area);
 const storageKey=()=> "ccs-v35:"+p.chat.id+":"+p.rev;
 async function draw(r){session=r.session_id;try{sessionStorage.setItem(storageKey(),session)}catch(e){}log.textContent=JSON.stringify({bloco:r.node,texto:r.text,opções:r.options,encerrado:r.ended,turno:r.turn,erro:r.error},null,2);options.replaceChildren();for(const o of r.options)btn(o.number+'. '+o.label,()=>send(String(o.number)),options)}
 async function send(v){if(!session)throw Error('Inicie primeiro a sessão.');await draw(await api('v35_state_step',{id:p.chat.id,rev:p.rev,session_id:session,message:v}))}
 btn('Iniciar sessão multi-turn',async()=>draw(await api('v35_state_begin',{id:p.chat.id,rev:p.rev})),area);
 btn('Tom natural brasileiro (opcional)',async()=>{const r=await api('v36_tone_save',{id:p.chat.id,rev:p.rev,profile:'natural_br'});p.rev=r.rev;p.chat=r.chat;log.textContent='Perfil de tom salvo neste projeto. Intenções, dados e outros clientes intactos.'},area);
 btn('Tom padrão',async()=>{const r=await api('v36_tone_save',{id:p.chat.id,rev:p.rev,profile:'normal'});p.rev=r.rev;p.chat=r.chat;log.textContent='Perfil padrão salvo neste projeto.'},area);
 btn('Retomar sessão local',async()=>{const id=session||sessionStorage.getItem(storageKey());if(!id)throw Error('Nenhuma sessão local nesta aba.');await draw(await api('v35_state_resume',{id:p.chat.id,rev:p.rev,session_id:id}))},area);
 btn('Testar escolha',()=>send(input.value),area);
 btn('Ver manifesto de estados',async()=>{const m=await api('v35_state_manifest',{id:p.chat.id,rev:p.rev});log.textContent=JSON.stringify(m,null,2)},area);
}
