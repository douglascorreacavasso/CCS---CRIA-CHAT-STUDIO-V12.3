// CRIA CHAT · motor de conversa (Claude, 02/12/2026, para o doug).
// Um motor só, sem biblioteca externa, usado em TODOS os lugares:
//   - na tela «Testar» do programa (navegador),
//   - no balão do site (arquivo .js único),
//   - no programa do Windows (CHAT.html),
//   - nos servidores Node do WhatsApp, Instagram/Messenger e do conector de janela.
// Funciona por regras: gatilhos das falas, nomes dos produtos, categorias, perguntas frequentes
// e frases aprendidas no grafo. Nada de modelo de linguagem externo.
(function (raiz, fabrica) {
  if (typeof module === 'object' && module.exports) module.exports = fabrica();
  else raiz.CriaChatMotor = fabrica();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ---------- catálogo das ações que uma fala pode executar
  var ACOES = {
    so_texto: 'Só mostra o texto da fala',
    mostrar_menu: 'Mostra o menu principal com botões',
    listar_apresentacoes: 'Mostra as apresentações (grupos do cardápio/serviços) como botões',
    listar_produtos: 'Mostra os itens de uma categoria com preço',
    adicionar_item: 'Anota o item que a pessoa pediu',
    confirmar_pedido: 'Mostra o pedido com o total e pergunta se está certo',
    pedir_endereco: 'Pede o endereço de entrega (a próxima resposta vira o endereço)',
    pedir_pagamento: 'Pergunta a forma de pagamento',
    finalizar_pedido: 'Fecha o pedido e gera o número',
    mostrar_horario: 'Mostra os horários de funcionamento',
    mostrar_endereco: 'Mostra o endereço da empresa',
    mostrar_contato: 'Mostra telefone, WhatsApp, e-mail e redes',
    encaminhar_humano: 'Chama uma pessoa da equipe',
    responder_faq: 'Responde uma pergunta frequente',
    abrir_link: 'Manda um link (campo «link» da fala)',
    agendar: 'Pede dia e hora e registra o agendamento',
    registrar_reclamacao: 'Pede a descrição do problema e gera um protocolo',
    coletar_contato: 'Pede nome e telefone da pessoa (vira contato de venda)'
  };

  var NUMEROS = { um: 1, uma: 1, dois: 2, duas: 2, tres: 3, quatro: 4, cinco: 5, seis: 6, sete: 7, oito: 8, nove: 9, dez: 10, meia: 0.5 };
  var PARADAS = ('a o as os de da do das dos e em no na nos nas um uma uns umas para pra pro por com sem que qual quais quero queria gostaria ' +
    'me eu voce vc tem tem tem ai la isso esse essa este esta ola oi bom boa dia tarde noite favor por por gostaria pode poderia mais').split(' ');
  var PARADA = {}; PARADAS.forEach(function (p) { PARADA[p] = 1; });

  function norm(s) {
    return String(s == null ? '' : s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[^a-z0-9#:@.\- ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }
  function palavras(s) { return norm(s).split(' ').filter(function (w) { return w && !PARADA[w] && w.length > 1; }); }
  function raizP(w) { return w.replace(/(oes|aes|ais|eis|is|es|s)$/, '').slice(0, 7); }
  function moeda(v) { var n = Number(v) || 0; return 'R$ ' + n.toFixed(2).replace('.', ','); }
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }

  function criar(chat) {
    chat = chat || {};
    var dados = chat.dados || {};
    var empresa = dados.empresa || {};
    var produtos = (dados.produtos || []).filter(function (p) { return p && p.nome; });
    var falas = chat.falas || [];
    var faq = dados.faq || [];
    var aprendidas = chat.frases_aprendidas || {};
    var tipo = chat.tipo || 'atendimento';

    var falaPorId = Object.create(null); falas.forEach(function (f) { falaPorId[f.id] = f; });
    function falaPorAcao(a) { for (var i = 0; i < falas.length; i++) if (falas[i].acao === a) return falas[i]; return null; }
    function categorias() {
      var c = (dados.categorias || []).slice();
      produtos.forEach(function (p) { if (p.categoria && c.indexOf(p.categoria) < 0) c.push(p.categoria); });
      return c;
    }
    function apresentacoes() {
      var ap = (chat.apresentacoes || []).filter(function (a) { return a && a.titulo; });
      if (ap.length) return ap;
      return categorias().map(function (c) { return { titulo: c, categoria: c }; });
    }
    function produtosDe(ap) {
      if (ap.itens && ap.itens.length) return produtos.filter(function (p) { return ap.itens.indexOf(p.id) >= 0; });
      var c = norm(ap.categoria || ap.titulo);
      return produtos.filter(function (p) { return norm(p.categoria) === c; });
    }
    function textoHorarios() {
      var h = dados.horarios || [];
      if (!h.length) return 'consulte a equipe';
      return h.map(function (x) { return x.texto || ((x.dias || '') + ' ' + (x.abre || '') + (x.fecha ? ' às ' + x.fecha : '')); }).join('\n');
    }
    function ctt() { return dados.contatos || {}; }
    function extras() { return dados.extras || {}; }
    function pagamentos12(){return String(extras().pagamento||'Combinar com a equipe').split(/,| e | ou |\//).map(function(x){return x.trim();}).filter(Boolean).slice(0,12);}
    function limpar12(est){est.pedido=[];est.dados={};est.numero=null;est.confirmado=false;est.finalizado=false;est.etapa=null;est.flow10=null;est.flowVars12={};}
    function totalPedido(est) { return (est.pedido || []).reduce(function (s, i) { return s + (Number(i.preco) || 0) * (i.qtd || 1); }, 0) + (Number(extras().taxa_entrega) || 0) * ((est.pedido || []).length ? 1 : 0); }
    function textoPedido(est) {
      return (est.pedido || []).map(function (i) { return '• ' + (i.qtd || 1) + 'x ' + i.nome + (i.tamanho ? ' (' + i.tamanho + ')' : '') + ' — ' + moeda((i.preco || 0) * (i.qtd || 1)); }).join('\n') || '(vazio)';
    }
    function preencher(txt, est, extra) {
      var c = ctt(), e = extras();
      var vars = {
        empresa: empresa.nome || chat.nome || 'nossa empresa', horarios: textoHorarios(), endereco: c.endereco || empresa.endereco || '',
        telefone: c.telefone || '', whatsapp: c.whatsapp || c.telefone || '', email: c.email || '', instagram: c.instagram || '', site: c.site || '',
        pagamento: e.pagamento || 'condições a confirmar com a equipe', taxa: e.taxa_entrega != null && e.taxa_entrega !== '' ? moeda(e.taxa_entrega) : 'a combinar',
        tempo: e.tempo_entrega || 'o tempo de sempre', pedido: textoPedido(est), total: moeda(totalPedido(est)),
        numero: est.numero || '', protocolo: est.protocolo || '', nome_cliente: (est.dados && est.dados.nome) || '',
        endereco_entrega: (est.dados && est.dados.endereco) || '', agendamento: (est.dados && est.dados.agendamento) || ''
      };
      for (var k in (extra || {})) vars[k] = extra[k];
      return String(txt || '').replace(/\{(\w+)\}/g, function (m, k) { return vars[k] != null ? vars[k] : m; });
    }
    function menu() {
      var op = [];
      var temProd = produtos.length > 0;
      if (temProd) op.push({ rotulo: tipo === 'agendamento' ? 'Ver serviços' : tipo === 'atendimento' ? 'Ver cardápio' : 'Ver produtos', valor: '#acao:listar_apresentacoes' });
      if (tipo === 'atendimento' && temProd) op.push({ rotulo: 'Fazer pedido', valor: '#acao:listar_apresentacoes' });
      if (tipo === 'agendamento') op.push({ rotulo: 'Agendar', valor: '#acao:agendar' });
      if (tipo === 'sac') op.push({ rotulo: 'Registrar problema', valor: '#acao:registrar_reclamacao' });
      if (tipo === 'vendas') op.push({ rotulo: 'Quero ser contatado', valor: '#acao:coletar_contato' });
      if (faq.length) op.push({ rotulo: 'Dúvidas frequentes', valor: '#faq' });
      if ((dados.horarios || []).length) op.push({ rotulo: 'Horários', valor: '#acao:mostrar_horario' });
      if (ctt().endereco || empresa.endereco) op.push({ rotulo: 'Endereço', valor: '#acao:mostrar_endereco' });
      op.push({ rotulo: 'Falar com atendente', valor: '#acao:encaminhar_humano' });
      if(chat.flow_v10)op.push({rotulo:'Guia de atendimento',valor:'#v10start'});
      return op;
    }

    // ---------- monta a resposta de uma fala (texto + botões) conforme a ação
    function executar(fala, est, ctx) {
      ctx = ctx || {};
      var acao = (fala && fala.acao) || ctx.acao || 'so_texto';
      var r = { texto: '', opcoes: [], fala: fala ? fala.id : null, acao: acao };
      var base = fala ? fala.texto : '';
      switch (acao) {
        case 'mostrar_menu': r.opcoes = menu(); break;
        case 'listar_apresentacoes':
          r.opcoes = apresentacoes().map(function (a) { return { rotulo: a.titulo, valor: '#ap:' + a.titulo }; });
          if (!r.opcoes.length) base = (base ? base + '\n' : '') + 'Ainda não temos itens cadastrados.';
          break;
        case 'listar_produtos': {
          var ap = ctx.apresentacao || apresentacoes()[0] || { titulo: '' };
          var itens = produtosDe(ap);
          base = preencher(base || 'Aqui estão as opções de {categoria}:', est, { categoria: ap.titulo });
          base += '\n' + itens.map(function (p) { return '• ' + p.nome + (p.preco != null && p.preco !== '' ? ' — ' + moeda(p.preco) : '') + (p.descricao ? '\n   ' + p.descricao : ''); }).join('\n');
          if (ap.texto) base += '\n' + ap.texto;
          r.opcoes = itens.slice(0, 12).map(function (p) { return { rotulo: (tipo === 'atendimento' ? '+ ' : '') + p.nome, valor: '#add:' + p.id }; });
          r.opcoes.push({ rotulo: 'Voltar ao menu', valor: '#acao:mostrar_menu' });
          r.texto = base; return r;
        }
        case 'adicionar_item': {
          var p = ctx.produto; if (!p) break;
          if (tipo === 'agendamento') { est.dados.servico = p.nome; est.pedido = [{ id: p.id, nome: p.nome, preco: p.preco, qtd: 1 }]; return executar(falaPorAcao('agendar') || { acao: 'agendar', texto: 'Ótimo! Para qual dia e horário você quer marcar {item}?' }, est, { item: p.nome }); }
          if (est.finalizado) { est.pedido = []; est.dados = {}; est.numero = null; est.finalizado = false; est.confirmado = false; }
          var preco = p.preco; var tam = ctx.tamanho || null;
          if (tam && p.tamanhos) { for (var i = 0; i < p.tamanhos.length; i++) if (norm(p.tamanhos[i].nome) === norm(tam)) preco = p.tamanhos[i].preco; }
          est.confirmado = false; est.pedido.push({ id: p.id, nome: p.nome, preco: Number(preco) || 0, qtd: ctx.qtd || 1, tamanho: tam });
          base = preencher(base || 'Anotei: {item}. Quer mais alguma coisa?', est, { item: (ctx.qtd || 1) + 'x ' + p.nome + (tam ? ' (' + tam + ')' : ''), preco: moeda(preco) });
          r.opcoes = [{ rotulo: 'Ver mais opções', valor: '#acao:listar_apresentacoes' }, { rotulo: 'Fechar pedido', valor: '#acao:confirmar_pedido' }];
          r.texto = base; return r;
        }
        case 'confirmar_pedido':
          if (est.finalizado || !est.pedido.length) { r.texto = 'Seu pedido ainda está vazio. Quer ver as opções?'; r.opcoes = [{ rotulo: 'Ver opções', valor: '#acao:listar_apresentacoes' }]; return r; }
          est.etapa = 'confirmar';
          r.opcoes = [{ rotulo: 'Sim, está certo', valor: 'sim' }, { rotulo: 'Quero mudar', valor: '#limpar' }];
          break;
        case 'pedir_endereco': if (!est.pedido.length || !est.confirmado) { r.texto = 'Confirme um pedido primeiro.'; r.opcoes = menu(); return r; } est.etapa = 'endereco'; break;
        case 'pedir_pagamento': if (!est.confirmado || !est.dados.endereco) { r.texto = 'Confirme o pedido e informe o endereço primeiro.'; r.opcoes = menu(); return r; } est.etapa = 'pagamento';
          r.opcoes = pagamentos12().map(function (s) { return { rotulo: s, valor: s }; });
          break;
        case 'finalizar_pedido':
          if(est.finalizado){r.texto='O pedido já foi registrado. Abra um novo pedido para continuar.';r.opcoes=menu();return r;}
          if (tipo === 'atendimento' && (!est.confirmado || !est.pedido.length || !est.dados.endereco || (falaPorAcao('pedir_pagamento') && !est.dados.pagamento))) { r.texto = 'Pedido incompleto: confirme os itens, endereço e pagamento.'; r.opcoes = menu(); return r; }
          est.numero = est.numero || ('P' + String(Date.now()).slice(-5)); est.etapa = null; est.finalizado = true;
          r.resultado = 'pedido_finalizado'; break;
        case 'mostrar_horario': case 'mostrar_endereco': case 'mostrar_contato':
          r.opcoes = [{ rotulo: 'Voltar ao menu', valor: '#acao:mostrar_menu' }]; break;
        case 'encaminhar_humano': r.resultado = 'humano'; break;
        case 'responder_faq':
          if (ctx.faq) { base = ctx.faq.resposta; }
          else { r.opcoes = faq.slice(0, 8).map(function (f, i) { return { rotulo: f.pergunta, valor: '#faq:' + i }; }); }
          break;
        case 'abrir_link': if (fala && fala.link) base = (base ? base + '\n' : '') + fala.link; break;
        case 'agendar': est.etapa = 'agendar_data'; break;
        case 'registrar_reclamacao': est.etapa = 'reclamacao'; break;
        case 'coletar_contato': est.etapa = 'contato'; break;
      }
      r.texto = preencher(base, est, ctx);
      return r;
    }

    function fala(acao, padrao) { return falaPorAcao(acao) || { id: acao, acao: acao, texto: padrao }; }

    // ---------- entende a frase: produto, categoria, fala por gatilho, faq, frase aprendida
    function acharProdutos(n) {
      var achados = [];
      var ws = palavras(n).map(raizP);
      produtos.forEach(function (p) {
        var pn = palavras(p.nome).map(raizP).filter(function (w) { return w.length > 2; });
        if (!pn.length) return;
        var bate = pn.filter(function (w) { return ws.indexOf(w) >= 0; }).length;
        var pontos = bate / pn.length;
        if (norm(n).indexOf(norm(p.nome)) >= 0) pontos = 1.5;
        // nome genérico de categoria (ex.: "pizza") não conta sozinho
        var cat = palavras(p.categoria || '').map(raizP);
        var soCat = pn.filter(function (w) { return ws.indexOf(w) >= 0 && cat.indexOf(w) < 0; }).length;
        if (pontos >= 0.6 && (soCat > 0 || pontos >= 1)) achados.push({ p: p, pontos: pontos });
      });
      achados.sort(function (a, b) { return b.pontos - a.pontos; });
      return achados;
    }
    function acharApresentacao(n) {
      var ws = palavras(n).map(raizP), melhor = null, mp = 0;
      apresentacoes().forEach(function (a) {
        var an = palavras(a.titulo).map(raizP); if (!an.length) return;
        var b = an.filter(function (w) { return ws.indexOf(w) >= 0; }).length / an.length;
        if (b > mp) { mp = b; melhor = a; }
      });
      return mp >= 0.5 ? melhor : null;
    }
    function acharFala(n) {
      var ws = palavras(n), wsr = ws.map(raizP), melhor = null, mp = 0;
      falas.forEach(function (f) {
        (f.gatilhos || []).forEach(function (g) {
          var gn = norm(g); if (!gn) return;
          var pts = 0;
          if ((' ' + norm(n) + ' ').indexOf(' ' + gn + ' ') >= 0) pts = 2 + gn.split(' ').length * 0.1;
          else {
            var gw = palavras(gn).map(raizP); if (!gw.length) return;
            var b = gw.filter(function (w) { return wsr.indexOf(w) >= 0; }).length / gw.length;
            if (b >= 1) pts = 1.5; else if (b >= 0.6) pts = b;
          }
          if (pts > mp) { mp = pts; melhor = f; }
        });
      });
      return mp >= 0.6 ? { fala: melhor, pontos: mp } : null;
    }
    function acharFaq(n) {
      var ws = palavras(n).map(raizP), melhor = null, mp = 0;
      faq.forEach(function (f) {
        var fw = palavras(f.pergunta).map(raizP).filter(function (w) { return w.length > 2; }); if (!fw.length) return;
        var b = fw.filter(function (w) { return ws.indexOf(w) >= 0; }).length / fw.length;
        if (b > mp) { mp = b; melhor = f; }
      });
      return mp >= 0.5 ? melhor : null;
    }
    function acharQtd(n) {
      var m = n.match(/(^|\s)(\d{1,2})(\s|x|$)/); if (m) return Math.max(1, parseInt(m[2], 10));
      var ws = n.split(' '); for (var i = 0; i < ws.length; i++) if (NUMEROS[ws[i]] >= 1) return NUMEROS[ws[i]];
      return 1;
    }
    function acharTamanho(n, p) {
      if (!p || !p.tamanhos) return null;
      var ws = ' ' + n + ' ';
      for (var i = 0; i < p.tamanhos.length; i++) {
        var t = norm(p.tamanhos[i].nome);
        if (ws.indexOf(' ' + t + ' ') >= 0 || (t.length === 1 && ws.indexOf(' tamanho ' + t + ' ') >= 0)) return p.tamanhos[i].nome;
      }
      if (/grande/.test(n)) for (i = 0; i < p.tamanhos.length; i++) if (/^(g|grande)$/i.test(p.tamanhos[i].nome)) return p.tamanhos[i].nome;
      if (/media|medio/.test(n)) for (i = 0; i < p.tamanhos.length; i++) if (/^(m|media|média)$/i.test(p.tamanhos[i].nome)) return p.tamanhos[i].nome;
      if (/pequen|broto/.test(n)) for (i = 0; i < p.tamanhos.length; i++) if (/^(p|pequena|broto)$/i.test(p.tamanhos[i].nome)) return p.tamanhos[i].nome;
      return null;
    }
    var PERGUNTA_PRECO = /(quanto|preco|valor|custa|sai por)/;
    var SIM = /^(s|sim|isso|certo|ok|pode|confirmo|confirma|correto|perfeito|isso mesmo|ta certo|esta certo|sim esta certo|sim, esta certo)\b/;
    var NAO = /^(n|nao|errado|mudar|quero mudar|cancela)\b/;

    function novoEstado() { return { etapa: null, pedido: [], dados: {}, numero: null, protocolo: null, log: [], id: uid(), inicio: new Date().toISOString() }; }

    function inicio(est) {
      est = est || novoEstado();
      var f13=chat.flow_v10;if(f13&&f13.auto_start===true){var n13=f13.nodes.find(function(x){return x.id===f13.start;});if(n13){est.flowVars12={};est.flow10=n13.type==='end'?null:n13.id;var r13={texto:n13.text,acao:'so_texto',fala:'v10_'+n13.id,opcoes:n13.options.map(function(o,i){return o.when?null:{rotulo:o.label,valor:'#v10:'+i};}).filter(Boolean)};est.log.push({de:'bot',texto:r13.texto,fala:r13.fala,acao:r13.acao,quando:new Date().toISOString()});return {respostas:[r13],estado:est};}}
      var r = executar(fala('mostrar_menu', 'Olá! Bem-vindo(a) à {empresa}. Como posso ajudar?'), est);
      var s = falas.filter(function (f) { return f.id === 'saudacao'; })[0];
      if (s) { r = executar(s, est); if (!r.opcoes.length) r.opcoes = menu(); }
      est.log.push({ de: 'bot', texto: r.texto, fala: r.fala, acao: r.acao, quando: new Date().toISOString() });
      return { respostas: [r], estado: est };
    }

    function responder(est, texto) {
      est = est || novoEstado();
      var bruto = String(texto || '').trim();
      var n = bruto.charAt(0) === '#' ? bruto.toLowerCase() : norm(bruto);
      est.log.push({ de: 'cliente', texto: bruto, quando: new Date().toISOString() });
      var rs = [];
      var info = { intencao: null, produtos: [] };
      function dizer(r) { if(chat.context_v10===true && !est.etapa && ['mostrar_horario','mostrar_endereco','mostrar_contato'].indexOf(r.acao)>=0)est.lastInfo10=r.acao; if(chat.tone_v10 && ['mostrar_horario','mostrar_endereco','mostrar_contato','responder_faq'].indexOf(r.acao)>=0){var prefix10={formal:'Com prazer. ',amigavel:'Claro! ',consultivo:'Posso ajudar com isso. ',objetivo:'',neutro:''};r.texto=(prefix10[chat.tone_v10]||'')+r.texto;} if(chat.personalidade==='formal' && r.fala==='nao_entendi') r.texto='Não consegui identificar sua solicitação. Por gentileza, escolha uma opção.'; if(chat.personalidade==='amigavel' && r.fala==='nao_entendi') r.texto='Vamos tentar de novo? Escolha uma opção abaixo.'; rs.push(r); est.log.push({ de: 'bot', texto: r.texto, fala: r.fala, acao: r.acao, resultado: r.resultado || null, quando: new Date().toISOString() }); if (!info.intencao) info.intencao = r.fala || r.acao; }
      function porAcao(a, ctx, padrao) { dizer(executar(fala(a, padrao), est, ctx)); }

      // V10: bounded informational flow, independent of commercial state.
      var flow10=chat.flow_v10, node10;
      function allowed12(o){return !o.when || (Object.prototype.hasOwnProperty.call(est.flowVars12||{},o.when.var) && est.flowVars12[o.when.var]===o.when.equals);}
      if (flow10 && !est.etapa && Array.isArray(flow10.nodes)) {
        if(n==='#v10start'||n===norm(flow10.trigger)){est.flowVars12={};node10=flow10.nodes.find(function(x){return x.id===flow10.start;});}
        else if(est.flow10 && !n.startsWith('#')){var cur13=flow10.nodes.find(function(x){return x.id===est.flow10;});var matches13=cur13?cur13.options.filter(function(o){return allowed12(o)&&norm(o.label)===n;}):[];if(matches13.length===1){var selected13=matches13[0];if(selected13.set){est.flowVars12=est.flowVars12||{};est.flowVars12[selected13.set.var]=selected13.set.value;}node10=flow10.nodes.find(function(x){return x.id===selected13.target;});}}
        else if(n.indexOf('#v10:')===0 && est.flow10){
          var current10=flow10.nodes.find(function(x){return x.id===est.flow10;});
          var opt10=current10 && current10.options[Number(n.slice(5))];
          if(/^#v10:[0-9]+$/.test(n)&&opt10&&allowed12(opt10)){if(opt10.set){est.flowVars12=est.flowVars12||{};est.flowVars12[opt10.set.var]=opt10.set.value;}node10=flow10.nodes.find(function(x){return x.id===opt10.target;});}
        }
        if(node10){est.flow10=node10.type==='end'?null:node10.id;dizer({texto:node10.text,acao:'so_texto',fala:'v10_'+node10.id,opcoes:node10.options.map(function(o,i){return allowed12(o)?{rotulo:o.label,valor:'#v10:'+i}:null;}).filter(Boolean)});return fim();}
        est.flow10=null;est.flowVars12={};
      }
      if(n==='#v10start'||n.indexOf('#v10:')===0){dizer({texto:'Opção de fluxo indisponível.',acao:'so_texto',opcoes:menu()});return fim();}
      if(chat.context_v10===true && !est.etapa && /^(repita por favor|pode repetir|e de novo)$/.test(n) && ['mostrar_horario','mostrar_endereco','mostrar_contato'].indexOf(est.lastInfo10)>=0 && falaPorAcao(est.lastInfo10)){porAcao(est.lastInfo10);return fim();}
      // V10 context: explicit read-only references only, never during transactions.
      if(chat.context_v10===true && !est.etapa && /^e (o endereco|a localizacao|o telefone|o contato|o horario|o expediente)$/.test(n)){
        var a10=/endereco|localizacao/.test(n)?'mostrar_endereco':/telefone|contato/.test(n)?'mostrar_contato':'mostrar_horario';
        if(falaPorAcao(a10)){porAcao(a10);return fim();}
      }
      // 1) botões
      if (n.indexOf('#acao:') === 0) { var a = n.slice(6); if (menu().some(function(o){return o.valor === n;}) || ['mostrar_menu','listar_apresentacoes','confirmar_pedido','coletar_contato'].indexOf(a)>=0 && (a !== 'coletar_contato' || tipo === 'vendas')) porAcao(a, {}, PADROES[a]); else dizer({texto:'Opção indisponível.',opcoes:menu(),acao:'so_texto'}); return fim(); }
      if (n.indexOf('#ap:') === 0) {
        var t = bruto.slice(4); var ap = apresentacoes().filter(function (x) { return x.titulo === t; })[0] || acharApresentacao(t);
        porAcao('listar_produtos', { apresentacao: ap }, PADROES.listar_produtos); return fim();
      }
      if (n.indexOf('#add:') === 0) {
        var id = bruto.slice(5); var p = produtos.filter(function (x) { return String(x.id) === id; })[0];
        if (p && (tipo === 'atendimento' || tipo === 'agendamento')) { info.produtos.push(p.nome); porAcao('adicionar_item', { produto: p }, PADROES.adicionar_item); } else if (p && tipo === 'vendas') { porAcao('coletar_contato', {}, PADROES.coletar_contato); } else dizer({texto:'Item indisponível para esta operação.',opcoes:menu(),acao:'so_texto'});
        return fim();
      }
      if (n === '#faq') { porAcao('responder_faq', {}, 'Escolha uma dúvida:'); return fim(); }
      if (n.indexOf('#faq:') === 0) { var f = faq[parseInt(n.slice(5), 10)]; if (f) porAcao('responder_faq', { faq: f }); return fim(); }
      if (n === '#limpar') { est.pedido = []; est.dados = {}; est.numero = null; est.finalizado = false; est.confirmado = false; est.etapa = null; dizer({ texto: 'Pronto, limpei o pedido. Vamos de novo?', opcoes: [{ rotulo: 'Ver opções', valor: '#acao:listar_apresentacoes' }], acao: 'so_texto', fala: null }); return fim(); }

      // 2) cancelar / menu em qualquer etapa
      if (/^(cancelar|cancela|cancelar pedido)$/.test(n)) { if(est.finalizado){dizer({texto:'Pedido já registrado. Fale com a equipe para solicitar cancelamento.',opcoes:menu(),acao:'so_texto'});return fim();}limpar12(est);dizer({texto:'Pedido pendente cancelado.',opcoes:menu(),acao:'so_texto'});return fim();}
      if (/^(menu|inicio|voltar)$/.test(n)) { est.etapa = null;est.confirmado=false; porAcao('mostrar_menu', {}, PADROES.mostrar_menu); return fim(); }

      // 3) etapas que esperam uma resposta
      if (est.etapa === 'confirmar') {
        if (/^(s|sim|isso|certo|ok|pode|confirmo|confirma|correto|perfeito|isso mesmo|ta certo|esta certo|sim esta certo|sim obrigado|sim obrigada)$/.test(n)) { est.confirmado = true; est.etapa = null; if (tipo === 'atendimento') porAcao('pedir_endereco', {}, PADROES.pedir_endereco); else porAcao('finalizar_pedido', {}, PADROES.finalizar_pedido); return fim(); }
        if (/^(n|nao|errado|mudar|quero mudar|cancela)$/.test(n)) { est.pedido = []; est.dados = {}; est.numero = null; est.finalizado = false; est.confirmado = false; est.etapa = null; porAcao('listar_apresentacoes', {}, 'Sem problema! Vamos montar de novo:'); return fim(); }
        dizer({texto:'Confirme com sim ou não.',opcoes:[{rotulo:'Sim',valor:'sim'},{rotulo:'Não',valor:'nao'}],acao:'confirmar_pedido'}); return fim();
      } else if (est.etapa === 'endereco') {
        if (n.length >= 6 && (/\d/.test(n)||/\bs\s*n\b/.test(n)) && !/^(nao|qual|como|quando|quanto|onde|pode|quero|me diga)\b/.test(n)) {
          est.dados.endereco = bruto; est.etapa = null;
          if (falaPorAcao('pedir_pagamento')) porAcao('pedir_pagamento'); else porAcao('finalizar_pedido', {}, PADROES.finalizar_pedido);
          return fim();
        }
        dizer({ texto: 'Pode me mandar o endereço completo (rua, número e bairro)?', opcoes: [], acao: 'pedir_endereco', fala: null }); return fim();
      } else if (est.etapa === 'pagamento') {
        var forma12=pagamentos12().find(function(x){return norm(x)===n;});
        if(!forma12){dizer({texto:'Escolha uma forma de pagamento cadastrada. Não envie números de cartão ou senhas.',opcoes:pagamentos12().map(function(x){return {rotulo:x,valor:x};}),acao:'pedir_pagamento'});return fim();}
        est.dados.pagamento = forma12; est.etapa = null; porAcao('finalizar_pedido', {}, PADROES.finalizar_pedido); return fim();
      } else if (est.etapa === 'agendar_data') {
        if (/\d/.test(n) || /(segunda|terca|quarta|quinta|sexta|sabado|domingo|amanha|hoje)/.test(n)) {
          est.dados.agendamento = bruto; est.etapa = null; est.numero = 'A' + String(Date.now()).slice(-5);
          var fz = falaPorAcao('finalizar_pedido');
          dizer(Object.assign(executar(fz || { id: 'confirmacao', acao: 'so_texto', texto: 'Agendado! ✅ {agendamento}. Número: {numero}. Até lá!' }, est), { resultado: 'agendado' }));
          return fim();
        }
        dizer({ texto: 'Qual dia e horário? (ex.: sexta 15h)', opcoes: [], acao: 'agendar', fala: null }); return fim();
      } else if (est.etapa === 'reclamacao') {
        est.dados.reclamacao = bruto; est.etapa = null; est.protocolo = 'PR' + String(Date.now()).slice(-6);
        var fp = falaPorAcao('finalizar_pedido');
        dizer(Object.assign(executar(fp || { id: 'protocolo', acao: 'so_texto', texto: 'Registrado. Seu protocolo é {protocolo}. Nossa equipe responde em breve.' }, est), { resultado: 'protocolo' }));
        return fim();
      } else if (est.etapa === 'contato') {
        est.dados.contato = bruto; est.dados.nome = bruto.split(/[,\-0-9]/)[0].trim(); est.etapa = null;
        var fc = falaPorAcao('finalizar_pedido');
        dizer(Object.assign(executar(fc || { id: 'lead', acao: 'so_texto', texto: 'Obrigado, {nome_cliente}! Vamos falar com você em breve.' }, est), { resultado: 'contato_coletado' }));
        return fim();
      }

      // V12: exact, explicitly reviewed aliases for informational FAQs only.
      var aliases12=chat.faq_aliases_v12||{};
      if(!est.etapa && Object.prototype.hasOwnProperty.call(aliases12,n)){
        var fq12=faq.find(function(f){return f.pergunta===aliases12[n];});
        if(fq12){porAcao('responder_faq',{faq:fq12});return fim();}
      }
      // V12.3: explicit catalogue question, never an order or consent.
      if (!est.etapa && n.charAt(0)!=='#' && /\bquais produtos (?:voces )?(?:vendem|oferecem)\b/.test(n) && !/\b(?:cancel\w*|pedid\w*|compr\w*|pag\w*|confirm\w*|descont\w*)\b/.test(n) && !Object.prototype.hasOwnProperty.call(aprendidas,n) && falaPorAcao('listar_apresentacoes')) {
        porAcao('listar_apresentacoes');return fim();
      }

      // V8: narrow, read-only conceptual generalization; no transaction inference.
      if (chat.inteligencia_v8 === true && !est.etapa && n.charAt(0) !== '#' && !acharProdutos(n).length && !PERGUNTA_PRECO.test(n) && !/\b(nao|nunca|sem|cancel\w*|pedid\w*|compr\w*|paga\w*|confirm\w*|reserv\w*|agend\w*)\b/.test(n) && !Object.prototype.hasOwnProperty.call(aprendidas,n)) {
        var concepts8 = {
          mostrar_horario: /\b(expediente|funcionamento|horarios?|abrem|abertos?|atendem|periodo de atendimento)\b/,
          mostrar_endereco: /\b(endereco|localizacao|localizad[ao]s?|qual a rua|em qual bairro|onde encontro|local de atendimento)\b/,
          mostrar_contato: /\b(telefone|whatsapp|numero comercial|numero para ligacao|como faco contato|posso ligar)\b/,
          listar_apresentacoes: /\b(catalogo|opcoes disponiveis|opcoes oferecem|o que vendem|quais produtos)\b/
        };
        var matches8=Object.keys(concepts8).filter(function(a){return concepts8[a].test(n)&&falaPorAcao(a);});
        if(matches8.length===1){dizer(executar(falaPorAcao(matches8[0]),est));info.metodo='v8_conceitos';return fim();}
      }

      // V7 opt-in: only informational actions; never infer commercial consent.
      if (chat.inteligencia_v7 === true && !est.etapa && n.charAt(0) !== '#') {
        var ctx7 = est.contexto_v7 || (est.contexto_v7 = {});
        var safe7 = {
          mostrar_horario: /\b(horarios?|expediente|funcionamento|abrem|fecham|abre|fecha|aberto)\b/,
          mostrar_endereco: /\b(endereco|localizacao|onde (fica|ficam|estao)|como (faco para )?chegar|qual rua)\b/,
          mostrar_contato: /\b(telefone|whatsapp|contato|email|instagram|numero para ligar|como ligar)\b/
        };
        var unsafe7 = /\b(nao|nunca|cancel\w*|compr\w*|pedid\w*|entrega|agend\w*|reserv\w*|confirm\w*|paga\w*|descont\w*|reclam\w*|quero mudar|sem)\b/;
        if (!unsafe7.test(n) && !acharProdutos(n).length && !PERGUNTA_PRECO.test(n) && !Object.prototype.hasOwnProperty.call(aprendidas,n)) {
          var found7 = Object.keys(safe7).filter(function(a){return safe7[a].test(n) && falaPorAcao(a);});
          if (!found7.length && /^(e (amanha|hoje|domingo|sabado|segunda|terca|quarta|quinta|sexta)|e no (domingo|sabado))\??$/.test(n) && ctx7.last === 'mostrar_horario' && ctx7.ttl>0) {
            // Do not assert opening on a particular day without a calendar.
            dizer({texto:'Confira os horários cadastrados abaixo; feriados e exceções precisam ser confirmados com a equipe.',opcoes:[],acao:'so_texto',fala:null});
            found7=['mostrar_horario'];
          }
          if (found7.length) {
            found7.forEach(function(a){dizer(executar(falaPorAcao(a),est));});
            ctx7.last=found7.length===1?found7[0]:null;ctx7.ttl=2;
            info.intencoes=found7.slice();info.metodo='v7_regras_conceituais';return fim();
          }
        }
        ctx7.ttl=Math.max(0,(ctx7.ttl||0)-1);
        // Explicit correction of the sole pending cart item, with confirmation reset.
        if(tipo==='atendimento' && /^(na verdade|mude|troque|altere)\b/.test(n) && /\b(grande|media|medio|pequena|pequeno|broto)\b/.test(n)) {
          if(est.finalizado || est.pedido.length!==1 || /\b(sem|nao|cancelar|dois|duas|mais|menos|e|com)\b/.test(n)) {
            dizer({texto:'Qual item você deseja alterar? Revise o pedido antes de confirmar.',opcoes:menu(),acao:'so_texto'});return fim();
          }
          var item7=est.pedido[0], prod7=produtos.find(function(p){return p.id===item7.id;});
          var size7=acharTamanho(n,prod7), variant7=prod7 && (prod7.tamanhos||[]).find(function(t){return t.nome===size7;});
          if(variant7 && typeof variant7.preco==='number' && Number.isFinite(variant7.preco)) {
            item7.tamanho=size7;item7.preco=variant7.preco;est.confirmado=false;
            dizer({texto:'Atualizei '+item7.nome+' para '+size7+'. Revise o pedido.',opcoes:[{rotulo:'Revisar pedido',valor:'#acao:confirmar_pedido'}],acao:'so_texto',fala:'alteracao_tamanho'});return fim();
          }
          dizer({texto:'Não encontrei esse tamanho. Escolha uma opção do catálogo.',opcoes:menu(),acao:'so_texto'});return fim();
        }
      }

      // 4) frase aprendida (grafo) vence o resto
      if (Object.prototype.hasOwnProperty.call(aprendidas,n) && falaPorId[aprendidas[n]]) { dizer(executar(falaPorId[aprendidas[n]], est)); return fim(); }

      // 5) produto citado
      var ps = produtos.length ? acharProdutos(n) : [];
      if (ps.length) {
        var prod = ps[0].p; info.produtos.push(prod.nome);
        if (PERGUNTA_PRECO.test(n) || tipo === 'faq' || tipo === 'interno') {
          var txt = prod.nome + ': ' + (prod.tamanhos && prod.tamanhos.length ? prod.tamanhos.map(function (t) { return t.nome + ' ' + moeda(t.preco); }).join(' · ') : moeda(prod.preco)) + (prod.descricao ? '\n' + prod.descricao : '');
          dizer({ texto: txt, opcoes: tipo === 'atendimento' || tipo === 'vendas' ? [{ rotulo: 'Quero este', valor: '#add:' + prod.id }, { rotulo: 'Ver mais', valor: '#acao:listar_apresentacoes' }] : [], acao: 'so_texto', fala: 'preco' });
          return fim();
        }
        if (tipo === 'atendimento' || tipo === 'agendamento') {
          if(/\b(nao|nunca|cancelar|cancela|retirar|remover)\b/.test(n)){dizer({texto:'Nenhum novo item foi adicionado. Confirme o que deseja alterar ou cancelar.',opcoes:menu(),acao:'so_texto'});return fim();}
          ps.slice(0, 3).forEach(function (x, i) {
            if (i > 0 && x.pontos < 1) return;
            porAcao('adicionar_item', { produto: x.p, qtd: i === 0 ? acharQtd(n) : 1, tamanho: acharTamanho(n, x.p) }, PADROES.adicionar_item);
          });
          return fim();
        }
        if (tipo === 'vendas') {
          dizer({ texto: prod.nome + (prod.preco ? ' — ' + moeda(prod.preco) : '') + (prod.descricao ? '\n' + prod.descricao : '') + '\nQuer que um vendedor fale com você?', opcoes: [{ rotulo: 'Quero sim', valor: '#acao:coletar_contato' }], acao: 'so_texto', fala: 'produto' });
          return fim();
        }
      }

      // 6) fala por gatilho
      var fg = acharFala(n);
      // 7) categoria
      var apc = acharApresentacao(n);
      if (apc && (!fg || fg.pontos < 2)) { porAcao('listar_produtos', { apresentacao: apc }, PADROES.listar_produtos); return fim(); }
      if (fg) { dizer(executar(fg.fala, est)); return fim(); }
      // 8) faq
      var fq = acharFaq(n);
      if (fq) { porAcao('responder_faq', { faq: fq }); return fim(); }
      // 9) não entendi
      var ne = falaPorId.nao_entendi || { id: 'nao_entendi', acao: 'mostrar_menu', texto: 'Desculpe, não entendi. Escolha uma opção:' };
      // V6: conservative fuzzy fallback, read-only intentions only.
      if (!/\b(nao|nunca|cancelar|sem)\b/.test(n)) {
        var safe = ['mostrar_horario','mostrar_endereco','mostrar_contato'];
        function edit(a,b) { var row=Array.from({length:b.length+1},(_,i)=>i); for(var i=1;i<=a.length;i++){var old=row[0];row[0]=i;for(var j=1;j<=b.length;j++){var prev=row[j];row[j]=Math.min(row[j]+1,row[j-1]+1,old+(a[i-1]===b[j-1]?0:1));old=prev;}}return row[b.length]; }
        var matches=falas.filter(function(f){return safe.indexOf(f.acao)>=0 && (f.gatilhos||[]).some(function(g){return palavras(g).some(function(w){return w.length>=5 && palavras(n).some(function(v){return v.length>=5 && edit(w,v)<=1;});});});});
        if(matches.length===1){dizer(executar(matches[0],est));return fim();}
      }
      var rn = executar(ne, est); rn.naoEntendeu = true; if (!rn.opcoes.length) rn.opcoes = menu(); dizer(rn);
      return fim();

      function fim() { return { respostas: rs, estado: est, info: info }; }
    }

    return { inicio: inicio, responder: responder, novoEstado: novoEstado, menu: menu, apresentacoes: apresentacoes, preencher: preencher };
  }

  var PADROES = {
    mostrar_menu: 'Como posso ajudar?', listar_produtos: 'Aqui estão as opções de {categoria}:', adicionar_item: 'Anotei: {item}. Quer mais alguma coisa?',
    confirmar_pedido: 'Seu pedido:\n{pedido}\nTotal: {total}\nEstá certo?', pedir_endereco: 'Qual o endereço de entrega?',
    pedir_pagamento: 'Como prefere pagar? ({pagamento})', finalizar_pedido: 'Pedido {numero} anotado! ✅ Chega em {tempo}. Obrigado!',
    mostrar_horario: 'Nosso horário:\n{horarios}', mostrar_endereco: 'Estamos em: {endereco}', mostrar_contato: 'Telefone: {telefone} · WhatsApp: {whatsapp}',
    encaminhar_humano: 'Vou chamar uma pessoa da equipe. Se preferir, ligue {telefone}.', listar_apresentacoes: 'Estas são as nossas opções:',
    agendar: 'Para qual dia e horário?', registrar_reclamacao: 'Conte o que aconteceu, por favor:', coletar_contato: 'Me passa seu nome e telefone, por favor?'
  };

  return { criar: criar, ACOES: ACOES, PADROES: PADROES, norm: norm, moeda: moeda, versao: '1.0' };
});
