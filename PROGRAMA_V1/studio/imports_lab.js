'use strict';
function renderImportadores25(parent=panel){
 const M=window.CCSImportadores,X=window.CCSIntercambio;
 const root=el('article',undefined,parent);el('h2',tr('Importadores avançados e compatibilidade'),root);
 el('p',tr('Análise local de projetos externos. Não execute arquivos importados. Remova segredos e dados pessoais na origem. Os exemplos são estruturais fictícios, não modelos homologados.'),root);
 const kind=select(tr('Formato de origem'),[['activepieces','Activepieces · JSON'],['dify','Dify · DSL YAML/JSON'],['flowise','Flowise · JSON'],['langflow','Langflow · JSON']],root);
 const source=field(tr('Conteúdo do projeto'),'','textarea',root);source.rows=12;
 const input=field(tr('Arquivo local'),'','input',root);input.type='file';input.accept='.json,.yaml,.yml';
 const out=el('pre',tr('Selecione o formato e analise.'),root);let current=null,stamp=null,report=null,serial=0;
 function clear(){current=null;stamp=null;report=null;serial++;out.textContent=tr('Analise o arquivo atual.')}
 source.oninput=clear;kind.onchange=clear;input.onchange=async()=>{clear();const ticket=serial;source.value='';try{const f=input.files[0];if(!f)return;if(f.size>700000)throw Error(tr('Arquivo acima de 700 KB.'));const s=await f.text();if(ticket===serial)source.value=s}catch(e){status(e.message,true)}finally{input.value=''}};
 function ready(){if(!current||stamp!==source.value)throw Error(tr('Analise o arquivo atual.'));return current}
 async function parse(text){if(kind.value==='dify'&&!text.trimStart().startsWith('{')){const r=await api('v25_parse_dify',{source:text});return X.parse(r.json)}return X.parse(text)}
 btn(tr('Carregar exemplo fictício'),()=>{source.value=JSON.stringify(M.sample(kind.value),null,2);clear()},root);
 btn(tr('Analisar estrutura sem executar'),async()=>{clear();const ticket=serial,s=source.value,k=kind.value;const d=await parse(s);if(ticket!==serial||s!==source.value||k!==kind.value)return;const r=M.inspect(k,d,X);current=d;stamp=s;report=r;out.textContent=JSON.stringify(r,null,2)},root);
 const title=field(tr('Título opcional'),'','input',root),node=field(tr('ID do nó para reposicionar (opcional)'),'','input',root),x=field('X','0','input',root),y=field('Y','0','input',root);
 function download(name,value,type){const a=document.createElement('a'),u=URL.createObjectURL(new Blob([value],{type}));a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000)}
 btn(tr('Baixar relatório de compatibilidade'),()=>{ready();download('ccs-compatibilidade-'+kind.value+'.json',JSON.stringify(report,null,2),'application/json')},root);
 btn(tr('Exportar revisão no formato de origem'),()=>{const d=ready();if(report.secrets.length)throw Error(tr('Remova possíveis segredos na origem.'));if(!confirm(tr('Confirma direitos de uso e revisão? Importe em projeto de teste; não execute automaticamente.')))return;const revised=M.revision(kind.value,d,X,{title:title.value,node:node.value.trim(),x:x.value,y:y.value});const ext=kind.value==='dify'?'.yml':'.json';download('ccs-revisado-'+kind.value+ext,JSON.stringify(revised,null,2)+'\n',kind.value==='dify'?'text/yaml':'application/json')},root);
 const base=field(tr('Versão anterior para comparar (mesmo formato)'),'','textarea',root);base.rows=5;
 btn(tr('Comparar inventário e conexões'),async()=>{const d=ready(),ticket=serial,k=kind.value;const b=await parse(base.value);if(ticket!==serial||k!==kind.value)return;out.textContent=JSON.stringify(M.compare(k,b,d,X),null,2)},root);
 el('p',tr('A exportação Dify usa sintaxe JSON compatível com YAML, não preserva comentários/estilo original. Flowise e Langflow mantêm dados específicos; Activepieces mantém árvore original. Nenhum destino é publicado automaticamente, nem recebe garantia de compatibilidade. Não há conversão universal: o relatório lista os nós ainda sem equivalência. Verifique credenciais, plugins, licenças, versões e comportamento na plataforma de origem.'),root);
}
