// Núcleo comum dos servidores do Cria Chat (Node 18 ou mais novo, sem instalar nada).
// Guarda uma conversa por pessoa (id do WhatsApp, do Instagram ou da janela) e grava tudo em conversas.jsonl,
// que depois pode ser importado no programa Cria Chat (aba Aprendizado → Importar conversas).
'use strict';
const fs = require('fs');
const path = require('path');
const Motor = require('./motor.js');
const {prune}=require('./privacidade.js');

const PASTA = __dirname;
const dados = JSON.parse(fs.readFileSync(path.join(PASTA, 'dados_chat.json'), 'utf8'));
const motor = Motor.criar(dados);
const sessoes = new Map();            // id da pessoa -> { estado, ultimo }
const LOG = path.join(PASTA, 'conversas.jsonl');
const MINUTOS_SESSAO = 60;            // sem falar por 1 hora = conversa nova

function lerEnv() {                    // lê o arquivo .env (CHAVE=valor) sem precisar de biblioteca
  const p = path.join(PASTA, '.env');
  if (!fs.existsSync(p)) return;
  for (const l of fs.readFileSync(p, 'utf8').split(/\r?\n/)) {
    const m = l.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}
lerEnv();
let db=null;
const retention=Math.min(90,Math.max(1,Number(process.env.CRIA_CHAT_RETENTION_DAYS)||30))*86400000;
if(process.env.CRIA_CHAT_PERSIST_CONSENT==='1'){
 const {DatabaseSync}=require('node:sqlite');db=new DatabaseSync(path.join(PASTA,'sessoes.sqlite3'));
 db.exec(`PRAGMA busy_timeout=5000; PRAGMA journal_mode=WAL; PRAGMA secure_delete=ON; CREATE TABLE IF NOT EXISTS sessions(person TEXT PRIMARY KEY, data TEXT NOT NULL, ts INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS events(person TEXT NOT NULL, event TEXT NOT NULL, ts INTEGER NOT NULL, PRIMARY KEY(person,event)); CREATE TABLE IF NOT EXISTS handoff(person TEXT PRIMARY KEY, ts INTEGER NOT NULL, status TEXT NOT NULL CHECK(status IN ('pendente','assumido')));`);
}
function erase14(person){
 prune(LOG,Date.now()-retention,person);sessoes.delete(person);ultimasOpcoes.delete(person);
 if(db){db.exec('BEGIN IMMEDIATE');try{for(const table of ['sessions','events','handoff'])db.prepare('DELETE FROM '+table+' WHERE person=?').run(person);db.exec('COMMIT');db.exec('PRAGMA wal_checkpoint(TRUNCATE)')}catch(e){try{db.exec('ROLLBACK')}catch{}throw e}}
}
function cleanup(){const cutoff=Date.now()-retention;for(const [id,s] of sessoes)if(s.ultimo<cutoff){sessoes.delete(id);ultimasOpcoes.delete(id)}if(db)for(const table of ['sessions','events','handoff'])db.prepare('DELETE FROM '+table+' WHERE ts<?').run(cutoff);prune(LOG,cutoff);}
function persist14(person,s,event){if(!db)return;db.prepare('INSERT INTO sessions VALUES(?,?,?) ON CONFLICT(person) DO UPDATE SET data=excluded.data,ts=excluded.ts').run(person,JSON.stringify(s),Date.now());if(event)db.prepare('INSERT OR IGNORE INTO events VALUES(?,?,?)').run(person,event,Date.now())}
let lastCleanup=0;function maintain(){if(Date.now()-lastCleanup>60000){cleanup();lastCleanup=Date.now()}}
// No external delivery is claimed. An operator can inspect/assume/release the local queue.
function registerHandoff(person,result){if(db&&result.some(r=>r.resultado==='humano'||r.acao==='encaminhar_humano'))db.prepare("INSERT INTO handoff VALUES(?,?,'pendente') ON CONFLICT(person) DO NOTHING").run(person,Date.now())}



function gravar(pessoa, estado, origem) {
  if(db||process.env.CRIA_CHAT_LOG_CONSENT!=='1')return; // deployment operator must establish lawful basis and notice
  try { fs.appendFileSync(LOG, JSON.stringify({ chat: dados.id, origem, pessoa, sessao: estado.id, quando: new Date().toISOString(), log: estado.log }) + '\n'); }
  catch (e) { console.error('não consegui gravar conversas.jsonl', e.message); }
}

// Devolve uma lista de respostas [{texto, opcoes}] para o texto que a pessoa mandou.
function responder(pessoa, texto, origem, event) {
  pessoa=String(pessoa);event=typeof event==='string'&&event.length<=512?event:null;
  if(Motor.norm(texto)==='apagar meus dados'){erase14(pessoa);return [{texto:'Sessão, eventos e registros ativos locais deste atendimento removidos. Cópias externas precisam de revisão pela empresa.',opcoes:[]}];}
  maintain();
  if(db){db.exec('BEGIN IMMEDIATE');try{
   if(event&&db.prepare('SELECT 1 FROM events WHERE person=? AND event=?').get(pessoa,event)){db.exec('COMMIT');return []}
   // Refresh from durable state, not stale process cache. Expired entries are not revived.
   const row=db.prepare('SELECT data,ts FROM sessions WHERE person=?').get(pessoa);sessoes.delete(pessoa);ultimasOpcoes.delete(pessoa);
   if(row&&row.ts>=Date.now()-retention){const s=JSON.parse(row.data);s.ultimo=row.ts;sessoes.set(pessoa,s);if(s.ops)ultimasOpcoes.set(pessoa,s.ops)}
   const h=db.prepare('SELECT status FROM handoff WHERE person=?').get(pessoa);
   let result;if(h){result=[{texto:'Seu atendimento está na fila local da equipe. Aguarde a revisão humana.',opcoes:[]}];if(event)db.prepare('INSERT OR IGNORE INTO events VALUES(?,?,?)').run(pessoa,event,Date.now());}else{result=responderCore(pessoa,texto,origem);let sess=sessoes.get(pessoa);if(sess){sess.ops=result.flatMap(r=>r.opcoes||[]);persist14(pessoa,sess,event)}registerHandoff(pessoa,result)}
   db.exec('COMMIT');return result;
  }catch(e){db.exec('ROLLBACK');sessoes.delete(pessoa);ultimasOpcoes.delete(pessoa);throw e}}

  return responderCore(pessoa,texto,origem);
}
function responderCore(pessoa, texto, origem) {
  const agora = Date.now();
  for (const [id, sess] of sessoes) { if (agora - sess.ultimo > MINUTOS_SESSAO * 60000) { gravar(id, sess.estado, sess.origem); sessoes.delete(id); ultimasOpcoes.delete(id); } }
  if (!sessoes.has(pessoa) && sessoes.size >= 5000) throw new Error("Limite de sessões atingido");
  let s = sessoes.get(pessoa);
  if (s && agora - s.ultimo > MINUTOS_SESSAO * 60000) { gravar(pessoa, s.estado, origem); s = null; }
  let rs = [];
  if (!s) {
    const ini = motor.inicio();
    s = { estado: ini.estado, ultimo: agora, origem };
    sessoes.set(pessoa, s);
    const t = Motor.norm(texto);
    if (/^(oi|ola|bom dia|boa tarde|boa noite|menu|inicio)?$/.test(t)||/^(?:opcao |numero |item )?\d{1,3}[.)]?$/.test(t)) { s.estado.log.unshift({ de: 'cliente', texto, quando: new Date().toISOString() }); return ini.respostas; }
    // A direct first question receives the actual answer, not a stale menu first.
    rs = [];
  }
  s.ultimo = agora;
  const r = motor.responder(s.estado, texto);
  s.estado = r.estado;
  if (r.respostas.some(x => x.resultado)) gravar(pessoa, s.estado, origem);
  return rs.concat(r.respostas);
}

// Para plataformas sem botões clicáveis: transforma as opções em lista numerada e entende "1", "2"…
const ultimasOpcoes = new Map();
function comoTexto(pessoa, respostas) {
  // Numbered text is produced by the shared motor, once only.
  return respostas.map(r=>String(r.texto||'').trim()).filter(Boolean).join('\n\n');
}
function traduzirNumero(pessoa, texto) {
  // Translation must use the current persisted engine state, not stale channel cache.
  return texto;
}

function lerCorpo(req,raw=false) {
  return new Promise((ok, erro) => { const chunks = []; let size = 0; req.on('data', c => { size += c.length; if (size > 2e6) { erro(new Error('Corpo excede limite')); return; } chunks.push(c); }); req.on('end', () => ok(raw?Buffer.concat(chunks):Buffer.concat(chunks).toString('utf8'))); req.on('error', erro); req.on('aborted', () => erro(new Error('Requisição interrompida'))); });
}

module.exports = { dados, motor, responder, comoTexto, traduzirNumero, lerCorpo, gravar, LOG, erase14, cleanup };
