// Chat no WhatsApp pelo caminho OFICIAL: WhatsApp Business Platform (Cloud API da Meta). Node 18+, sem instalar nada.
// Precisa do .env preenchido (veja .env.exemplo e o LEIA-ME). Rodar:  node servidor.js
// A Meta chama  https://SEU-ENDERECO/webhook  a cada mensagem; este servidor responde pela API oficial.
'use strict';
const http = require('http');
const crypto = require('crypto');
const nucleo = require('./nucleo_servidor.js');

const PORTA = Number(process.env.PORTA || 3000);
const TOKEN = process.env.WHATSAPP_TOKEN || '';                 // token de acesso (de preferência de "usuário do sistema", permanente)
const PHONE_ID = process.env.WHATSAPP_PHONE_NUMBER_ID || '';    // id do número (não é o número em si)
const VERIFICA = process.env.VERIFY_TOKEN || '';                // palavra-senha que você inventa e repete no painel da Meta
const APP_SECRET = process.env.APP_SECRET || '';                // segredo do app: confere que a chamada veio mesmo da Meta
const VERSAO = process.env.GRAPH_VERSAO || 'v21.0';

if (!TOKEN || !PHONE_ID || !VERIFICA) console.warn('⚠ Falta preencher WHATSAPP_TOKEN, WHATSAPP_PHONE_NUMBER_ID e VERIFY_TOKEN no .env');

async function enviar(para, corpo) {
  const r = await fetch(`https://graph.facebook.com/${VERSAO}/${PHONE_ID}/messages`, {
    method: 'POST', headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(Object.assign({ messaging_product: 'whatsapp', recipient_type: 'individual', to: para }, corpo)),
  });
  if (!r.ok) console.error('Erro da Meta ao enviar:', r.status, await r.text());
}
const corta = (s, n) => String(s).replace(/^\+ /, '').slice(0, n);

// Manda cada resposta: até 3 opções = botões; até 10 = lista; mais que isso = texto numerado.
async function responderNoWhats(para, respostas) {
  for (const r of respostas) {
    const ops = r.opcoes || [];
    const texto = r.texto || ' ';
    if(texto.length>1024){for(let i=0;i<texto.length;i+=3500)await enviar(para,{type:'text',text:{body:texto.slice(i,i+3500)}});continue;}
    if (ops.length && ops.length <= 3) {
      await enviar(para, { type: 'interactive', interactive: { type: 'button', body: { text: texto }, action: { buttons: ops.map(o => ({ type: 'reply', reply: { id: corta(o.valor, 256), title: corta((o.numero?o.numero+'. ':'')+o.rotulo, 20) } })) } } });
    } else if (ops.length && ops.length <= 10) {
      await enviar(para, { type: 'interactive', interactive: { type: 'list', body: { text: texto }, action: { button: 'Ver opções', sections: [{ title: 'Opções', rows: ops.map(o => ({ id: corta(o.valor, 200), title: corta((o.numero?o.numero+'. ':'')+o.rotulo, 24) })) }] } } });
    } else if (ops.length) {
      await enviar(para, { type: 'text', text: { body: nucleo.comoTexto(para, [r]).slice(0, 4096) } });
    } else {
      await enviar(para, { type: 'text', text: { body: texto } });
    }
  }
}

function assinaturaValida(bruto, cab) {
  if (!APP_SECRET) return false;                                 // sem segredo configurado não dá para conferir (avise no LEIA-ME)
  const esperado = 'sha256=' + crypto.createHmac('sha256', APP_SECRET).update(bruto).digest('hex');
  try { return cab && crypto.timingSafeEqual(Buffer.from(cab), Buffer.from(esperado)); } catch (e) { return false; }
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/saude') { res.writeHead(200); return res.end('ok'); }
  if (url.pathname !== '/webhook') { res.writeHead(404); return res.end(); }
  // 1) verificação: a Meta chama uma vez quando você cadastra o webhook
  if (req.method === 'GET') {
    if (url.searchParams.get('hub.mode') === 'subscribe' && VERIFICA && url.searchParams.get('hub.verify_token') === VERIFICA) { res.writeHead(200); return res.end(url.searchParams.get('hub.challenge')); }
    res.writeHead(403); return res.end();
  }
  // 2) mensagens chegando
  if (req.method !== 'POST') { res.writeHead(405); return res.end(); }
  let bruto; try { bruto = await nucleo.lerCorpo(req,true); } catch (_) { res.writeHead(413); return res.end(); }
  if (!assinaturaValida(bruto, req.headers['x-hub-signature-256'])) { res.writeHead(401); return res.end(); }
  res.writeHead(200); res.end('EVENT_RECEIVED');                 // responde logo; a Meta reenvia se demorar
  try {
    const c = JSON.parse(bruto.toString('utf8') || '{}');
    for (const e of c.entry || []) for (const ch of e.changes || []) {
      for (const m of (ch.value && ch.value.messages) || []) {
        let texto = '';
        if (m.type === 'text') texto = m.text.body;
        else if (m.type === 'interactive') texto = (m.interactive.button_reply || m.interactive.list_reply || {}).id || '';
        else if (m.type === 'button') texto = m.button.text;
        else { await enviar(m.from, { type: 'text', text: { body: 'Por enquanto eu só entendo mensagens de texto. 🙂' } }); continue; }
        const rs = nucleo.responder(m.from, nucleo.traduzirNumero(m.from, texto), 'whatsapp',m.id);
        await responderNoWhats(m.from, rs);
      }
    }
  } catch (e) { console.error('erro ao tratar mensagem:', e.message); }
}).listen(PORTA, () => console.log(`Chat ${nucleo.dados.id} (WhatsApp) ouvindo na porta ${PORTA}. Webhook: /webhook`));
