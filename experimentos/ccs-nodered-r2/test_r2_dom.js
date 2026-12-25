const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const url=process.argv[2],token=process.argv[3],root=new N('div');
function N(tag,txt){this.tag=tag;this.textContent=txt||'';this.children=[];this.events={};this.value='';this.checked=false;this.disabled=false;this.isConnected=true;this.addEventListener=(k,fn)=>this.events[k]=fn;this.click=()=>this.action?.();this.download='';this.href=''}
function el(tag,txt,parent=root){let n=new N(tag,txt);parent.children.push(n);return n}
function btn(txt,fn,parent){let n=el('button',txt,parent);n.action=fn;return n}
function select(label,items,parent){let n=el('select','',parent);n.label=label;n.value=items[0][0];return n}
const p={chat:{id:'aaa-reply'},rev:3};let downloaded=null,calls=0;
const ctx=vm.createContext({p,el,btn,select,console,Blob,URL:{createObjectURL(blob){downloaded=blob;return 'blob:fixture'},revokeObjectURL(){}},document:{createElement(tag){return new N(tag)}},setTimeout:()=>{},api:async(action,body)=>{calls++;let r=await fetch(url+'/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Studio-Token':token},body:JSON.stringify(body)});let d=await r.json();if(!r.ok)throw Error(d.erro);return d}});
vm.runInContext(fs.readFileSync((process.env.CCS_R2_ROOT||__dirname)+'/PROGRAMA_V1/studio/automation.js','utf8'),ctx);ctx.renderNodeRedTargetPicker(root,'aaa-reply',3,()=>{});
function flatten(n){return [n,...n.children.flatMap(flatten)]}function find(f){const n=flatten(root).find(f);assert(n);return n}function button(s){return find(n=>n.tag==='button'&&n.textContent===s)}
(async()=>{
const dest=find(n=>n.label==='Destino offline'),conf=find(n=>n.type==='checkbox'),review=button('Validar subset Node-RED'),prepare=button('Preparar pacote Node-RED desativado'),download=button('Baixar fluxo importável Node-RED');
assert(review.disabled&&prepare.disabled&&download.disabled);
dest.value='node-red';dest.events.change();await review.click();assert(prepare.disabled);conf.checked=true;conf.events.change();assert(!prepare.disabled);
dest.value='';dest.events.change();assert(prepare.disabled);dest.value='node-red';dest.events.change();await review.click();conf.checked=true;conf.events.change();await prepare.click();assert(!download.disabled);await download.click();
assert(downloaded);const f=JSON.parse(await downloaded.text());assert(f[0].disabled);fs.writeFileSync(process.argv[4],JSON.stringify(f));const before=calls;p.rev=4;assert.throws(()=>download.click(),/revisão mudou/);assert.equal(calls,before);
console.log(JSON.stringify({DOM_fixture:true,HTTP_real:true,checks:10,api_calls:calls,nodes:f.length}));
})().catch(e=>{console.error(e);process.exitCode=1});
