'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
// Only the controlled live log is rewritten. Copies outside this folder require separate operator action.
function prune(file,cutoff,person){
 if(!fs.existsSync(file))return 0;
 const stat=fs.statSync(file);if(stat.size>64*1024*1024)throw Error('Log excede limite de manutenção; arquive e revise de forma segura');
 let keep=[],removed=0;
 for(const line of fs.readFileSync(file,'utf8').split(/\r?\n/)){if(!line.trim())continue;let row;try{row=JSON.parse(line)}catch{throw Error('Log inválido; revisão manual necessária')}
 const ts=Date.parse(row.quando);if((person!==undefined&&(String(row.pessoa)===person||String(row.sessao)===person))||Number.isFinite(ts)&&ts<cutoff)removed++;else keep.push(line);}
 if(removed){let tmp=file+'.'+crypto.randomUUID()+'.tmp';try{fs.writeFileSync(tmp,keep.length?keep.join('\n')+'\n':'',{mode:0o600});fs.renameSync(tmp,file)}finally{if(fs.existsSync(tmp))fs.unlinkSync(tmp)}}return removed;
}
module.exports={prune};
