// Chat no Instagram Direct e no Messenger pelo caminho OFICIAL da Meta (Messenger Platform / Instagram Messaging API).
// Node 18+, sem instalar nada. Precisa do .env preenchido (veja .env.exemplo e o LEIA-ME). Rodar:  node servidor.js
'use strict';
const http = require('http');
const crypto = require('crypto');
const nucleo = require('./nucleo_servidor.js');

const PORTA = Number(process.env.PORTA || 3001);
const PAGE_TOKEN = process.env.PAGE_ACCESS_TOKEN || '';         // token da Página do Facebook ligada à conta profissional do Instagram
const VERIFICA = process.env.VERIFY_TOKEN || '';
const APP_SECRET = process.env.APP_SECRET || '';
const VERSAO = process.env.GRAPH_VERSAO || 'v21.0';

if (!PAGE_TOKEN || !VERIFICA) console.warn('⚠ Falta preencher PAGE_ACCESS_TOKEN e VERIFY_TOKEN no .env');

async function enviar(para, mensagem) {
  const r = await fetch(`https://graph.facebook.com/${VERSAO}/me/messages?access_token=${encodeURIComponent(PAGE_TOKEN)}`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ recipient: { id: para }, messaging_type: 'RESPONSE', message: mensagem }),
  });
  if (!r.ok) console.error('Erro da Meta ao enviar:', r.status, await r.text());
}

// Respostas rápidas (quick replies): até 13 botões de até 20 letras. Mais que isso vira texto numerado.
async function responderNaMeta(para, respostas) {
  for (const r of respostas) {
    const ops = r.opcoes || [];
    const texto = r.texto || ' ';
    if(texto.length>1000){for(let i=0;i<texto.length;i+=950)await enviar(para,{text:texto.slice(i,i+950)});continue;}
    if (ops.length && ops.length <= 13) {
      await enviar(para, { text: texto, quick_replies: ops.map(o => ({ content_type: 'text', title: ((o.numero?o.numero+'. ':'')+String(o.rotulo).replace(/^\+ /, '')).slice(0,20), payload: String(o.valor).slice(0, 1000) })) });
    } else if (ops.length) {
      await enviar(para, { text: nucleo.comoTexto(para, [r]).slice(0, 1000) });
    } else {
      await enviar(para, { text: texto });
    }
  }
}

function assinaturaValida(bruto, cab) {
  if (!APP_SECRET) return false;
  const esperado = 'sha256=' + crypto.createHmac('sha256', APP_SECRET).update(bruto).digest('hex');
  try { return cab && crypto.timingSafeEqual(Buffer.from(cab), Buffer.from(esperado)); } catch (e) { return false; }
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/saude') { res.writeHead(200); return res.end('ok'); }
  if (url.pathname !== '/webhook') { res.writeHead(404); return res.end(); }
  if (req.method === 'GET') {
    if (url.searchParams.get('hub.mode') === 'subscribe' && VERIFICA && url.searchParams.get('hub.verify_token') === VERIFICA) { res.writeHead(200); return res.end(url.searchParams.get('hub.challenge')); }
    res.writeHead(403); return res.end();
  }
  if (req.method !== 'POST') { res.writeHead(405); return res.end(); }
  let bruto; try { bruto = await nucleo.lerCorpo(req,true); } catch (_) { res.writeHead(413); return res.end(); }
  if (!assinaturaValida(bruto, req.headers['x-hub-signature-256'])) { res.writeHead(401); return res.end(); }
  res.writeHead(200); res.end('EVENT_RECEIVED');
  try {
    const c = JSON.parse(bruto.toString('utf8') || '{}');                          // c.object = 'instagram' (Direct) ou 'page' (Messenger)
    const origem = c.object === 'instagram' ? 'instagram' : 'messenger';
    for (const e of c.entry || []) for (const ev of e.messaging || []) {
      if (!ev.message || ev.message.is_echo) continue;            // ignora as mensagens que a própria empresa mandou
      const de = ev.sender.id;
      const texto = (ev.message.quick_reply && ev.message.quick_reply.payload) || ev.message.text || '';
      if (!texto) { await enviar(de, { text: 'Por enquanto eu só entendo mensagens de texto. 🙂' }); continue; }
      await responderNaMeta(de, nucleo.responder(de, nucleo.traduzirNumero(de, texto), origem,ev.message.mid));
    }
  } catch (e) { console.error('erro ao tratar mensagem:', e.message); }
}).listen(PORTA, () => console.log(`Chat ${nucleo.dados.id} (Instagram/Messenger) ouvindo na porta ${PORTA}. Webhook: /webhook`));
