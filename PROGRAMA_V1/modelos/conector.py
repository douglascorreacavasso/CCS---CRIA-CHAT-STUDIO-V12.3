# -*- coding: utf-8 -*-
"""CONECTOR DE JANELA (protótipo) · Cria Chat (Claude, 02/12/2026).

Para quando a empresa já usa um PROGRAMA DE CHAT aberto no computador e esse programa NÃO tem API nem integração.
Ele olha a janela do programa, lê a última mensagem do cliente, pergunta ao chat (servidor local) a resposta
e digita a resposta no campo do programa, apertando Enter.

AVISO HONESTO: isto é automação de interface (UI Automation do Windows, via pywinauto). Funciona em muitos programas,
mas é FRÁGIL: se o programa mudar de versão, de layout, ficar minimizado ou com outra janela por cima, pode parar ou
digitar no lugar errado. Use primeiro no MODO TESTE e com alguém olhando. Se o programa tiver API ou integração
oficial, prefira ela. Não use isso para WhatsApp Web/WhatsApp comum (viola os termos e pode banir o número).

Uso:
  python conector.py teste              -> conversa pelo terminal (não mexe em janela nenhuma)
  python conector.py listar "Título"    -> mostra os controles da janela para você achar o histórico e o campo de texto
  python conector.py rodar              -> liga o conector com o que está em config_conector.json
Precisa do servidor local ligado (pasta servidor_local: node servidor.js) e, para listar/rodar, de: pip install pywinauto
"""
import json
import os
import sys
import time
import urllib.request

PASTA = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(PASTA, 'config_conector.json')


def cfg():
    with open(CFG, encoding='utf-8') as f:
        return json.load(f)


def perguntar(c, pessoa, texto):
    req = urllib.request.Request(c['servidor'].rstrip('/') + '/responder', method='POST',
                                 data=json.dumps({'pessoa': pessoa, 'texto': texto, 'origem': 'janela'}).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode('utf-8'))['texto']


def teste():
    c = cfg()
    print('MODO TESTE: escreva como se fosse o cliente (sair = vazio).')
    print('BOT:', perguntar(c, 'teste', 'oi'))
    while True:
        t = input('VOCÊ: ').strip()
        if not t:
            break
        print('BOT:', perguntar(c, 'teste', t))


def _app():
    try:
        from pywinauto import Desktop  # noqa
        return Desktop(backend='uia')
    except ImportError:
        sys.exit('Falta o pywinauto. Instale com:  pip install pywinauto')


def listar(titulo):
    d = _app()
    j = d.window(title_re='.*' + titulo + '.*')
    j.wait('exists', timeout=10)
    print('Controles da janela (use auto_id, title ou control_type no config_conector.json):')
    j.print_control_identifiers(depth=6)


def achar(j, alvo):
    kw = {k: v for k, v in alvo.items() if k in ('auto_id', 'title', 'title_re', 'control_type', 'class_name', 'found_index') and v not in (None, '')}
    return j.child_window(**kw)


def ler_ultima(hist, c):
    """Lê o texto do histórico. Se for uma lista, pega o último item; se for um texto grande, a última linha."""
    try:
        itens = hist.children()
        textos = [i.window_text() for i in itens if i.window_text().strip()]
        if textos:
            return textos[-1].strip()
    except Exception:
        pass
    try:
        t = hist.window_text() or hist.get_value()
    except Exception:
        t = hist.window_text()
    linhas = [l for l in (t or '').splitlines() if l.strip()]
    return linhas[-1].strip() if linhas else ''


def rodar():
    c = cfg()
    d = _app()
    j = d.window(title_re=c['janela_titulo_re'])
    j.wait('exists ready', timeout=20)
    hist = achar(j, c['historico'])
    campo = achar(j, c['campo_resposta'])
    prefixo_bot = c.get('prefixo_das_minhas_mensagens', '')
    pessoa = c.get('pessoa_padrao', 'cliente-janela')
    ultimo_visto = ler_ultima(hist, c)
    respondidas = set()
    print('Conector ligado. Ctrl+C para parar. Lendo a cada', c.get('intervalo_segundos', 2), 's.')
    while True:
        try:
            atual = ler_ultima(hist, c)
            novo = atual and atual != ultimo_visto and atual not in respondidas and not (prefixo_bot and atual.startswith(prefixo_bot))
            if novo:
                ultimo_visto = atual
                resposta = perguntar(c, pessoa, atual)
                if c.get('so_mostrar_sem_digitar'):
                    print('[só mostrando] cliente:', atual, '\n -> resposta:', resposta)
                else:
                    campo.set_focus()
                    campo.type_keys(resposta.replace('\n', ' ') if c.get('juntar_linhas', True) else resposta, with_spaces=True, pause=0.01)
                    campo.type_keys('{ENTER}')
                    time.sleep(0.8)
                    respondidas.add(ler_ultima(hist, c))
                    ultimo_visto = ler_ultima(hist, c)
                print('respondeu:', atual[:60])
        except KeyboardInterrupt:
            break
        except Exception as e:
            print('aviso:', e)
        time.sleep(c.get('intervalo_segundos', 2))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'teste'
    if cmd == 'teste':
        teste()
    elif cmd == 'listar':
        listar(sys.argv[2] if len(sys.argv) > 2 else '')
    elif cmd == 'rodar':
        rodar()
    else:
        print(__doc__)
