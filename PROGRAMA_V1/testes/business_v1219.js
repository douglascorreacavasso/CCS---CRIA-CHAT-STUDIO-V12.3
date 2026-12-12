'use strict';
const B=require('../studio/business_core.js'),assert=require('node:assert/strict');
// The isolated suite exercises the library with a small contract double; in the CCS tree it uses the actual modules.
const isolated=process.argv.includes('--isolated');
const D=isolated?{validate(f){assert.equal(f.format,'ccs.dialogue');assert.equal(f.version,1);assert.ok(f.nodes.some(n=>n.id===f.entry));assert.equal(new Set(f.nodes.map(n=>n.id)).size,f.nodes.length);for(const n of f.nodes)for(const c of n.choices||[])assert.ok(f.nodes.some(x=>x.id===c.target));return f},turn(f,r){const a=f.nodes.find(n=>n.id===(r.state||f.entry));const c=a.choices?.[Number(r.message)-1];const n=c?f.nodes.find(n=>n.id===c.target):a;return {message:n.text,state:n.kind==='end'?null:n.id,ended:n.kind==='end'}}}:require('../studio/dialogue_core.js');
const X=isolated?{audit(x){return /Bearer [A-Za-z0-9._-]{12,}/.test(JSON.stringify(x))?['fixture']:[]}}:require('../studio/interchange_core.js');
let n=0;const ok=(v)=>{assert.ok(v);n++},bad=(f)=>{assert.throws(f);n++};
const info={company:'Empresa Demo',hours:'9h às 18h',offer:'Oferta revisada',contact:'Canal oficial'};
ok(B.catalog.length===22);ok(new Set(B.catalog.map(t=>t.id)).size===22);
for(const t of B.catalog){for(let i=0;i<20;i++){const f=B.template(t.id,{...info,company:'Empresa '+i},D,X);ok(f.nodes.length===4);ok(D.turn(f,{state:'inicio',message:'1'}).message===info.offer);ok(D.turn(f,{state:'inicio',message:'2'}).message===info.hours);ok(D.turn(f,{state:'inicio',message:'3'}).message===info.contact);ok(JSON.parse(JSON.stringify(f)).id==='modelo_'+t.id)}}
for(const o of [{company:''},{hours:'x'.repeat(201)},{contact:'Bearer abcdefghijklmnop'},{offer:'x\ny'}])bad(()=>B.template('loja',{...info,...o},D,X));bad(()=>B.template('unknown',info,D,X));
const base={clients:'1',setup:'800',monthly:'150',api:'35',fixed:'50',hour:'40',build:'8',support:'2',tax:'10'};
const r=B.calculate(base);ok(r.setupBalance===40000);ok(r.monthlyBalance===-3000);ok(B.cents('12,34')===1234);ok(B.cents('0.01')===1);ok(B.cents('0')===0);
for(const value of ['-1','1,234','1e3','1.000,50','NaN','','  '])bad(()=>B.cents(value));for(const x of [{clients:'0'},{tax:'101'},{build:'1.5'},{clients:'10000',build:'10000',hour:'99999999'}])bad(()=>B.calculate({...base,...x}));
for(let i=1;i<=1000;i++){const c=B.calculate({...base,clients:String(i),monthly:String(i%99),tax:String(i%101)});const gross=i*(i%99)*100,res=Math.round(gross*(i%101)/100);ok(c.grossMonthly===gross);ok(c.reserveMonthly===res);ok(c.monthlyBalance===gross-i*3500-5000-i*8000-res)}
const p={company:'Demo',provider:'Prestador',scope:'FAQ',accept:'Teste',exclusions:'API',cost:base,checks:B.checklist.map(()=>false)};ok(B.proposal(p,X).status==='rascunho');ok(B.proposal(p,X).commercial.setupCents===80000);bad(()=>B.proposal({...p,cost:{...base,clients:'2'}},X));bad(()=>B.proposal({...p,checks:[]},X));bad(()=>B.proposal({...p,scope:'Bearer abcdefghijklmnop'},X));console.log(n+' verificações comerciais aprovadas '+(isolated?'(contratos simulados)':'(módulos reais do CCS)'));
