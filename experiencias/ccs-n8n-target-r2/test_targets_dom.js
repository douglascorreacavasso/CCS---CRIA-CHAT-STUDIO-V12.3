const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const url=process.argv[2], token=process.argv[3],root=new N('div');
function N(tag,txt){this.tag=tag;this.textContent=txt||'';this.children=[];this.events={};this.value='';this.checked=false;this.disabled=false;this.isConnected=true;this.addEventListener=(k,fn)=>this.events[k]=fn;this.replaceChildren=()=>{this.children=[];this.value=''};this.click=()=>this.action?.();this.download='';this.href=''}
function el(tag,txt,parent=root){let n=new N(tag,txt);parent.children.push(n);return n}
function btn(txt,fn,parent){let n=el('button',txt,parent);n.action=fn;return n}
function field(label,v,tag,parent){let n=el(tag,undefined,parent);n.label=label;n.value=v;return n}
function select(label,items,parent){let n=field(label,'','select',parent);for(const [v,t] of items){let o=el('option',t,n);o.value=v}n.value=items[0]?.[0]||'';return n}
const calls=[],p={chat:{id:'catalogo-webhook'},rev:3};let downloaded=null;
const ctx=vm.createContext({p,el,btn,field,select,console,Blob,URL:{createObjectURL(blob){downloaded=blob;return 'blob:fixture'},revokeObjectURL(){}},document:{createElement(tag){return new N(tag)}},setTimeout:()=>{},api:async(action,body)=>{calls.push(action);let r=await fetch(url+'/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Studio-Token':token},body:JSON.stringify(body)});let d=await r.json();if(!r.ok)throw Error(d.erro);return d}});
vm.runInContext(fs.readFileSync(__dirname+'/PROGRAMA_V1/studio/automation.js','utf8'),ctx);
ctx.renderN8nTargetPicker(root,'catalogo-webhook',3,()=>{});
function flatten(n){return [n,...n.children.flatMap(flatten)]}
function find(pred){const n=flatten(root).find(pred);assert(n);return n}
function button(s){return find(n=>n.tag==='button'&&n.textContent===s)}
async function click(s){const n=button(s);assert(!n.disabled,s);await n.click()}
(async()=>{
 const dropdown=find(n=>n.label==='Perfil de destino'),key=find(n=>n.label?.startsWith('Chave API n8n desta operação')),consent=find(n=>n.type==='checkbox'),out=find(n=>n.tag==='pre');
 await click('Carregar perfis autorizados');assert.equal(dropdown.children.length,2);
 dropdown.value='first';dropdown.events.change();
 assert(button('Preparar rascunho para destino verificado').disabled);
 await assert.rejects(()=>click('Verificar / conectar destino'),/Selecione/);
 key.value='fixture-key';consent.checked=true;await click('Verificar / conectar destino');assert.equal(key.value,'');assert.equal(consent.checked,false);
 let a=JSON.parse(out.textContent);assert(a.target_proof.connection_verified);assert(!button('Preparar rascunho para destino verificado').disabled);assert(button('Iniciar apenas destino existente').disabled);
 dropdown.value='second';dropdown.events.change();assert(button('Preparar rascunho para destino verificado').disabled);
 key.value='fixture-key';consent.checked=true;await click('Verificar / conectar destino');let b=JSON.parse(out.textContent);assert.notEqual(a.selection_digest,b.selection_digest);
 key.value='fixture-key';consent.checked=true;await click('Preparar rascunho para destino verificado');assert(out.textContent.includes('não enviado nem ativado'));assert.equal(key.value,'');assert.equal(consent.checked,false);
 await click('Baixar pacote de rascunho local');assert(downloaded);let data=JSON.parse(await downloaded.text());assert.equal(data.deployment,'not_sent');assert.equal(data.workflow.active,false);assert(!JSON.stringify(data).includes('fixture-key'));assert.equal(data.project_id,p.chat.id);
 const before=calls.length;p.rev=4;await assert.rejects(()=>click('Baixar pacote de rascunho local'),/revisão mudou/);assert.equal(calls.length,before);
 console.log(JSON.stringify({dom_fixture:true,profile_selection:true,confirmation_required:true,key_cleared:true,stale_invalidated:true,readback_verified:true,download_package:true,revision_change_rejected:true,workflow_nodes:data.workflow.nodes.length,api_calls:calls.length}));
})().catch(e=>{console.error(e);process.exitCode=1});
