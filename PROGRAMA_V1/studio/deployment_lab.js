'use strict';
function renderDeploy28(parent=panel){
 const D=window.CCSDeployment;const root=el('article',undefined,parent);el('h2',tr('Implantação, diagnóstico e licenciamento'),root);
 el('p',tr('Gerenciador local de Node-RED, diagnóstico de dependências e registro de revisão por versão. Nenhum binário de terceiros é distribuído por esta atualização.'),root);
 const diagnostic=el('pre',tr('Clique em Atualizar diagnóstico.'),root);
 async function act(a,b={}){diagnostic.textContent=JSON.stringify(await api('v28_'+a,b),null,2)}
 btn(tr('Atualizar diagnóstico'),()=>act('diagnose'),root);
 const version=field(tr('Versão Node-RED X.Y.Z (confirme no registro oficial)'),'','input',root);
 const consent=el('label',undefined,root),permit=el('input',undefined,consent);permit.type='checkbox';el('span',tr('Revisei a licença, autorizo instalação local e sei que reiniciar fluxos publicados pode executá-los.'),consent);
 btn(tr('Instalar ou iniciar Node-RED CCS'),()=>{if(!permit.checked||!confirm(tr('Instalar/iniciar exclusivamente o Node-RED CCS em 127.0.0.1:1881?')))return;return act('install',{version:version.value.trim(),confirmed:true,licenseReviewed:true})},root);
 btn(tr('Parar Node-RED CCS'),()=>{if(confirm(tr('Parar somente container gerenciado e preservar volume?')))return act('stop',{confirmed:true})},root);
 const link=el('a',tr('Abrir Node-RED CCS local'),root);link.href='http://127.0.0.1:1881/';link.target='_blank';link.rel='noopener noreferrer';
 el('p',tr('Docker deve estar instalado e iniciado. Instância isolada, porta 1881, volume exclusivo. Não disponibilize o editor na rede. Configure adminAuth e credenciais antes de importar fluxos; não há publicação automática. n8n continua no gerenciador anterior em Criar automações.'),root);
 const area=el('article',undefined,root);el('h3',tr('Catálogo de instalação e licenças'),area);
 const choice=select(tr('Plataforma'),D.catalog.map(x=>[x[0],x[0]]),area),detail=el('p','',area),license=el('a',tr('Licença / termos'),area),guide=el('a',tr('Instalação oficial'),area);for(const a of [license,guide]){a.target='_blank';a.rel='noopener noreferrer'}
 const ver=field(tr('Versão/edição revisada'),'','input',area),sha=field(tr('SHA-256 do pacote (opcional; conferência externa)'),'','input',area),boxes=D.checks.map(t=>{const l=el('label',undefined,area),b=el('input',undefined,l);b.type='checkbox';el('span',tr(t),l);return b});
 function paint(){const p=D.catalog.find(x=>x[0]===choice.value);detail.textContent=tr(p[1])+' — '+tr(p[4]);license.href=p[2];guide.href=p[3];ver.value='';sha.value='';boxes.forEach(b=>b.checked=false)}choice.onchange=paint;paint();
 const out=el('pre',tr('Registro ainda não gerado.'),area);
 function record(){return D.record({platform:choice.value,version:ver.value,sha256:sha.value,checks:boxes.map(b=>b.checked)})}
 btn(tr('Gerar registro de revisão'),()=>{out.textContent=JSON.stringify(record(),null,2)},area);
 btn(tr('Baixar registro JSON'),()=>{const u=URL.createObjectURL(new Blob([JSON.stringify(record(),null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='ccs-revisao-implantacao.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)},area);
 el('p',tr('Marcar o checklist não transfere direitos comerciais. O CCS não certifica licenças, hashes ou dependências. Confirme cada versão e contrato; guarde evidências com o cliente.'),area);
}
