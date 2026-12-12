// Run on the deployment host only. No HTTP admin endpoint. Requires Node 22.13+.
'use strict';
const fs=require('fs'),path=require('path');
const core=require('./nucleo_servidor');
const [cmd,id]=process.argv.slice(2);
function out(x){console.log(JSON.stringify(x,null,2))}
if(cmd==='limpar'){core.cleanup();out({ok:true,scope:'registros ativos locais'})}
else if(cmd==='apagar'&&id){core.erase14(id);out({ok:true,scope:'registros ativos locais; cópias externas não incluídas'})}
else if(cmd==='fila'||['assumir','liberar'].includes(cmd)&&id){
 const file=path.join(__dirname,'sessoes.sqlite3');if(!fs.existsSync(file))throw Error('Ative persistência após autorização e inicie o servidor');
 const {DatabaseSync}=require('node:sqlite');const db=new DatabaseSync(file);try{db.exec('PRAGMA busy_timeout=5000');if(cmd==='fila'){out(db.prepare('SELECT person,ts,status FROM handoff ORDER BY ts LIMIT 200').all())}else{let r=cmd==='assumir'?db.prepare("UPDATE handoff SET status='assumido' WHERE person=?").run(id):db.prepare('DELETE FROM handoff WHERE person=?').run(id);out({alterados:r.changes,scope:'fila local; envie respostas humanas pelo canal oficial'})}}finally{db.close()}
}else{console.log('Uso: node operador_local.js fila | assumir ID | liberar ID | apagar ID | limpar');process.exitCode=1}
