// ---- balão de chat para site (parte visual). O emissor junta: motor.js + dados do chat + este arquivo = 1 arquivo .js só.
// Uso no site: <script src="criachat-CH-0001.js" defer></script>
// Opcional: data-servidor="https://seu-servidor" (manda as conversas para o servidor aprender), data-cor="#5b6cff", data-lado="esquerda", data-aberto="1"
(function () {
  'use strict';
  var DADOS = window.__CRIACHAT_DADOS;
  if (!DADOS || !window.CriaChatMotor) return;
  var script = document.currentScript || (function () { var s = document.querySelectorAll('script[src*="criachat"]'); return s[s.length - 1]; })() || {};
  var ds = (script && script.dataset) || {};
  var COR = ds.cor || DADOS.cor || '#5b6cff'; if(!/^#[0-9a-f]{6}$/i.test(COR)) COR='#5b6cff'; ds.lado=ds.lado||(DADOS.visual||{}).lado;
  var V=DADOS.visual||{}, W=Number.isInteger(V.width)&&V.width>=280&&V.width<=480?V.width:360, R=Number.isInteger(V.radius)&&V.radius>=0&&V.radius<=30?V.radius:16, DARK=V.theme==='escuro', AV=['💬','🤖','👋','☎'].indexOf(V.avatar)>=0?V.avatar:'💬';
  var SERVIDOR = ds.servidor || '';
  var CHAVE = 'criachat:' + DADOS.id;
  var motor = window.CriaChatMotor.criar(DADOS);
  var estado = null; // sessão em memória por padrão; evita retenção silenciosa de dados pessoais
  var consentimento=false;

  var css = '.cc-bt{position:fixed;bottom:20px;' + (ds.lado === 'esquerda' ? 'left' : 'right') + ':20px;width:60px;height:60px;border-radius:50%;border:0;cursor:pointer;background:' + COR + ';color:#fff;font-size:28px;box-shadow:0 6px 18px rgba(0,0,0,.25);z-index:2147483000}' +
    '.cc-pn{position:fixed;bottom:92px;' + (ds.lado === 'esquerda' ? 'left' : 'right') + ':20px;width:' + W + 'px;max-width:calc(100vw - 24px);height:520px;max-height:calc(100vh - 120px);display:none;flex-direction:column;background:#fff;color:#1d2230;border-radius:' + R + 'px;overflow:hidden;box-shadow:0 12px 40px rgba(0,0,0,.25);font:15px/1.4 system-ui,Segoe UI,Arial,sans-serif;z-index:2147483000}' +
    '.cc-pn.ab{display:flex}.cc-tp{background:' + COR + ';color:#fff;padding:12px 14px;display:flex;align-items:center;gap:10px}.cc-tp b{flex:1}.cc-tp button{background:transparent;border:0;color:#fff;font-size:20px;cursor:pointer}' +
    '.cc-ms{flex:1;overflow:auto;padding:12px;background:#f5f6fa;display:flex;flex-direction:column;gap:8px}.cc-m{max-width:85%;padding:8px 11px;border-radius:12px;white-space:pre-wrap;word-wrap:break-word}' +
    '.cc-m.bot{background:#fff;border:1px solid #e3e5ee;align-self:flex-start}.cc-m.eu{background:' + COR + ';color:#fff;align-self:flex-end}' +
    '.cc-op{display:flex;flex-wrap:wrap;gap:6px}.cc-op button{border:1px solid ' + COR + ';color:' + COR + ';background:#fff;border-radius:999px;padding:5px 11px;cursor:pointer;font:inherit;font-size:13.5px}' +
    '.cc-in{display:flex;gap:6px;padding:10px;border-top:1px solid #e3e5ee;background:#fff}.cc-in input{flex:1;border:1px solid #d5d8e3;border-radius:10px;padding:9px;font:inherit}.cc-in button{border:0;background:' + COR + ';color:#fff;border-radius:10px;padding:0 14px;cursor:pointer;font:inherit}' +
    '.cc-ass{font-size:11px;color:#8a90a2;text-align:center;padding:4px;background:#fff}';
  if(DARK)css+='.cc-pn,.cc-ms,.cc-in,.cc-ass{background:#18242a;color:#edf7fa}.cc-m.bot,.cc-op button,.cc-in input{background:#26373f;color:#edf7fa;border-color:#647984}.cc-ass{color:#d5e4e9}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var bt = document.createElement('button'); bt.className = 'cc-bt'; bt.setAttribute('aria-label', 'Abrir o chat'); bt.textContent = AV;
  var pn = document.createElement('div'); pn.className = 'cc-pn';
  pn.innerHTML = '<div class="cc-tp"><span>💬</span><b></b><button aria-label="Recomeçar" title="Recomeçar">↺</button><button aria-label="Fechar" title="Fechar">×</button></div><div class="cc-ms"></div>' +
    '<form class="cc-in"><input placeholder="Escreva aqui…" aria-label="Mensagem"><button>Enviar</button></form><div class="cc-ass">' + '</div>';
  pn.querySelector('.cc-tp span').textContent=AV;
  pn.querySelector('b').textContent = (DADOS.visual||{}).nome || (DADOS.dados && DADOS.dados.empresa && DADOS.dados.empresa.nome) || DADOS.nome || 'Atendimento';
  pn.querySelector('.cc-ass').textContent=DADOS.assinatura||''; document.body.appendChild(bt); document.body.appendChild(pn);
  var ms = pn.querySelector('.cc-ms'), inp = pn.querySelector('input');
  if(SERVIDOR){var aviso=document.createElement('label'),aceite=document.createElement('input');aceite.type='checkbox';aviso.style.cssText='font-size:11px;padding:8px;color:inherit;background:inherit';aviso.appendChild(aceite);aviso.appendChild(document.createTextNode(' Autorizo o envio desta conversa à equipe responsável.'));aceite.onchange=function(){consentimento=aceite.checked;};pn.insertBefore(aviso,pn.querySelector('.cc-ass'));}


  function guardar() { /* memória da sessão; não persiste dados pessoais no navegador */ }
  function enviarServidor() {
    if (!SERVIDOR || !estado || !consentimento) return;
    try { fetch(SERVIDOR.replace(/\/$/, '') + '/registrar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ chat: DADOS.id, sessao: estado.id, log: estado.log }) }); } catch (e) { }
  }
  function bolha(txt, quem) { var d = document.createElement('div'); d.className = 'cc-m ' + quem; d.textContent = txt; ms.appendChild(d); ms.scrollTop = ms.scrollHeight; }
  function mostrar(rs) {
    var velhas = ms.querySelectorAll('.cc-op'); for (var i = 0; i < velhas.length; i++) velhas[i].remove();
    rs.forEach(function (r) {
      if (r.texto) bolha(r.texto, 'bot');
      if (r.opcoes && r.opcoes.length) {
        var o = document.createElement('div'); o.className = 'cc-op';
        r.opcoes.forEach(function (op) { var b = document.createElement('button'); b.type = 'button'; b.textContent = (op.numero?op.numero+'. ':'')+op.rotulo; b.onclick = function () { falar(op.valor, op.numero?String(op.numero):op.rotulo); }; o.appendChild(b); });
        ms.appendChild(o); ms.scrollTop = ms.scrollHeight;
      }
    });
  }
  function falar(valor, mostrarComo) {
    if(window.CriaChatMotor.norm(valor)==='apagar meus dados'){
      var ref=estado&&estado.id;estado=null;consentimento=false;if(typeof aceite!=='undefined'&&aceite)aceite.checked=false;
      ms.replaceChildren();comecar(true);bolha(SERVIDOR?'Memória local apagada. Para excluir registros já enviados, solicite à empresa com a referência '+ref+'.':'Memória local apagada.', 'bot');return;
    }
    bolha(mostrarComo || valor, 'eu');
    var r = motor.responder(estado, valor); estado = r.estado; mostrar(r.respostas); guardar();
    if (r.respostas.some(function (x) { return x.resultado; })) enviarServidor();
  }
  function comecar(novo) {
    ms.innerHTML = '';
    if (novo || !estado) { var r = motor.inicio(); estado = r.estado; mostrar(r.respostas); guardar(); return; }
    estado.log.forEach(function (t) { if (t.texto) bolha(t.texto.indexOf('#') === 0 ? '✓' : t.texto, t.de === 'bot' ? 'bot' : 'eu'); });
    if (!estado.log.length) comecar(true); else mostrar([{ texto: '', opcoes: (estado.menu20||[]).map(function(o,i){return {...o,numero:i+1};}) }]);
  }
  bt.onclick = function () { pn.classList.toggle('ab'); if (pn.classList.contains('ab')) { if (!ms.childNodes.length) comecar(false); inp.focus(); } };
  var bts = pn.querySelectorAll('.cc-tp button');
  bts[0].onclick = function () { enviarServidor(); estado = null; comecar(true); };
  bts[1].onclick = function () { pn.classList.remove('ab'); enviarServidor(); };
  pn.querySelector('form').onsubmit = function (e) { e.preventDefault(); var t = inp.value.trim(); if (!t) return; inp.value = ''; falar(t); };
  window.addEventListener('beforeunload', enviarServidor);
  if (ds.aberto === '1') bt.onclick();
})();
