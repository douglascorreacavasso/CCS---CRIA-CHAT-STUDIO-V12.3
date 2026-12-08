// Núcleo comum dos servidores do Cria Chat (Node 18 ou mais novo, sem instalar nada).
// Guarda uma conversa por pessoa (id do WhatsApp, do Instagram ou da janela) e grava tudo em conversas.jsonl,
// que depois pode ser importado no programa Cria Chat (aba Aprendizado → Importar conversas).
'use strict';
const fs = require('fs');
const path = require('path');
const Motor = require('./motor.js');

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

function gravar(pessoa, estado, origem) {
  if(process.env.CRIA_CHAT_LOG_CONSENT!=='1')return; // deployment operator must establish lawful basis and notice
  try { fs.appendFileSync(LOG, JSON.stringify({ chat: dados.id, origem, pessoa, sessao: estado.id, quando: new Date().toISOString(), log: estado.log }) + '\n'); }
  catch (e) { console.error('não consegui gravar conversas.jsonl', e.message); }
}

// Devolve uma lista de respostas [{texto, opcoes}] para o texto que a pessoa mandou.
function responder(pessoa, texto, origem) {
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
    if (/^(oi|ola|bom dia|boa tarde|boa noite|menu|inicio)?$/.test(t)) { s.estado.log.unshift({ de: 'cliente', texto, quando: new Date().toISOString() }); return ini.respostas; }
    rs = ini.respostas;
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
  const ops = [];
  const partes = respostas.map(r => {
    let t = r.texto || '';
    if (r.opcoes && r.opcoes.length) {
      t += '\n' + r.opcoes.map(o => { ops.push(o); return `${ops.length}. ${o.rotulo.replace(/^\+ /, '')}`; }).join('\n');
    }
    return t.trim();
  }).filter(Boolean);
  ultimasOpcoes.set(pessoa, ops);
  if (ops.length) partes.push('(responda com o número da opção ou escreva)');
  return partes.join('\n\n');
}
function traduzirNumero(pessoa, texto) {
  const ops = ultimasOpcoes.get(pessoa) || [];
  const m = String(texto || '').trim().match(/^(\d{1,2})$/);
  if (m && ops[parseInt(m[1], 10) - 1]) return ops[parseInt(m[1], 10) - 1].valor;
  return texto;
}

function lerCorpo(req,raw=false) {
  return new Promise((ok, erro) => { const chunks = []; let size = 0; req.on('data', c => { size += c.length; if (size > 2e6) { erro(new Error('Corpo excede limite')); return; } chunks.push(c); }); req.on('end', () => ok(raw?Buffer.concat(chunks):Buffer.concat(chunks).toString('utf8'))); req.on('error', erro); req.on('aborted', () => erro(new Error('Requisição interrompida'))); });
}

module.exports = { dados, motor, responder, comoTexto, traduzirNumero, lerCorpo, gravar, LOG };
