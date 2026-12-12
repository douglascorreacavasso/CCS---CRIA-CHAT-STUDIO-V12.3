'use strict';
const assert=require('node:assert/strict'),D=require('../studio/dialogue_core.js'),X=require('../studio/interchange_core.js'),W=require('../studio/webdelivery_core.js');
let n=0;const check=v=>{assert.ok(v);n++};
for(const cmd of ['/start','/restart',' /START ']){const f=D.sample();f.nodes[0].choices[0].aliases.push(cmd);assert.throws(()=>D.validate(f));n++}
const p=W.packageWeb(D.sample(),{id:'demo-qa',theme:'light'},D,X);const listeners={},calls=[];
const self={registration:{scope:'https://example.com/chat/'},clients:{claim:async()=>{}},addEventListener:(name,fn)=>listeners[name]=fn};
const caches={open:async()=>({match:async key=>{calls.push(key);return 'cached'},addAll:async()=>{}}),keys:async()=>[]};
new Function('self','caches','fetch',p.files['sw.js'])(self,caches,()=>{throw Error('Rede inesperada')});
(async()=>{for(const url of ['https://example.com/chat/','https://example.com/chat/index.html']){let result;listeners.fetch({request:{url,method:'GET',mode:'navigate'},respondWith:p=>result=p});check(await result==='cached');check(calls.at(-1)==='https://example.com/chat/index.html')}
let responded=false;listeners.fetch({request:{url:'https://example.com/chat/',method:'POST',mode:'navigate'},respondWith:()=>responded=true});check(!responded);listeners.fetch({request:{url:'https://example.com/other',method:'GET',mode:'navigate'},respondWith:()=>responded=true});check(!responded);check(p.files['pwa.js'].includes('navigator.serviceWorker.ready'));console.log(n+' verificações adicionais de homologação aprovadas')})().catch(e=>{console.error(e);process.exitCode=1});
