/* Additive workspace navigation. Existing nav indexes remain stable for Academy and shortcuts. */
'use strict';
const CCS_DESKS=[
 {name:'Clientes e projetos',items:[[0,'Clientes'],[1,'Cadastro e mineração'],[2,'Conferir dados'],['data','Biblioteca de dados'],[15,'Histórico']]},
 {name:'Construção do chat',items:[[3,'Bancada simultânea'],[18,'Construção V10'],[17,'Especializações V9'],[5,'Treino e intenções']]},
 {name:'Fluxograma',items:[[3,'Canvas editável'],[18,'Blocos e regras'],[19,'Operações V11']]},
 {name:'Conectores',items:[['n8n','Conectores do projeto'],[21,'Automações e APIs'],[19,'Operações V11']]},
 {name:'Simulação',items:[[3,'Prévia + fluxo'],[4,'Simulação individual'],[5,'Treino e cenários'],[6,'Provas']]},
 {name:'Publicação',items:[['n8n','Publicar no n8n'],[7,'Exportar outros formatos'],[8,'Pacote pronto'],[10,'Instalados'],[9,'Orçamento'],[16,'Produção V8'],[20,'Central V12'],[11,'Manual']]}
];
let ccsDeskIndex=0,ccsDeskCustom=null;
async function deskOpen(value){
 ccsDeskCustom=typeof value==='string'?value:null;
 if(value==='n8n'){if(!p){show(0);status('Abra um cliente para configurar conectores.');return}renderProjectN8n();syncDeskNavigation(page);return}
 if(value==='data'){if(!p){show(0);status('Abra um cliente para ver sua biblioteca.');return}if(flowStop16){flowStop16();flowStop16=null}await renderDataLibrary33();syncDeskNavigation(page);return}
 if(value===3&&p){window.ccsDataContext33=await api("v33_library_context",{id:p.chat.id,rev:p.rev});window.ccsScopeRequest33=true}
 show(value);
}
function renderDeskNavigation(){
 if(document.getElementById('desknav33'))return;
 const root=document.createElement('aside');root.id='desknav33';root.setAttribute('aria-label','Mesas de trabalho');el('h2','Estações de trabalho',root);el('small','Selecione uma mesa e suas ferramentas.',root);
 const steps=el('div',undefined,root);steps.className='desksteps33';
 CCS_DESKS.forEach((d,i)=>{let b=btn((i+1)+' · '+d.name,()=>{ccsDeskIndex=i;deskOpen(d.items[0][0])},steps);b.dataset.desk=String(i)});
 const subs=el('div',undefined,root);subs.id='desksub33';subs.className='desksub33';
 $('nav').before(root);
 const legacy=el('button','Todas as ferramentas originais',root);$('nav').hidden=true;legacy.setAttribute('aria-expanded','false');legacy.onclick=()=>{const n=$('nav');n.hidden=!n.hidden;legacy.setAttribute('aria-expanded',String(!n.hidden))};
 syncDeskNavigation(page);
}
function syncDeskNavigation(n){
 const root=document.getElementById('desknav33');if(!root)return;
 const contains=(d)=>d.items.some(([v])=>v===(ccsDeskCustom||n));
 if(!contains(CCS_DESKS[ccsDeskIndex])){const i=CCS_DESKS.findIndex(contains);if(i>=0)ccsDeskIndex=i}
 for(const b of root.querySelectorAll('[data-desk]')){const active=Number(b.dataset.desk)===ccsDeskIndex;b.classList.toggle('selected',active);b.setAttribute('aria-pressed',String(active))}
 const subs=$('desksub33');subs.replaceChildren();
 for(const [v,title] of CCS_DESKS[ccsDeskIndex].items){const b=btn(title,()=>deskOpen(v),subs);const active=v===(ccsDeskCustom||n);b.classList.toggle('selected',active);if(active)b.setAttribute('aria-current','page')}
}

async function renderDataLibrary33(){
 const id=p.chat.id,revision=p.rev;panel.replaceChildren();el('h1','Biblioteca de dados · '+p.chat.nome);
 el('p','Seleção explícita dos dados para a bancada restrita deste chat. Por padrão nenhum registro é autorizado. O cadastro/mineração original permanece disponível para revisar fontes.');
 const libraryMeta=await api('v33_library_meta',{id,rev:revision});
 if(p?.chat.id!==id||p.rev!==revision)return;
 el('small','Revisão '+libraryMeta.revision+' · '+libraryMeta.entries.length+' campos/fontes · '+libraryMeta.stale_count+' permissões antigas inválidas.');
 const scope=el('article');el('h2','Permitir somente itens selecionados',scope);
 const boxes=[];const groups=new Map();
 for(const item of libraryMeta.entries){const group=item.label.split(' / ')[0];if(!groups.has(group)){const d=el('details',undefined,scope);el('summary',group,d);d.open=true;groups.set(group,d)}const row=el('label',undefined,groups.get(group));const c=el('input',undefined,row);c.type='checkbox';c.checked=libraryMeta.selected.includes(item.id);el('span',' '+item.label+(item.preview?' — '+item.preview:''),row);boxes.push([item.id,c])}
 if(!boxes.length)el('p','Nenhuma fonte ou campo extraído. Use Cadastro e mineração para adicionar materiais.',scope);
 btn('Salvar permissões deste chat',async()=>{p=await api('v33_library_save',{id,rev:p.rev,selected:boxes.filter(([,c])=>c.checked).map(([id])=>id)});status('Seleção guardada nesta revisão; nenhuma credencial armazenada.');await renderDataLibrary33()},scope);
 btn('Limpar seleção',()=>{for(const [,c] of boxes)c.checked=false},scope);
 btn('Abrir bancada com dados selecionados',()=>deskOpen(3),scope);
 btn('Voltar à mineração original',()=>show(1),scope);
 const family=el('article');await renderFamily34(family,id,p.rev);
 if(!p.chat_family_v34){
 const title=field('Nome do novo chat','','input',family),slug=field('Identificador curto do novo chat','','input',family);
 const label=el('label',undefined,family),agree=el('input',undefined,label);agree.type='checkbox';el('span',' Criar chat independente somente com os campos/fontes acima selecionados.',label);
 btn('Criar novo chat neste cliente',async()=>{if(!agree.checked)throw Error('Confirme a criação do chat.');p=await api('v34_family_create',{id,rev:p.rev,title:title.value,chat_slug:slug.value,selected:boxes.filter(([,c])=>c.checked).map(([id])=>id),confirmed:true});meta=await api('meta');draft16=null;state=null;window.ccsDataContext33=null;await renderDataLibrary33();status('Chat novo criado; cadastro raiz preservado.')},family);
 }
 el('p','Esta etapa isola a bancada restrita e permite criar chats filhos com dados mínimos explicitamente selecionados. Cada filho mantém o próprio p.chat; não copie a base inteira. A revisão do cadastro raiz não altera automaticamente seus filhos; a atualização da projeção exige revisão explícita futura. Os fluxos legados do cliente raiz continuam disponíveis.');
}

async function renderFamily34(box,id,rev){
 const fam=await api('v34_family_list',{id,rev});
 if(p?.chat.id!==id||p.rev!==rev)return;
 el('h2','Chats do mesmo cliente',box);el('p','Cada chat tem ID, fluxo, histórico, conectores e dados aprovados independentes. O cadastro raiz fica intacto.',box);
 for(const item of fam.chats){const row=el('div',undefined,box);row.className='actions16';el('strong',item.name+(item.root?' · cliente raiz':' · chat vinculado'),row);const open=btn('Abrir chat '+item.name,async()=>{p=await api('abrir',{id:item.id});meta=await api('meta');draft16=null;state=null;window.ccsDataContext33=null;show(1)},row);open.disabled=item.id===id}
}
