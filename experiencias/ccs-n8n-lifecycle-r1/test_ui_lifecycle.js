const fs=require('fs'),assert=require('assert');
const source=fs.readFileSync(process.argv[2]||'automation.js','utf8');
const marker=" if(projectId==='clima-br-telegram'){";
const end=" const output=el('div',undefined,publish);";
const a=source.indexOf(marker),b=source.indexOf(end,a);
assert(a>=0&&b>a);
const run=new Function('projectId','el','btn','api','confirm','publish',source.slice(a,b));
let passed=0;
function check(cond,msg){assert(cond,msg);passed++}
function setup(id,plan){
 const els=[],buttons={},calls=[],confirms=[];
 const el=(tag,text,parent)=>{const x={tag,textContent:text,parent,checked:false};els.push(x);return x};
 const btn=(name,fn)=>{buttons[name]=fn};
 async function api(action,body){calls.push({action,body});return action==='v21_lifecycle_preflight'?plan:{status:'healthy'}}
 const response={allow:true};run(id,el,btn,api,msg=>{confirms.push(msg);return response.allow},{});
 return {els,buttons,calls,confirms,response,checkbox:els.find(x=>x.tag==='input')};
}
(async()=>{
const p={next_action:'start_existing',container:'n8n-pos-clima',port:5679,digest:'a'.repeat(64)};
let x=setup('other',p);check(Object.keys(x.buttons).length===0,'other project hidden');
x=setup('clima-br-telegram',p);
const verify=x.buttons['Diagnosticar Docker/n8n pelo New API'],apply=x.buttons['Executar ação confirmada'];
await assert.rejects(apply());check(x.calls.length===0,'before preflight no mutate');
await verify();check(x.calls[0].action==='v21_lifecycle_preflight'&&x.calls[0].body.id==='clima-br-telegram','scoped probe');
await assert.rejects(apply());check(x.calls.length===1,'checkbox required');
x.checkbox.checked=true;x.response.allow=false;await apply();check(x.calls.length===1&&x.confirms.length===1,'browser confirmation required');
x.response.allow=true;await apply();check(x.calls.length===2&&x.calls[1].action==='v21_lifecycle_apply'&&x.calls[1].body.action==='start_existing'&&x.calls[1].body.digest===p.digest&&x.calls[1].body.confirmed===true,'exact plan applied');
await assert.rejects(apply());check(x.calls.length===2&&!x.checkbox.checked,'single-use UI plan');
x=setup('clima-br-telegram',{...p,next_action:'blocked',engine:false,installed:true});
await x.buttons['Diagnosticar Docker/n8n pelo New API']();x.checkbox.checked=true;await assert.rejects(x.buttons['Executar ação confirmada']());check(x.calls.length===1&&x.els.some(e=>String(e.textContent).includes('Resource Saver')),'sleeping engine no create');
console.log('UI fixture checks: '+passed+'/8');
})().catch(e=>{console.error(e);process.exitCode=1});
