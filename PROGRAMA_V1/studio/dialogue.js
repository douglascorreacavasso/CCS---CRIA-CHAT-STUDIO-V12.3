'use strict';
function renderDialogo23(parent=panel){
 const D=window.CCSDialogo,X=window.CCSIntercambio;const root=el('article',undefined,parent);el('h2',tr('Laboratório de fluxos portáteis'),root);el('p',tr('Formato CCS Dialogue v1: menus, alternativas, ramificações e respostas finais. Sem API externa, ações comerciais ou autenticação de usuários. Não altera o fluxo principal do cliente.'),root);
 const source=field(tr('Projeto JSON'),JSON.stringify(D.sample(),null,2),'textarea',root);source.rows=15;
 const baseline=field(tr('Versão anterior para comparar (opcional)'),'','textarea',root);baseline.rows=4;
 const out=el('pre',tr('Valide o projeto antes de simular.'),root);let current=null,approved=null,session=null;
 function reset(){current=null;approved=null;session=null;out.textContent=tr('Valide a configuração atual.')}
 source.oninput=reset;
 renderVisual24(root,source,reset);
 const upload=field(tr('Importar projeto CCS Dialogue v1'),'','input',root);upload.type='file';upload.accept='.json,application/json';upload.onchange=async()=>{try{const f=upload.files[0];if(!f)return;if(f.size>2000000)throw Error(tr('Arquivo acima de 2 MB.'));source.value=await f.text();reset()}catch(e){status(e.message,true)}finally{upload.value=''}};
 function ready(){if(!current||approved!==source.value)throw Error(tr('Valide o projeto atual.'));return current}
 function download(name,data){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 btn(tr('Modelo de demonstração'),()=>{source.value=JSON.stringify(D.sample(),null,2);reset()},root);
 btn(tr('Validar estrutura'),()=>{reset();const f=D.validate(X.parse(source.value));if(X.audit(f).length)throw Error(tr('Possíveis segredos: revise os dados.'));current=f;approved=source.value;out.textContent=f.nodes.length+tr(' nós válidos: todos alcançáveis e com caminho até encerramento.')},root);
 const msg=field(tr('Mensagem de teste'),'','input',root);
 function run(text){const r=D.turn(ready(),{state:session,message:text});session=r.state;out.textContent=r.message+'\n\n'+tr('Estado: ')+(session||tr('encerrado'));}
 btn(tr('Iniciar / reiniciar simulação'),()=>{session=null;run('/start')},root);btn(tr('Enviar mensagem de teste'),()=>{run(msg.value);msg.value=''},root);
 btn(tr('Comparar versões'),()=>{out.textContent=JSON.stringify(D.compare(D.validate(X.parse(baseline.value)),ready()),null,2)},root);
 const dest=select(tr('Exportação'),[['portable','CCS Dialogue v1'],['n8n',tr('n8n · webhook autenticado')],['nodered',tr('Node-RED · simulação local')]],root);
 btn(tr('Exportar rascunho'),()=>{const f=ready();if(X.audit(f).length)throw Error(tr('Revise possíveis segredos.'));if(!confirm(tr('Confirma que os textos são públicos e autorizados?')))return;download('ccs-dialogue-'+dest.value+'.json',dest.value==='portable'?f:D.compile(f,dest.value,X))},root);
 el('p',tr('n8n: importe inativo, configure Header Auth e envie JSON {message,state}; o chamador guarda o estado por conversa. Node-RED: importe aba desabilitada e use Inject/Debug localmente. O estado é fornecido pelo chamador e não é uma autorização; não use para dados privados ou transações. Os adaptadores são candidatos, sem homologação externa. Compare versões antes de publicar.'),root);
}
