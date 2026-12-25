const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const url=process.argv[2],token=process.argv[3],root=new N('div');
function N(tag,txt){this.tag=tag;this.textContent=txt||'';this.children=[];this.events={};this.value='';this.checked=false;this.disabled=false;this.isConnected=true;this.addEventListener=(k,fn)=>this.events[k]=fn;this.replaceChildren=()=>{this.children=[];this.value=''};this.click=()=>this.action?.();this.download='';this.href=''}
function el(tag,txt,parent=root){let n=new N(tag,txt);parent.children.push(n);return n}
function btn(txt,fn,parent){let n=el('button',txt,parent);n.action=fn;return n}
function select(label,items,parent){let n=el('select','',parent);n.label=label;n.value=items[0][0];return n}
const p={chat:{id:'get-r3'},rev:3};let downloaded=null,calls=0;
const ctx=vm.createContext({p,el,btn,select,console,Blob,URL:{createObjectURL(blob){downloaded=blob;return 'blob:fixture'},revokeObjectURL(){}},document:{createElement(tag){return new N(tag)}},setTimeout:()=>{},api:async(action,body)=>{calls++;let r=await fetch(url+'/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Studio-Token':token},body:JSON.stringify(body)});let d=await r.json();if(!r.ok)throw Error(d.erro);return d}});
vm.runInContext(fs.readFileSync(path.join(process.argv[5],'PROGRAMA_V1/studio/automation.js'),'utf8'),ctx);ctx.renderNodeRedGetPicker(root,'get-r3',3,()=>{});
function flatten(n){return [n,...n.children.flatMap(flatten)]}function find(f){const n=flatten(root).find(f);assert(n);return n}function button(s){return find(n=>n.tag==='button'&&n.textContent===s)}
(async()=>{
const dest=find(n=>n.label==='Alias da API GET'),conf=find(n=>n.type==='checkbox'),load=button('Carregar aliases GET autorizados'),review=button('Validar prévia GET'),prepare=button('Preparar GET Node-RED desativado'),download=button('Baixar fluxo GET importável');
assert(review.disabled&&prepare.disabled&&download.disabled);
await load.click();assert.equal(dest.children.length,3);
dest.value='beta';dest.events.change();await review.click();assert(prepare.disabled);conf.checked=true;conf.events.change();assert(!prepare.disabled);
dest.value='alpha';dest.events.change();assert(prepare.disabled);await review.click();conf.checked=true;conf.events.change();await prepare.click();assert(!download.disabled);download.click();
assert(downloaded);const f=JSON.parse(await downloaded.text());assert(f[0].disabled);assert.equal(f.filter(n=>n.type==='http request').length,1);fs.writeFileSync(process.argv[4],JSON.stringify(f));const before=calls;p.rev=4;assert.throws(()=>download.click(),/revisão mudou/);assert.equal(calls,before);
console.log(JSON.stringify({DOM_fixture:true,HTTP_real:true,checks:10,calls,nodes:f.length}));
})().catch(e=>{console.error(e);process.exitCode=1});
