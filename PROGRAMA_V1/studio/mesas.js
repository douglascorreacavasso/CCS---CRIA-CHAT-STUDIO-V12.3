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
 const root=document.createElement('section');root.id='desknav33';root.setAttribute('aria-label','Mesas de trabalho');
 const steps=el('div',undefined,root);steps.className='desksteps33';
 CCS_DESKS.forEach((d,i)=>{let b=btn((i+1)+' · '+d.name,()=>{ccsDeskIndex=i;deskOpen(d.items[0][0])},steps);b.dataset.desk=String(i)});
 const subs=el('div',undefined,root);subs.id='desksub33';subs.className='desksub33';
 $('nav').before(root);
 const legacy=el('button','Todas as ferramentas originais',root);legacy.setAttribute('aria-expanded','true');legacy.onclick=()=>{const n=$('nav');n.hidden=!n.hidden;legacy.setAttribute('aria-expanded',String(!n.hidden))};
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
 const meta=await api('v33_library_meta',{id,rev:revision});
 if(p?.chat.id!==id||p.rev!==revision)return;
 el('small','Revisão '+meta.revision+' · '+meta.entries.length+' campos/fontes · '+meta.stale_count+' permissões antigas inválidas.');
 const scope=el('article');el('h2','Permitir somente itens selecionados',scope);
 const boxes=[];const groups=new Map();
 for(const item of meta.entries){const group=item.label.split(' / ')[0];if(!groups.has(group)){const d=el('details',undefined,scope);el('summary',group,d);d.open=true;groups.set(group,d)}const row=el('label',undefined,groups.get(group));const c=el('input',undefined,row);c.type='checkbox';c.checked=meta.selected.includes(item.id);el('span',' '+item.label+(item.preview?' — '+item.preview:''),row);boxes.push([item.id,c])}
 if(!boxes.length)el('p','Nenhuma fonte ou campo extraído. Use Cadastro e mineração para adicionar materiais.',scope);
 btn('Salvar permissões deste chat',async()=>{p=await api('v33_library_save',{id,rev:p.rev,selected:boxes.filter(([,c])=>c.checked).map(([id])=>id)});status('Seleção guardada nesta revisão; nenhuma credencial armazenada.');await renderDataLibrary33()},scope);
 btn('Limpar seleção',()=>{for(const [,c] of boxes)c.checked=false},scope);
 btn('Abrir bancada com dados selecionados',()=>deskOpen(3),scope);
 btn('Voltar à mineração original',()=>show(1),scope);
 el('p','Esta etapa isola a bancada restrita e o contexto retornado por API. Os demais fluxos legados continuam disponíveis. Chats independentes adicionais dentro de um cliente e aplicação do escopo a todos os destinos ainda exigem migração/homologação.');
}
