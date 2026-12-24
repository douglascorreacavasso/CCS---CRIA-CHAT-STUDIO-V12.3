'use strict';
function renderApi26(parent=panel){
 const M=window.CCSApiLab,X=window.CCSIntercambio;const root=el('article',undefined,parent);
 el('h2',tr('Editor de APIs e webhooks'),root);el('p',tr('Importe contratos OpenAPI JSON; simule requisições e respostas sem rede. Gera rascunho n8n somente para GET simples, dados públicos e API sem autenticação própria. Webhook exige Header Auth. Não execute sem revisar autorização e rede.'),root);
 const src=field(tr('Contrato OpenAPI JSON'),JSON.stringify(M.sample(),null,2),'textarea',root);src.rows=8;
 const upload=field(tr('Importar arquivo JSON'),'','input',root);upload.type='file';upload.accept='.json,application/json';
 const choice=select(tr('Operação'),[],root),base=select(tr('Servidor declarado'),[],root),report=el('pre',tr('Analise o contrato.'),root);
 let rows=[],stamp=null,serial=0;
 function clear(){rows=[];stamp=null;serial++;choice.replaceChildren();base.replaceChildren();report.textContent=tr('Analise o contrato atual.')}
 src.oninput=clear;upload.onchange=async()=>{clear();const ticket=serial;try{const f=upload.files[0];if(!f)return;if(f.size>2000000)throw Error(tr('Arquivo acima de 2 MB.'));const s=await f.text();if(ticket===serial)src.value=s}catch(e){status(e.message,true)}finally{upload.value=''}};
 function pick(){base.replaceChildren();const r=rows[Number(choice.value)];if(!r)return;for(const s of r.servers.filter(s=>typeof s.url==='string'&&!s.variables)){const o=el('option',s.url,base);o.value=s.url}report.textContent=JSON.stringify(r,null,2)}
 choice.onchange=pick;
 btn(tr('Inventariar contrato'),()=>{clear();const d=X.parse(src.value);if(X.audit(d).length)throw Error(tr('Remova possíveis segredos no contrato.'));rows=M.inventory(d);stamp=src.value;rows.forEach((r,i)=>{const o=el('option',r.method+' '+r.path+(r.reasons.length?tr(' · somente inventário'):''),choice);o.value=String(i)});pick()},root);
 const ident=field(tr('ID da integração'),'catalogo','input',root),path=field(tr('Campo JSON de resposta'),'status','input',root);
 const plan=field(tr('Plano portátil CCS API (editável)'), '', 'textarea',root);plan.rows=8;
 btn(tr('Criar plano da operação'),()=>{if(stamp!==src.value)throw Error(tr('Analise o contrato atual.'));plan.value=JSON.stringify(M.fromOperation(rows[Number(choice.value)],base.value,ident.value.trim(),path.value.trim()),null,2)},root);
 const success=field(tr('Mensagem de sucesso'),'Resultado: {value}','input',root),failure=field(tr('Mensagem de erro'),'Não foi possível confirmar a informação.','input',root),condition=field(tr('Condição opcional de igualdade (JSON; null = qualquer valor)'),'null','input',root);
 function configured(){const p=M.validate(X.parse(plan.value));const c=M.validate({...p,success:success.value,failure:failure.value,expected:X.parse(condition.value)});if(X.audit(c).length)throw Error(tr('Remova possíveis segredos.'));return c}
 const params=field(tr('Parâmetros de teste JSON'),'{"id":"A1","loja":"São Paulo"}','textarea',root);
 const response=field(tr('Resposta HTTP fictícia JSON'),'{"statusCode":200,"body":{"status":"em estoque"}}','textarea',root);

 const form=el('article',undefined,root);el('h3',tr('Parâmetros de teste — formulário'),form);
 const formBody=el('div',undefined,form);let inputs=[],formStamp=null;
 btn(tr('Carregar parâmetros do plano'),()=>{const c=configured();formBody.replaceChildren();inputs=[];formStamp=plan.value;
 for(const p of c.params){const area=el('fieldset',undefined,formBody);el('legend',p.name+' · '+p.where+(p.required?tr(' · obrigatório'):tr(' · opcional')),area);
 const include=el('input',undefined,area);include.type='checkbox';include.checked=p.required;include.disabled=p.required;const label=el('label',tr('Incluir parâmetro'),area);include.id='api-param-'+(++fieldSerial17);label.htmlFor=include.id;
 let v=p.type==='boolean'?select(tr('Valor'),[['true',tr('Verdadeiro')],['false',tr('Falso')]],area):field(tr('Valor'),'','input',area);if(p.type==='integer'||p.type==='number'){v.type='number';v.step=p.type==='integer'?'1':'any'}
 inputs.push({p,include,v})}},form);
 btn(tr('Preencher entrada de teste'),()=>{if(formStamp!==plan.value)throw Error(tr('Recarregue o formulário após editar o plano.'));const c=configured(),values=Object.create(null);for(const {p,include,v} of inputs){if(!include.checked)continue;if(p.type==='string')values[p.name]=v.value;else if(p.type==='boolean')values[p.name]=v.value==='true';else{if(!v.value.trim())throw Error(tr('Preencha ')+p.name);values[p.name]=Number(v.value)}}M.request(c,values);params.value=JSON.stringify(values,null,2)},form);
 btn(tr('Carregar mensagens e condição do plano'),()=>{const p=M.validate(X.parse(plan.value));success.value=p.success;failure.value=p.failure;condition.value=JSON.stringify(p.expected);},root);

 const preview=el('pre',tr('Nenhuma chamada externa será feita.'),root);
 btn(tr('Simular consulta e resposta'),()=>{const c=configured(),req=M.request(c,X.parse(params.value)),res=M.result(c,X.parse(response.value));preview.textContent=JSON.stringify({request:req,response:res},null,2)},root);
 function download(name,data){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 btn(tr('Baixar plano portátil'),()=>download('ccs-api-plan.json',configured()),root);
 btn(tr('Exportar workflow n8n inativo'),()=>{const c=configured();if(!confirm(tr('Confirma API autorizada de leitura, dados públicos e revisão de DNS/egress antes de executar?')))return;download('ccs-api-'+c.id+'.json',M.compile(c,X))},root);
 const connected=el('article',undefined,root);renderConnectedN8n(connected,()=>{
   const c=configured();return {spec:{model:'openapi-read',plan:c},workflow:M.compile(c,X)};
 });
 el('p',tr('A prévia é fictícia. No n8n selecione Header Auth no Webhook, mantenha o fluxo inativo até teste, restrinja a saída de rede e bloqueie IPs privados/reservados e DNS não autorizados. O CCS não valida DNS nem executa a requisição real. APIs com login, OAuth, POST/PUT/DELETE, referências, parâmetros complexos e OpenAPI 3.2 aparecem como inventário quando reconhecidos, mas não são compiladas automaticamente. Não use para dados pessoais, pedidos privados ou ações financeiras.'),root);
}
