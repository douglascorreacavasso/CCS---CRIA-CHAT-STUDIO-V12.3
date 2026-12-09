# -*- coding: utf-8 -*-
"""CRIA CHAT · manual do cliente em PDF (Claude, 02/12/2026).

Manual simples, para pessoa leiga: como o chat funciona, cada fala com o que ela faz e, ao lado, um espaço para o cliente
anotar como prefere (linhas para escrever à mão E campo que dá para digitar no próprio PDF), e uma página final para o cliente
mandar o modelo dele. Usa reportlab (já instalado no Python do PC).
"""
import os
import re
from datetime import datetime

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ACAO_LEIGO = {
    'so_texto': 'Só manda esta mensagem.',
    'mostrar_menu': 'Manda a mensagem e mostra os botões do menu (cardápio, horário, endereço, falar com atendente).',
    'listar_apresentacoes': 'Mostra os grupos do cardápio como botões para a pessoa escolher.',
    'listar_produtos': 'Mostra os itens do grupo escolhido, com preço.',
    'adicionar_item': 'Anota o item que a pessoa pediu e pergunta se quer mais alguma coisa.',
    'confirmar_pedido': 'Mostra o pedido com o total e pergunta se está certo.',
    'pedir_endereco': 'Pede o endereço de entrega. A próxima mensagem da pessoa vira o endereço.',
    'pedir_pagamento': 'Pergunta como a pessoa vai pagar.',
    'finalizar_pedido': 'Fecha o atendimento e dá um número para a pessoa.',
    'mostrar_horario': 'Mostra os horários de funcionamento.',
    'mostrar_endereco': 'Mostra o endereço da empresa.',
    'mostrar_contato': 'Mostra telefone, WhatsApp e redes sociais.',
    'encaminhar_humano': 'Avisa que uma pessoa da equipe vai atender.',
    'responder_faq': 'Mostra as perguntas frequentes e responde.',
    'abrir_link': 'Manda um link.',
    'agendar': 'Pergunta o dia e a hora e marca o horário.',
    'registrar_reclamacao': 'Pede para a pessoa contar o problema e gera um protocolo.',
    'coletar_contato': 'Pede nome e telefone para a equipe ligar depois.',
}

COR = HexColor('#4f5bd5')
COR_CLARA = HexColor('#eef0ff')
CINZA = HexColor('#5f6577')
LINHA = HexColor('#c9cdda')


def _fontes():
    pasta = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')
    try:
        pdfmetrics.registerFont(TTFont('Txt', os.path.join(pasta, 'segoeui.ttf')))
        pdfmetrics.registerFont(TTFont('TxtB', os.path.join(pasta, 'segoeuib.ttf')))
        return 'Txt', 'TxtB'
    except Exception:
        return 'Helvetica', 'Helvetica-Bold'


def sem_emoji(s):
    return re.sub(r'[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f\u200d]', '', str(s or '')).strip()


def quebrar(c, texto, fonte, tam, largura):
    linhas = []
    for par in sem_emoji(texto).split('\n'):
        atual = ''
        for w in par.split(' '):
            t = (atual + ' ' + w).strip()
            if c.stringWidth(t, fonte, tam) <= largura:
                atual = t
            else:
                if atual:
                    linhas.append(atual)
                atual = w
        linhas.append(atual)
    return linhas


def gerar(chat, caminho, cfg=None):
    cfg = cfg or {}
    F, FB = _fontes()
    W, H = A4
    M = 16 * mm
    c = canvas.Canvas(caminho, pagesize=A4)
    emp = ((chat.get('dados') or {}).get('empresa') or {}).get('nome') or chat.get('nome', '')
    c.setTitle(f"Manual do chat {chat['id']} - {emp}")
    c.setAuthor(cfg.get('assinatura', 'Douglas'))
    pag = [0]

    def rodape():
        pag[0] += 1
        c.setFont(F, 8.5); c.setFillColor(CINZA)
        c.drawString(M, 9 * mm, f"Chat {chat['id']} · {sem_emoji(emp)} · versão {chat.get('versao_atual', 1)}")
        c.drawRightString(W - M, 9 * mm, f"{cfg.get('assinatura', '')} · página {pag[0]}")

    def topo(titulo, sub=''):
        c.setFillColor(COR); c.rect(0, H - 28 * mm, W, 28 * mm, fill=1, stroke=0)
        c.setFillColor(white); c.setFont(FB, 19); c.drawString(M, H - 15 * mm, sem_emoji(titulo))
        if sub:
            c.setFont(F, 10.5); c.drawString(M, H - 22 * mm, sem_emoji(sub))
        return H - 38 * mm

    def texto(y, t, tam=11, fonte=None, cor=None, larg=None, entre=1.45):
        fonte = fonte or F
        c.setFont(fonte, tam); c.setFillColor(cor or HexColor('#1d2230'))
        for l in quebrar(c, t, fonte, tam, larg or (W - 2 * M)):
            c.drawString(M if larg is None else texto.x, y, l); y -= tam * entre
        return y
    texto.x = M

    # ---------- capa + como funciona
    y = topo('Como vai funcionar o seu chat', f"{emp} · chat {chat['id']} · {datetime.now():%d/%m/%Y}")
    tipo_nome = {'atendimento': 'atendimento e pedidos', 'sac': 'atendimento ao cliente (SAC)', 'agendamento': 'agendamento',
                 'vendas': 'vendas', 'faq': 'dúvidas', 'interno': 'equipe interna'}.get(chat.get('tipo'), chat.get('tipo'))
    y = texto(y, f"Olá! Este é o manual do chat de {tipo_nome} da {sem_emoji(emp)}. Ele explica, sem palavras difíceis, o que o chat vai responder.", 12)
    y -= 6
    passos = [
        ('1', 'A pessoa manda uma mensagem', 'Pode ser "oi", "quero pedir" ou uma pergunta. O chat responde na hora, de dia ou de noite.'),
        ('2', 'O chat mostra botões', 'Em vez de a pessoa escrever tudo, ela toca nas opções (por exemplo: Ver cardápio, Horários).'),
        ('3', 'O chat segue as falas deste manual', 'Cada fala tem um texto e uma tarefa. Você pode mudar qualquer texto: escreva ao lado.'),
        ('4', 'Quando precisa de uma pessoa', 'O chat avisa a sua equipe e a pessoa é atendida por alguém de verdade.'),
    ]
    for n, t, d in passos:
        c.setFillColor(COR_CLARA); c.roundRect(M, y - 17 * mm, W - 2 * M, 15 * mm, 4 * mm, fill=1, stroke=0)
        c.setFillColor(COR); c.circle(M + 8 * mm, y - 9.5 * mm, 5 * mm, fill=1, stroke=0)
        c.setFillColor(white); c.setFont(FB, 13); c.drawCentredString(M + 8 * mm, y - 11.2 * mm, n)
        c.setFillColor(HexColor('#1d2230')); c.setFont(FB, 11.5); c.drawString(M + 17 * mm, y - 7.5 * mm, t)
        c.setFont(F, 10); c.setFillColor(CINZA); c.drawString(M + 17 * mm, y - 13 * mm, sem_emoji(d)[:110])
        y -= 19 * mm
    y -= 2
    y = texto(y, 'Como usar este manual', 13, FB)
    y = texto(y, 'Leia cada fala nas próximas páginas. Se gostar, não precisa fazer nada. Se quiser outro jeito de falar, escreva no quadro "Como você prefere?" '
                 '(dá para escrever à mão depois de imprimir, ou clicar no quadro e digitar no próprio PDF). No final tem uma página para você mandar o seu modelo.', 10.5)
    d = chat.get('dados') or {}
    prods = d.get('produtos') or []
    if prods:
        y -= 4
        y = texto(y, 'O que o chat já sabe sobre a sua empresa', 13, FB)
        cats = {}
        for p in prods:
            cats.setdefault(p.get('categoria') or 'Geral', []).append(p)
        resumo = ' · '.join(f"{k}: {len(v)} itens" for k, v in cats.items())
        y = texto(y, f"{len(prods)} itens no cardápio ({resumo}).", 10.5)
        h = d.get('horarios') or []
        if h:
            y = texto(y, 'Horários: ' + '; '.join(x.get('texto') or '' for x in h), 10.5)
        ct = d.get('contatos') or {}
        if ct.get('endereco'):
            y = texto(y, 'Endereço: ' + ct['endereco'], 10.5)
        y = texto(y, 'Se algum preço ou horário estiver errado, anote na última página.', 10.5, cor=CINZA)
    rodape(); c.showPage()

    # ---------- uma caixa por fala
    falas = chat.get('falas') or []
    y = topo('As falas do chat', 'À esquerda: o que o chat diz hoje. À direita: como você prefere.')
    larg_esq = (W - 2 * M) * 0.52
    larg_dir = (W - 2 * M) - larg_esq - 6 * mm
    for i, f in enumerate(falas):
        linhas = quebrar(c, f.get('texto', ''), F, 10.5, larg_esq - 8 * mm)
        alt = max(44 * mm, (len(linhas) * 15 + 52))
        if y - alt < 18 * mm:
            rodape(); c.showPage(); y = topo('As falas do chat (continuação)')
        c.setStrokeColor(LINHA); c.setFillColor(HexColor('#ffffff'))
        c.roundRect(M, y - alt, W - 2 * M, alt, 3 * mm, fill=1, stroke=1)
        c.setFillColor(COR); c.setFont(FB, 12); c.drawString(M + 4 * mm, y - 7 * mm, f"{i + 1}. {sem_emoji(f.get('nome') or f.get('id'))}")
        c.setFillColor(COR_CLARA); c.roundRect(M + 4 * mm, y - 12 * mm - len(linhas) * 15 - 4, larg_esq - 4 * mm, len(linhas) * 15 + 8, 2.5 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor('#1d2230')); c.setFont(F, 10.5)
        yy = y - 12 * mm - 9
        for l in linhas:
            c.drawString(M + 7 * mm, yy, l); yy -= 15
        c.setFont(F, 9); c.setFillColor(CINZA)
        for l in quebrar(c, 'O que acontece: ' + ACAO_LEIGO.get(f.get('acao'), f.get('acao', '')), F, 9, larg_esq - 6 * mm):
            yy -= 3; c.drawString(M + 4 * mm, yy, l); yy -= 9
        if f.get('gatilhos'):
            gat = ', '.join(f['gatilhos'][:6])
            c.drawString(M + 4 * mm, yy - 3, sem_emoji(f'Aparece quando a pessoa escreve: {gat}')[:95])
        xd = M + larg_esq + 4 * mm
        c.setFillColor(COR); c.setFont(FB, 10); c.drawString(xd, y - 7 * mm, 'Como você prefere?')
        c.setStrokeColor(LINHA)
        topo_campo = y - 10 * mm
        n_lin = int((alt - 14 * mm) // (7 * mm))
        for k in range(n_lin):
            ly = topo_campo - (k + 1) * 7 * mm
            c.line(xd, ly, xd + larg_dir, ly)
        c.acroForm.textfield(name=f"fala_{f.get('id')}", tooltip=f"Como você prefere a fala {f.get('nome')}", x=xd, y=y - alt + 3 * mm,
                             width=larg_dir, height=alt - 14 * mm, borderWidth=0, fillColor=None, textColor=HexColor('#1d2230'),
                             fontSize=10, fieldFlags='multiline', forceBorder=False)
        y -= alt + 5 * mm
    rodape(); c.showPage()

    # ---------- modelo do cliente
    y = topo('Já tem um modelo? Mande aqui', 'Escreva do jeito que você quer. Nós copiamos exatamente.')
    y = texto(y, 'Se você já usa mensagens prontas (no WhatsApp, no balcão, no telefone), escreva abaixo. Dica: ponha o nome da fala e dois pontos. Exemplo:', 10.5)
    y = texto(y, 'Saudação: Oi! Aqui é a Bella Massa, a pizza mais quentinha do bairro!\nFechamento: Valeu! Seu pedido já foi pro forno.', 10.5, cor=COR)
    y -= 4
    c.setStrokeColor(LINHA); c.roundRect(M, 40 * mm, W - 2 * M, y - 40 * mm, 3 * mm, fill=0, stroke=1)
    k = y - 9 * mm
    while k > 44 * mm:
        c.line(M + 4 * mm, k, W - M - 4 * mm, k); k -= 8 * mm
    c.acroForm.textfield(name='modelo_do_cliente', tooltip='Escreva ou cole aqui o seu modelo', x=M + 2 * mm, y=41 * mm, width=W - 2 * M - 4 * mm,
                         height=y - 42 * mm, borderWidth=0, fillColor=None, fontSize=10.5, fieldFlags='multiline', forceBorder=False)
    c.setFont(FB, 11); c.setFillColor(HexColor('#1d2230'))
    c.drawString(M, 32 * mm, 'Como me devolver:')
    c.setFont(F, 10); c.setFillColor(CINZA)
    c.drawString(M, 26 * mm, '1) Escreva nos quadros (no papel ou no próprio PDF).  2) Salve o PDF ou tire foto das folhas.')
    c.drawString(M, 21 * mm, '3) Mande para mim pelo WhatsApp ou e-mail. Eu ajusto o chat e devolvo para você testar.')
    rodape(); c.showPage()
    c.save()
    return caminho
