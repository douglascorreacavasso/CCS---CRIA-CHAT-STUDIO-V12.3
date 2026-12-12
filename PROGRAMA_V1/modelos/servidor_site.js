// Servidor OPCIONAL do chat do site (Node 18+). O balão funciona sem ele; com ele, as conversas ficam gravadas
// em conversas.jsonl para o Cria Chat aprender. Também serve o próprio arquivo do balão e uma página de teste.
// Rodar:  node servidor.js      (porta 8080, ou PORTA=xxxx no .env)
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const nucleo = require('./nucleo_servidor.js');

const PORTA = Number(process.env.PORTA || 8080);
const ORIGENS = (process.env.ORIGENS_PERMITIDAS || 'http://127.0.0.1:'+PORTA);      // ex.: https://www.pizzaria.com.br

function cors(res) { res.setHeader('Access-Control-Allow-Origin', ORIGENS); res.setHeader('Access-Control-Allow-Headers', 'Content-Type'); res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS'); }
function json(res, cod, obj) { cors(res); res.writeHead(cod, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(obj)); }

http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (req.method === 'OPTIONS') { cors(res); res.writeHead(204); return res.end(); }
  try {
    if (url.pathname === '/saude') return json(res, 200, { ok: true, chat: nucleo.dados.id });
    if (url.pathname === '/registrar' && req.method === 'POST') {           // o balão manda a conversa inteira
      if(process.env.CRIA_CHAT_LOG_CONSENT!=='1')return json(res,403,{erro:'Registro de conversas desativado'});
      const c = JSON.parse(await nucleo.lerCorpo(req) || '{}');
      if(c.chat!==nucleo.dados.id||!Array.isArray(c.log)||typeof c.sessao!=='string')return json(res,400,{erro:'Registro inválido'});
      fs.appendFileSync(nucleo.LOG, JSON.stringify({ chat: nucleo.dados.id, origem: 'site', pessoa: c.sessao, sessao: c.sessao, quando: new Date().toISOString(), log: c.log || [] }) + '\n');
      return json(res, 200, { ok: true });
    }
    if (url.pathname === '/responder' && req.method === 'POST') {           // resposta pelo servidor (usado pelo conector de janela)
      const c = JSON.parse(await nucleo.lerCorpo(req) || '{}');
      const rs = nucleo.responder(String(c.pessoa || 'anonimo'), nucleo.traduzirNumero(String(c.pessoa || 'anonimo'), c.texto || ''), c.origem || 'api');
      return json(res, 200, { respostas: rs, texto: nucleo.comoTexto(String(c.pessoa || 'anonimo'), rs) });
    }
    const arq = url.pathname === '/' ? 'exemplo.html' : path.basename(url.pathname);
    const p = path.join(__dirname, arq);
    if (/\.(html|js)$/.test(arq) && fs.existsSync(p)) { cors(res); res.writeHead(200, { 'Content-Type': arq.endsWith('.js') ? 'text/javascript; charset=utf-8' : 'text/html; charset=utf-8' }); return res.end(fs.readFileSync(p)); }
    json(res, 404, { erro: 'não existe' });
  } catch (e) { json(res, 500, { erro: 'Falha interna' }); }
}).listen(PORTA, '127.0.0.1', () => console.log(`Chat ${nucleo.dados.id} no ar: http://localhost:${PORTA}  (Ctrl+C para parar)`));
