
'use strict';
const fs=require('fs'),path=require('path');
async function capture41(win,file){let last;for(let i=0;i<3;i++){try{const shot=await win.webContents.capturePage();if(shot.isEmpty())throw Error('Empty capture');fs.writeFileSync(file,shot.toPNG());return}catch(e){last=e;await new Promise(r=>setTimeout(r,200))}}throw last}
async function validateR41(win,logs){
 const evidence=await win.webContents.executeJavaScript(`(async()=>{
 const wait=ms=>new Promise(r=>setTimeout(r,ms));
 const q=s=>document.querySelector(s);
 const byText=t=>[...document.querySelectorAll('#panel button')].find(b=>b.textContent.trim()===t);
 const rect=s=>{const r=q(s)?.getBoundingClientRect();if(!r)throw Error('Missing '+s);return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),bottom:Math.round(r.bottom),right:Math.round(r.right)}};
 const metrics=()=>({viewport:[innerWidth,innerHeight],chat:rect('.sim20'),flow:rect('.flowworkspace16'),composer:rect('.phonecompose20'),phone:rect('.phone20'),composerUsable:(()=>{const x=q('.phonecompose20 input'),b=x.getBoundingClientRect();return document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)===x})(),canvas:rect('.canvas16'),inspector:rect('.inspector16'),order:q('.split33').dataset.order,bodyScroll:document.documentElement.scrollHeight,desktop:document.documentElement.classList.contains('ccs-desktop41')});
 const assert=(condition,label)=>{if(!condition)throw Error(label)};
 await wait(250);const initial=metrics();
 assert(initial.desktop,'native CSS absent');
 assert(initial.chat.right<=initial.flow.x+2&&initial.canvas.h>=140&&initial.composer.bottom<=initial.phone.bottom+2&&initial.composerUsable,'two-pane layout clips');
 assert(initial.inspector.h>=95&&initial.chat.y>=0,'inspector clipped');
 const input=q('.phonecompose20 input');input.value='oi';input.dispatchEvent(new Event('input',{bubbles:true}));q('.phonecompose20 button').click();for(let i=0;i<30&&!q('.canvas16 g[data-active41="true"]')?.dataset.node?.includes('saudacao');i++)await wait(100);await wait(100);
 const first={user:[...document.querySelectorAll('.phone20 .sent20')].some(x=>x.textContent.includes('oi')),reply:[...document.querySelectorAll('.phone20 .received20')].some(x=>x.textContent.includes('Oii')),active:q('.canvas16 g[data-active41="true"]')?.dataset.node};
 assert(first.user&&first.reply&&first.active==='saudacao','chat did not follow native route '+JSON.stringify(first));
 const node=q('.canvas16 [data-node="saudacao"]');node.dispatchEvent(new MouseEvent('click',{bubbles:true}));await wait(80);
 const field=q('.inspector16 textarea');assert(field&&field.value.length>0,'missing inspector');const original=field.value;
 const marker='Resposta de teste isolado R41';
 field.focus();field.value=marker;field.dispatchEvent(new Event('input',{bubbles:true}));await wait(80);
 assert(!q('[data-history41=undo]').disabled,'undo disabled after edit');
 byText('Desfazer').click();await wait(100);assert(q('.inspector16 textarea').value===original,'undo did not restore message');
 byText('Refazer').click();await wait(100);assert(q('.inspector16 textarea').value===marker,'redo did not restore edit');
 byText('Testar alterações do fluxo').click();await wait(200);
 assert(q('.phone20 .phonelog20').textContent.includes(marker),'replay not using edited draft');
 assert([...document.querySelectorAll('.phone20 .sent20')].some(x=>x.textContent.includes('oi')),'chat history lost');
 const beforeRev=p.rev,save41=byText('Salvar fluxo');const saveState={disabled:save41.disabled,busy,notice:q('.draft16')?.textContent};assert(!save41.disabled,'save disabled: '+JSON.stringify(saveState));save41.click();for(let i=0;i<30&&p.rev===beforeRev&&!q('#status').classList.contains('error');i++)await wait(100);
 assert(p.rev>beforeRev&&p.chat.flow_v10.nodes.find(n=>n.id==='saudacao').text===marker,'actual persistence failed: '+JSON.stringify({saveState,busy,rev:p.rev,expected:beforeRev+1,status:q('#status').textContent}));
 byText('Inverter painéis').click();await wait(100);const swapped=metrics();assert(swapped.flow.right<=swapped.chat.x+2,'swap failed');
 byText('Inverter painéis').click();await wait(100);
 const slider=q('.sizecontrol41 input');slider.value='39';slider.dispatchEvent(new Event('input',{bubbles:true}));await wait(80);assert(q('.split33').style.getPropertyValue('--chat-r41')==='39%','resize failed');slider.value='34';slider.dispatchEvent(new Event('input',{bubbles:true}));
 byText('Modo foco').click();await wait(100);const focus=metrics();assert(getComputedStyle(q('#desknav33')).display==='none'&&focus.flow.w>initial.flow.w,'focus did not widen');byText('Sair do foco').click();await wait(120);
 const search=q('.nodepick41 input');search.value='ajuda';q('.nodepick41 button').click();await wait(80);assert(q('.inspector16 h3').textContent.includes('ajuda'),'search not selecting node');
 byText('Ir ao ativo').click();await wait(100);assert(q('.inspector16 h3').textContent.includes('saudacao'),'active navigation failed');
 byText('Enquadrar').click();await wait(100);const svg=q('.canvas16 svg').getBoundingClientRect(),cv=q('.canvas16').getBoundingClientRect();assert(svg.width<=cv.width+3&&svg.height<=cv.height+3,'fit did not frame graph');
 return {initial,first,editedDraft:true,undo:true,redo:true,historyPreserved:true,savedRevisionDelta:p.rev-beforeRev,swapped,focus,search:true,activeNavigation:true,fit:true,final:metrics()};
 })()`);
 fs.writeFileSync(path.join(logs,'r41-flow-proof.json'),JSON.stringify(evidence,null,2));
 await capture41(win,path.join(logs,'r41-flow-desktop.png'));
 win.setSize(1024,768);await new Promise(r=>setTimeout(r,350));await win.webContents.executeJavaScript("[...document.querySelectorAll('#panel button')].find(b=>b.textContent.trim()==='Enquadrar').click()");await new Promise(r=>setTimeout(r,250));
 const compact=await win.webContents.executeJavaScript(`(()=>{const q=s=>document.querySelector(s),r=s=>{const b=q(s).getBoundingClientRect();return{x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),right:Math.round(b.right),bottom:Math.round(b.bottom)}};return{viewport:[innerWidth,innerHeight],chat:r('.sim20'),flow:r('.flowworkspace16'),composer:r('.phonecompose20'),phone:r('.phone20'),composerUsable:(()=>{const x=q('.phonecompose20 input'),b=x.getBoundingClientRect();return document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)===x})(),canvas:r('.canvas16'),inspector:r('.inspector16')}})()`);
 if(compact.chat.right>compact.flow.x+2||compact.composer.bottom>compact.phone.bottom+2||!compact.composerUsable||compact.canvas.h<100||compact.inspector.h<85)throw Error('R41 compact viewport clips '+JSON.stringify(compact));
 fs.writeFileSync(path.join(logs,'r41-compact-proof.json'),JSON.stringify(compact,null,2));await capture41(win,path.join(logs,'r41-flow-1024.png'));
}
module.exports={validateR41};
