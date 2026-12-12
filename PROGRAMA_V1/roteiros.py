# -*- coding: utf-8 -*-
"""CRIA CHAT · roteiros (falas) padrão de cada tipo de chat e leitura do modelo colado pelo cliente (Claude, 02/12/2026)."""
import re
import unicodedata

TIPOS = {
    'atendimento': {'nome': 'Atendimento / pedidos', 'icone': '🍕', 'resumo': 'Mostra o cardápio ou os produtos, anota o pedido, pede endereço e pagamento. Foca nos produtos e nas apresentações, não em histórico.'},
    'sac': {'nome': 'SAC (suporte)', 'icone': '🛟', 'resumo': 'Recebe problemas e reclamações, gera protocolo, responde dúvidas e chama uma pessoa quando precisa.'},
    'agendamento': {'nome': 'Agendamento', 'icone': '📅', 'resumo': 'Mostra os serviços, pergunta dia e hora e registra o horário marcado (salão, clínica, oficina).'},
    'vendas': {'nome': 'Vendas', 'icone': '💼', 'resumo': 'Apresenta produtos, tira dúvidas e pega nome e telefone de quem quer comprar (contato de venda).'},
    'faq': {'nome': 'Dúvidas (FAQ)', 'icone': '❓', 'resumo': 'Só responde perguntas frequentes e mostra horários, endereço e contato.'},
    'interno': {'nome': 'Interno (equipe)', 'icone': '🏢', 'resumo': 'Para a equipe da empresa: procedimentos, contatos internos e respostas rápidas.'},
}


def f(id, nome, texto, acao, gatilhos=(), link=''):
    return {'id': id, 'nome': nome, 'texto': texto, 'acao': acao, 'gatilhos': list(gatilhos), 'link': link}


COMUNS_FIM = [
    f('horario', 'Horário', 'Nosso horário de funcionamento:\n{horarios}', 'mostrar_horario', ['horario', 'que horas abre', 'que horas fecha', 'aberto', 'funciona hoje', 'abre hoje']),
    f('endereco', 'Endereço', 'Estamos em: {endereco}', 'mostrar_endereco', ['endereco', 'onde fica', 'localizacao', 'onde voces ficam', 'como chegar']),
    f('contato', 'Contato', 'Telefone: {telefone}\nWhatsApp: {whatsapp}\nInstagram: {instagram}', 'mostrar_contato', ['telefone', 'contato', 'numero', 'instagram', 'email']),
    f('humano', 'Falar com uma pessoa', 'Vou chamar uma pessoa da equipe para falar com você. Se preferir, ligue {telefone}.', 'encaminhar_humano', ['atendente', 'humano', 'pessoa', 'falar com alguem', 'gerente', 'reclamar']),
    f('duvidas', 'Dúvidas frequentes', 'Escolha a sua dúvida:', 'responder_faq', ['duvida', 'pergunta', 'ajuda']),
    f('nao_entendi', 'Quando não entende', 'Desculpe, não entendi. 😅 Escolha uma das opções:', 'mostrar_menu', []),
]


def padrao(tipo):
    if tipo == 'atendimento':
        falas = [
            f('saudacao', 'Saudação', 'Olá! 👋 Bem-vindo(a) à {empresa}. Como posso ajudar?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'menu', 'opcoes']),
            f('apresentar_opcoes', 'Apresentar as opções', 'Estas são as nossas opções hoje. Toque em uma para ver:', 'listar_apresentacoes', ['cardapio', 'ver cardapio', 'o que tem', 'opcoes', 'sabores', 'quero pedir', 'fazer pedido', 'pedido']),
            f('mostrar_categoria', 'Mostrar uma categoria', 'Aqui estão as opções de {categoria}:', 'listar_produtos', []),
            f('item_anotado', 'Item anotado', 'Anotei: {item} ✅ Quer mais alguma coisa?', 'adicionar_item', []),
            f('confirmar_pedido', 'Confirmar o pedido', 'Seu pedido:\n{pedido}\nTaxa de entrega: {taxa}\nTotal: {total}\nEstá certo?', 'confirmar_pedido', ['fechar pedido', 'finalizar', 'so isso', 'e so', 'pode fechar', 'meu pedido']),
            f('pedir_endereco', 'Pedir o endereço', 'Qual o endereço de entrega? (rua, número e bairro)', 'pedir_endereco', ['entrega', 'entregar']),
            f('pagamento', 'Forma de pagamento', 'Como prefere pagar? Aceitamos {pagamento}.', 'pedir_pagamento', ['pagamento', 'pix', 'cartao']),
            f('fechamento', 'Fechamento', 'Pedido {numero} anotado! 🍕 Entrega: {tempo}. Endereço: {endereco_entrega}. Obrigado pela preferência!', 'finalizar_pedido', []),
        ]
    elif tipo == 'sac':
        falas = [
            f('saudacao', 'Saudação', 'Olá! Aqui é o atendimento da {empresa}. Em que posso ajudar?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'menu']),
            f('problema', 'Registrar problema', 'Sinto muito pelo transtorno. Conte o que aconteceu (com número do pedido, se tiver):', 'registrar_reclamacao', ['problema', 'reclamacao', 'defeito', 'nao chegou', 'atrasou', 'errado', 'troca', 'devolucao']),
            f('fechamento', 'Protocolo', 'Registrado! Seu protocolo é {protocolo}. A equipe verificará a solicitação.', 'finalizar_pedido', []),
        ]
    elif tipo == 'agendamento':
        falas = [
            f('saudacao', 'Saudação', 'Olá! 👋 Bem-vindo(a) à {empresa}. Quer agendar um horário?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'menu']),
            f('servicos', 'Mostrar serviços', 'Estes são os nossos serviços:', 'listar_apresentacoes', ['servicos', 'precos', 'o que voces fazem', 'tabela']),
            f('mostrar_categoria', 'Mostrar uma categoria', 'Opções de {categoria}:', 'listar_produtos', []),
            f('agendar', 'Pedir dia e hora', 'Ótimo! Para qual dia e horário você quer marcar?', 'agendar', ['agendar', 'marcar', 'horario livre', 'agenda', 'vaga']),
            f('fechamento', 'Confirmação', 'Solicitação de horário anotada: {agendamento}. Referência: {numero}. Aguarde confirmação da equipe.', 'finalizar_pedido', []),
        ]
    elif tipo == 'vendas':
        falas = [
            f('saudacao', 'Saudação', 'Olá! Que bom ter você aqui na {empresa}. Posso te mostrar nossos produtos?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'menu']),
            f('apresentar_opcoes', 'Apresentar produtos', 'Veja o que temos:', 'listar_apresentacoes', ['produtos', 'catalogo', 'o que voces vendem', 'precos', 'opcoes']),
            f('mostrar_categoria', 'Mostrar uma categoria', 'Opções de {categoria}:', 'listar_produtos', []),
            f('lead', 'Pegar contato', 'Me passa seu nome e telefone que a equipe comercial possa entrar em contato:', 'coletar_contato', ['comprar', 'orcamento', 'quero', 'interesse', 'vendedor', 'proposta']),
            f('fechamento', 'Agradecimento', 'Obrigado, {nome_cliente}! Sua solicitação de contato foi registrada. 😊', 'finalizar_pedido', []),
        ]
    elif tipo == 'interno':
        falas = [
            f('saudacao', 'Saudação', 'Olá, equipe {empresa}! Sobre o que é a sua dúvida?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'menu']),
        ]
    else:  # faq
        falas = [
            f('saudacao', 'Saudação', 'Olá! Aqui é a {empresa}. Qual a sua dúvida?', 'mostrar_menu', ['oi', 'ola', 'bom dia', 'boa tarde', 'boa noite', 'menu']),
        ]
    ids = {x['id'] for x in falas}
    return falas + [dict(x, gatilhos=list(x['gatilhos'])) for x in COMUNS_FIM if x['id'] not in ids]


def apresentacoes_padrao(dados):
    """Lista de apresentações (o que o bot mostra como "opções de hoje"): uma por categoria."""
    cats = list(dados.get('categorias') or [])
    for p in dados.get('produtos') or []:
        if p.get('categoria') and p['categoria'] not in cats:
            cats.append(p['categoria'])
    return [{'titulo': c, 'categoria': c, 'texto': '', 'itens': []} for c in cats if any(p.get('categoria') == c for p in dados.get('produtos') or [])]


def _n(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn').lower().strip()


SINONIMOS = {
    'saudacao': ['saudacao', 'boas vindas', 'boas-vindas', 'inicio', 'abertura', 'oi', 'primeira mensagem'],
    'apresentar_opcoes': ['opcoes', 'cardapio', 'menu', 'apresentar', 'produtos', 'catalogo'],
    'servicos': ['servicos', 'opcoes', 'tabela'],
    'confirmar_pedido': ['confirmar', 'confirmacao do pedido', 'resumo do pedido', 'conferir pedido'],
    'pedir_endereco': ['endereco de entrega', 'pedir endereco', 'entrega'],
    'pagamento': ['pagamento', 'forma de pagamento'],
    'fechamento': ['fechamento', 'despedida', 'final', 'encerramento', 'agradecimento', 'confirmacao'],
    'horario': ['horario', 'horarios', 'funcionamento'],
    'endereco': ['endereco', 'localizacao', 'onde fica'],
    'humano': ['atendente', 'humano', 'pessoa', 'transferir'],
    'nao_entendi': ['nao entendi', 'nao entendeu', 'erro', 'fora do roteiro'],
    'item_anotado': ['item anotado', 'anotado', 'adicionou'],
}


def ler_modelo(texto, falas):
    """Lê o modelo do cliente. Aceita blocos "Título: texto" (ou título numa linha e texto embaixo).
    Devolve a lista de trocas [{rotulo, texto, fala_id|None}] — o texto fica EXATAMENTE como o cliente escreveu."""
    blocos = []
    atual = None
    for linha in (texto or '').replace('\r', '').split('\n'):
        m = re.match(r'^\s*(?:\d+\s*[.)-]\s*)?([A-Za-zÀ-ú][\wÀ-ú /()-]{1,40}?)\s*[:=]\s*(.*)$', linha)
        if m and len(m.group(1).split()) <= 5:
            atual = {'rotulo': m.group(1).strip(), 'linhas': [m.group(2)] if m.group(2).strip() else []}
            blocos.append(atual)
        elif linha.strip() and atual is not None:
            atual['linhas'].append(linha.rstrip())
        elif not linha.strip() and atual is not None and atual['linhas']:
            atual = atual  # linha em branco dentro do bloco: mantém
    trocas = []
    usados = set()
    for b in blocos:
        r = _n(b['rotulo'])
        alvo = None
        for x in falas:
            if x['id'] in usados:
                continue
            if r == _n(x['nome']) or r == _n(x['id']) or any(r == s or (len(s) > 4 and s in r) for s in SINONIMOS.get(x['id'], [])):
                alvo = x['id']; break
        if alvo:
            usados.add(alvo)
        trocas.append({'rotulo': b['rotulo'], 'texto': '\n'.join(b['linhas']).strip(), 'fala_id': alvo})
    return trocas
