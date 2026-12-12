'use strict';
function renderApi26(parent=panel){
 const M=window.CCSApiLab,X=window.CCSIntercambio;const root=el('article',undefined,parent);
 el('h2','Editor de APIs e webhooks',root);el('p','Importe contratos OpenAPI JSON; simule requisições e respostas sem rede. Gera rascunho n8n somente para GET simples, dados públicos e API sem autenticação própria. Webhook exige Header Auth. Não execute sem revisar autorização e rede.',root);
 const src=field('Contrato OpenAPI JSON',JSON.stringify(M.sample(),null,2),'textarea',root);src.rows=8;
 const upload=field('Importar arquivo JSON','','input',root);upload.type='file';upload.accept='.json,application/json';
 const choice=select('Operação',[],root),base=select('Servidor declarado',[],root),report=el('pre','Analise o contrato.',root);
 let rows=[],stamp=null,serial=0;
 function clear(){rows=[];stamp=null;serial++;choice.replaceChildren();base.replaceChildren();report.textContent='Analise o contrato atual.'}
 src.oninput=clear;upload.onchange=async()=>{clear();const ticket=serial;try{const f=upload.files[0];if(!f)return;if(f.size>2000000)throw Error('Arquivo acima de 2 MB.');const s=await f.text();if(ticket===serial)src.value=s}catch(e){status(e.message,true)}finally{upload.value=''}};
 function pick(){base.replaceChildren();const r=rows[Number(choice.value)];if(!r)return;for(const s of r.servers.filter(s=>typeof s.url==='string'&&!s.variables)){const o=el('option',s.url,base);o.value=s.url}report.textContent=JSON.stringify(r,null,2)}
 choice.onchange=pick;
 btn('Inventariar contrato',()=>{clear();const d=X.parse(src.value);if(X.audit(d).length)throw Error('Remova possíveis segredos no contrato.');rows=M.inventory(d);stamp=src.value;rows.forEach((r,i)=>{const o=el('option',r.method+' '+r.path+(r.reasons.length?' · somente inventário':''),choice);o.value=String(i)});pick()},root);
 const ident=field('ID da integração','catalogo','input',root),path=field('Campo JSON de resposta','status','input',root);
 const plan=field('Plano portátil CCS API (editável)', '', 'textarea',root);plan.rows=8;
 btn('Criar plano da operação',()=>{if(stamp!==src.value)throw Error('Analise o contrato atual.');plan.value=JSON.stringify(M.fromOperation(rows[Number(choice.value)],base.value,ident.value.trim(),path.value.trim()),null,2)},root);
 const success=field('Mensagem de sucesso','Resultado: {value}','input',root),failure=field('Mensagem de erro','Não foi possível confirmar a informação.','input',root),condition=field('Condição opcional de igualdade (JSON; null = qualquer valor)','null','input',root);
 function configured(){const p=M.validate(X.parse(plan.value));const c=M.validate({...p,success:success.value,failure:failure.value,expected:X.parse(condition.value)});if(X.audit(c).length)throw Error('Remova possíveis segredos.');return c}
 const params=field('Parâmetros de teste JSON','{"id":"A1","loja":"São Paulo"}','textarea',root);
 const response=field('Resposta HTTP fictícia JSON','{"statusCode":200,"body":{"status":"em estoque"}}','textarea',root);

 const form=el('article',undefined,root);el('h3','Parâmetros de teste — formulário',form);
 const formBody=el('div',undefined,form);let inputs=[],formStamp=null;
 btn('Carregar parâmetros do plano',()=>{const c=configured();formBody.replaceChildren();inputs=[];formStamp=plan.value;
 for(const p of c.params){const area=el('fieldset',undefined,formBody);el('legend',p.name+' · '+p.where+(p.required?' · obrigatório':' · opcional'),area);
 const include=el('input',undefined,area);include.type='checkbox';include.checked=p.required;include.disabled=p.required;const label=el('label','Incluir parâmetro',area);include.id='api-param-'+(++fieldSerial17);label.htmlFor=include.id;
 let v=p.type==='boolean'?select('Valor',[['true','Verdadeiro'],['false','Falso']],area):field('Valor','','input',area);if(p.type==='integer'||p.type==='number'){v.type='number';v.step=p.type==='integer'?'1':'any'}
 inputs.push({p,include,v})}},form);
 btn('Preencher entrada de teste',()=>{if(formStamp!==plan.value)throw Error('Recarregue o formulário após editar o plano.');const c=configured(),values=Object.create(null);for(const {p,include,v} of inputs){if(!include.checked)continue;if(p.type==='string')values[p.name]=v.value;else if(p.type==='boolean')values[p.name]=v.value==='true';else{if(!v.value.trim())throw Error('Preencha '+p.name);values[p.name]=Number(v.value)}}M.request(c,values);params.value=JSON.stringify(values,null,2)},form);
 btn('Carregar mensagens e condição do plano',()=>{const p=M.validate(X.parse(plan.value));success.value=p.success;failure.value=p.failure;condition.value=JSON.stringify(p.expected);},root);

 const preview=el('pre','Nenhuma chamada externa será feita.',root);
 btn('Simular consulta e resposta',()=>{const c=configured(),req=M.request(c,X.parse(params.value)),res=M.result(c,X.parse(response.value));preview.textContent=JSON.stringify({request:req,response:res},null,2)},root);
 function download(name,data){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 btn('Baixar plano portátil',()=>download('ccs-api-plan.json',configured()),root);
 btn('Exportar workflow n8n inativo',()=>{const c=configured();if(!confirm('Confirma API autorizada de leitura, dados públicos e revisão de DNS/egress antes de executar?'))return;download('ccs-api-'+c.id+'.json',M.compile(c,X))},root);
 el('p','A prévia é fictícia. No n8n selecione Header Auth no Webhook, mantenha o fluxo inativo até teste, restrinja a saída de rede e bloqueie IPs privados/reservados e DNS não autorizados. O CCS não valida DNS nem executa a requisição real. APIs com login, OAuth, POST/PUT/DELETE, referências, parâmetros complexos e OpenAPI 3.2 aparecem como inventário quando reconhecidos, mas não são compiladas automaticamente. Não use para dados pessoais, pedidos privados ou ações financeiras.',root);
}
