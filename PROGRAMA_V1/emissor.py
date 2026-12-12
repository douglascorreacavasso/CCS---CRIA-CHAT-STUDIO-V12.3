# -*- coding: utf-8 -*-
"""CRIA CHAT · emissor (Claude, 02/12/2026). Gera o pacote de cada destino a partir do chat salvo.

Destinos: site, whatsapp, instagram, windows, janela (conector de programa já aberto no PC).
Cada destino vira uma pasta + um .zip com o mesmo nome, e um LEIA-ME.md em linguagem simples.
"""
import json
import hashlib
import re
import html
import uuid
import os
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(BASE, 'modelos')
MOTOR = os.path.join(BASE, 'web', 'motor.js')

DESTINOS = {
    'site': {'nome': 'Site (balão de chat)', 'icone': '🌐'},
    'whatsapp': {'nome': 'WhatsApp (API oficial da Meta)', 'icone': '🟢'},
    'instagram': {'nome': 'Instagram Direct / Messenger', 'icone': '📸'},
    'windows': {'nome': 'Programa no Windows', 'icone': '🪟'},
    'janela': {'nome': 'Conector de janela (programa já aberto)', 'icone': '🧩'},
}

AVISO_WHATS = ('⚠ IMPORTANTE: este pacote é para WhatsApp **Business com conta empresarial na API oficial da Meta** '
               '(WhatsApp Business Platform / Cloud API). Ele NÃO serve para o WhatsApp comum nem para o aplicativo WhatsApp Business do celular. '
               'Usar robô no WhatsApp Web ou no aplicativo comum (programas que "clicam sozinhos" ou leem o QR Code) viola os termos do WhatsApp '
               'e o número pode ser BANIDO. Se você quiser fazer isso mesmo assim, o risco é seu.')


def ler(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def escrever(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)


def dados_publicos(chat, cfg):
    """Só o que o chat precisa para funcionar (nada de anotações internas do doug)."""
    d = chat.get('dados') or {}
    return {
        'id': chat['id'], 'nome': chat.get('nome', ''), 'tipo': chat.get('tipo', 'atendimento'), 'versao': chat.get('versao_atual', 1),
        'cor': chat.get('cor') or cfg.get('cor_chat', '#5b6cff'),
        'flow_v10': chat.get('flow_v10'), 'tone_v10': chat.get('tone_v10'), 'context_v10': chat.get('context_v10') is True,
        'inteligencia_v8': chat.get('inteligencia_v8') is True, 'inteligencia_v7': chat.get('inteligencia_v7') is True, 'visual': chat.get('visual', {}), 'personalidade': chat.get('personalidade', 'neutro'),
        'assinatura': cfg.get('assinatura', 'Feito por Douglas'),
        'dados': {k: d.get(k) for k in ('empresa', 'produtos', 'categorias', 'horarios', 'contatos', 'extras', 'faq')},
        'falas': chat.get('falas') or [], 'apresentacoes': chat.get('apresentacoes') or [],
        'frases_aprendidas': chat.get('frases_aprendidas') or {}, 'faq_aliases_v12': chat.get('faq_aliases_v12') or {},
    }


def zipar(pasta):
    z = pasta + '.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for raiz, _, arqs in os.walk(pasta):
            for a in arqs:
                p = os.path.join(raiz, a)
                zf.write(p, os.path.relpath(p, os.path.dirname(pasta)))
    return z


def _nucleo(dest, pub):
    shutil.copy(MOTOR, os.path.join(dest, 'motor.js'))
    shutil.copy(os.path.join(MOD, 'nucleo_servidor.js'), os.path.join(dest, 'nucleo_servidor.js'))
    for name in ('privacidade.js','operador_local.js'):
        shutil.copy(os.path.join(MOD,name),os.path.join(dest,name))
    escrever(os.path.join(dest, 'dados_chat.json'), json.dumps(pub, ensure_ascii=False, indent=1))
    escrever(os.path.join(dest, 'package.json'), json.dumps({'name': 'criachat-' + pub['id'].lower(), 'version': f"{pub['versao']}.0.0", 'private': True,
                                                             'description': f"Chat {pub['id']} · {pub['nome']}", 'main': 'servidor.js',
                                                             'scripts': {'start': 'node servidor.js'}, 'engines': {'node': '>=22.13'}}, ensure_ascii=False, indent=2))


def emitir_site(chat, pub, pasta):
    nome_js = f"criachat-{chat['id']}.js"
    corpo = ((f"/* Chat {chat['id']} · {pub['nome']} · versão {pub['versao']} · {pub['assinatura']} */".replace('*/', '* /') + ' */\n')
             + ler(MOTOR) + '\nwindow.__CRIACHAT_DADOS = ' + json.dumps(pub, ensure_ascii=False) + ';\n' + ler(os.path.join(MOD, 'widget_ui.js')))
    escrever(os.path.join(pasta, nome_js), corpo)
    escrever(os.path.join(pasta, 'exemplo.html'), f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Teste do chat · {html.escape(str(pub['nome']))}</title></head><body style="font:16px system-ui;padding:30px;background:#fafafa">
<h1>Página de teste</h1><p>Este é um site de exemplo. O balão do chat aparece no canto de baixo, à direita. Clique nele.</p>
<p>No site de verdade, só esta linha é colada antes de <code>&lt;/body&gt;</code>:</p>
<pre style="background:#fff;border:1px solid #ddd;padding:10px">&lt;script src="{nome_js}" defer&gt;&lt;/script&gt;</pre>
<script src="{nome_js}" defer></script></body></html>
""")
    srv = os.path.join(pasta, 'servidor_opcional')
    os.makedirs(srv, exist_ok=True)
    _nucleo(srv, pub)
    shutil.copy(os.path.join(MOD, 'servidor_site.js'), os.path.join(srv, 'servidor.js'))
    shutil.copy(os.path.join(pasta, nome_js), os.path.join(srv, nome_js))
    shutil.copy(os.path.join(pasta, 'exemplo.html'), os.path.join(srv, 'exemplo.html'))
    escrever(os.path.join(srv, '.env.exemplo'), 'PORTA=8080\n# endereço do site que pode mandar conversas (ou * para qualquer um)\nORIGENS_PERMITIDAS=*\n')
    escrever(os.path.join(pasta, 'LEIA-ME.md'), f"""# Chat {chat['id']} no site · {pub['nome']}

## O que tem nesta pasta
- **{nome_js}** → o chat inteiro num arquivo só (cardápio, falas e regras já estão dentro). Funciona sem internet de servidor.
- **exemplo.html** → abra com dois cliques para ver o balão funcionando antes de mandar ao cliente.
- **servidor_opcional/** → só se quiser guardar as conversas para o chat aprender (precisa de Node.js num servidor).

## Como colocar no site (passo a passo simples)
1. Mande o arquivo **{nome_js}** para quem cuida do site (ou suba você mesmo pelo painel da hospedagem, na mesma pasta do site).
2. No arquivo da página (geralmente `index.html`), cole **esta única linha** logo antes de `</body>`:
   ```html
   <script src="{nome_js}" defer></script>
   ```
3. Salve e abra o site. O balão 💬 aparece no canto de baixo.
   - **WordPress:** instale um plugin de "inserir código no rodapé" (ex.: *WPCode*), cole a linha e envie o arquivo pela biblioteca de mídia ou por FTP; use o endereço completo do arquivo no `src`.
   - **Wix / Shopify / Nuvemshop:** procure "código personalizado" ou "scripts no rodapé" e cole a linha com o endereço completo do arquivo.

## Opções da linha (não precisa usar)
- `data-cor="#d9480f"` → muda a cor do balão.  `data-lado="esquerda"` → balão do lado esquerdo.  `data-aberto="1"` → já abre o chat.
- `data-servidor="https://seu-servidor.com"` → manda as conversas para o servidor opcional (para aprender).

## Servidor opcional (para aprender com as conversas)
1. Num servidor com Node.js 18 ou mais novo, copie a pasta `servidor_opcional`.
2. Renomeie `.env.exemplo` para `.env` e ajuste a porta. Rode `node servidor.js`.
3. Coloque `data-servidor="https://endereço-do-servidor"` na linha do script.
4. As conversas ficam em `conversas.jsonl`. Traga esse arquivo para o Cria Chat → chat {chat['id']} → Aprendizado → **Importar conversas**.

## Mudou o cardápio ou as falas?
Mude no Cria Chat, clique em **Emitir** de novo e troque o arquivo `.js` no site. Só isso.
""")
    return [nome_js, 'exemplo.html', 'servidor_opcional/', 'LEIA-ME.md']


def emitir_whatsapp(chat, pub, pasta):
    _nucleo(pasta, pub)
    shutil.copy(os.path.join(MOD, 'whatsapp_servidor.js'), os.path.join(pasta, 'servidor.js'))
    escrever(os.path.join(pasta, '.env.exemplo'), """# Copie este arquivo para .env e preencha (NUNCA mande o .env para ninguém)
PORTA=3000
# Painel da Meta (developers.facebook.com) > seu app > WhatsApp > Configuração da API
WHATSAPP_TOKEN=cole_aqui_o_token_de_acesso
WHATSAPP_PHONE_NUMBER_ID=cole_aqui_o_id_do_numero
# Palavra que você inventa e repete no cadastro do webhook
VERIFY_TOKEN=uma_palavra_secreta_qualquer
# Painel do app > Configurações > Básico > Chave secreta do app
APP_SECRET=cole_aqui_a_chave_secreta
GRAPH_VERSAO=v21.0
""")
    escrever(os.path.join(pasta, 'LEIA-ME.md'), f"""# Chat {chat['id']} no WhatsApp · {pub['nome']}

{AVISO_WHATS}

## Como funciona, em uma frase
A Meta (dona do WhatsApp) avisa este programinha a cada mensagem que chega no número da empresa; ele responde pela **API oficial**.
O programinha precisa ficar ligado num servidor com endereço **https** (não roda só no celular).

## O que a empresa precisa ter (é responsabilidade do cliente)
1. **Conta no Gerenciador de Negócios da Meta** (business.facebook.com), de preferência **verificada**.
2. **Um número só para isso.** Número que já está no WhatsApp do celular precisa ser **removido do app** antes (ou usar um número novo).
3. **Um app na Meta for Developers** (developers.facebook.com) com o produto **WhatsApp** adicionado.
4. **Um servidor com https** (ex.: Render, Railway, Fly.io, uma VPS, ou o servidor do site) com **Node.js 18+**.
5. **Forma de pagamento cadastrada na Meta.** Responder o cliente dentro de 24 h depois da mensagem dele é a conversa de atendimento;
   mensagens que a EMPRESA começa (promoção, lembrete) precisam de **modelo aprovado** pela Meta e são cobradas. Os preços mudam: confira na página de preços do WhatsApp Business Platform.

## Passo a passo da instalação
1. Copie esta pasta para o servidor.
2. Renomeie **.env.exemplo** para **.env** e preencha: token, id do número, uma palavra secreta (VERIFY_TOKEN) e a chave secreta do app.
3. Rode **`node servidor.js`** (ou `npm start`). Tem que aparecer "ouvindo na porta 3000".
4. No painel da Meta > WhatsApp > **Configuração** > Webhook: coloque `https://SEU-ENDERECO/webhook` e a mesma palavra secreta. Clique em **Verificar e salvar**.
5. Ainda no webhook, assine o campo **messages**.
6. Mande "oi" de outro celular para o número da empresa. O chat responde com o menu.

## Dicas
- Até 3 opções viram **botões**; até 10 viram **lista**; mais que isso vira lista numerada (a pessoa responde com o número).
- As conversas ficam em **conversas.jsonl**. Traga para o Cria Chat (chat {chat['id']} > Aprendizado > Importar conversas) para ele aprender.
- Token "temporário" do painel vence em 24 h. Para valer de verdade, crie um **usuário do sistema** no Gerenciador de Negócios e gere um token permanente.
- Para chamar uma pessoa da equipe, a fala "Falar com uma pessoa" avisa o cliente; a equipe responde pelo painel/caixa de entrada que a empresa usar.
""")
    return ['servidor.js', 'motor.js', 'nucleo_servidor.js', 'dados_chat.json', '.env.exemplo', 'package.json', 'LEIA-ME.md']


def emitir_instagram(chat, pub, pasta):
    _nucleo(pasta, pub)
    shutil.copy(os.path.join(MOD, 'instagram_servidor.js'), os.path.join(pasta, 'servidor.js'))
    escrever(os.path.join(pasta, '.env.exemplo'), """# Copie para .env e preencha (NUNCA mande o .env para ninguém)
PORTA=3001
# Token de acesso da Página do Facebook ligada ao Instagram profissional
PAGE_ACCESS_TOKEN=cole_aqui_o_token_da_pagina
VERIFY_TOKEN=uma_palavra_secreta_qualquer
APP_SECRET=cole_aqui_a_chave_secreta_do_app
GRAPH_VERSAO=v21.0
""")
    escrever(os.path.join(pasta, 'LEIA-ME.md'), f"""# Chat {chat['id']} no Instagram Direct e Messenger · {pub['nome']}

Caminho **oficial** da Meta (Instagram Messaging API / Messenger Platform). O mesmo programinha responde o Direct do Instagram e o Messenger da Página.

## O que a empresa precisa ter
1. **Instagram profissional** (Empresa ou Criador de conteúdo).
2. **Uma Página do Facebook** ligada a esse Instagram (Configurações do Instagram > Contas vinculadas / Central de Contas).
3. No app do Instagram: Configurações > Mensagens > **Permitir acesso às mensagens** (ferramentas conectadas) ligado.
4. **Um app na Meta for Developers** com os produtos **Messenger** e **Instagram** e as permissões de mensagens
   (`instagram_manage_messages`, `pages_messaging`, `pages_manage_metadata`). Para atender o público geral, o app precisa passar pela **Análise do app** da Meta
   (enquanto não aprovado, só responde às contas que têm função no app).
5. **Um servidor https** com Node.js 18+.

## Passo a passo
1. Copie a pasta para o servidor, renomeie **.env.exemplo** para **.env** e preencha o token da Página, a palavra secreta e a chave do app.
2. Rode **`node servidor.js`**.
3. No painel do app > Messenger/Instagram > Webhooks: endereço `https://SEU-ENDERECO/webhook` + a palavra secreta. Assine **messages** e **messaging_postbacks**.
4. Ligue a Página ao app (gerar token da Página e "assinar" a Página).
5. Mande uma mensagem no Direct do Instagram da empresa a partir de outra conta. O chat responde.

## Regras da Meta que valem aqui
- O robô responde dentro de **24 h** da última mensagem da pessoa. Depois disso, só com etiquetas especiais da Meta.
- As opções aparecem como **respostas rápidas** (até 13, até 20 letras cada).
- Conversas ficam em **conversas.jsonl** → traga para o Cria Chat (Aprendizado > Importar conversas).
""")
    return ['servidor.js', 'motor.js', 'nucleo_servidor.js', 'dados_chat.json', '.env.exemplo', 'package.json', 'LEIA-ME.md']


def emitir_windows(chat, pub, pasta):
    html = ler(os.path.join(MOD, 'windows_chat.html')).replace('/*MOTOR*/', ler(MOTOR)).replace('/*DADOS*/', json.dumps(pub, ensure_ascii=False).replace('<',r'\u003c'))
    escrever(os.path.join(pasta, 'CHAT.html'), html)
    escrever(os.path.join(pasta, 'ABRIR_CHAT.bat'), f"""@echo off
chcp 65001 >nul
title Chat {chat['id']}
rem Abre o chat como janela de programa (Edge em modo aplicativo). Se não tiver Edge, abre no navegador padrão.
set "ARQ=%~dp0CHAT.html"
where msedge >nul 2>nul && (start "" msedge --app="file:///%ARQ:\\=/%" & exit /b)
if exist "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" (start "" "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" --app="file:///%ARQ:\\=/%" & exit /b)
if exist "%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe" (start "" "%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe" --app="file:///%ARQ:\\=/%" & exit /b)
start "" "%ARQ%"
""".replace('\n', '\r\n'))
    escrever(os.path.join(pasta, 'CRIAR_ATALHO_NA_AREA_DE_TRABALHO.bat'), f"""@echo off
chcp 65001 >nul
set "CC_CHAT_DIR=%~dp0"
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\\Chat {chat['id']}.lnk'); $s.TargetPath=(Join-Path $env:CC_CHAT_DIR 'ABRIR_CHAT.bat'); $s.WorkingDirectory=$env:CC_CHAT_DIR; $s.IconLocation='shell32.dll,160'; $s.Save()"
echo Atalho criado na area de trabalho.
pause
""".replace('\n', '\r\n'))
    escrever(os.path.join(pasta, 'LEIA-ME.md'), f"""# Chat {chat['id']} no Windows · {pub['nome']}

Uma pasta que funciona sozinha, sem instalar nada e sem internet.

## Como usar
1. Copie a pasta inteira para o computador (pode ser num pen drive).
2. Dê dois cliques em **ABRIR_CHAT.bat**. O chat abre numa janela própria.
3. Quer um ícone na área de trabalho? Dois cliques em **CRIAR_ATALHO_NA_AREA_DE_TRABALHO.bat**.

## Para que serve
- Atendente usar no balcão ou no telefone (vai seguindo as falas e anotando o pedido).
- Treinar funcionário novo.
- Totem/computador de autoatendimento.

## Aprender com as conversas
Clique em **Salvar conversas**: sai um arquivo `conversas_{chat['id']}.jsonl`. Mande para o Douglas importar no Cria Chat.
""")
    return ['CHAT.html', 'ABRIR_CHAT.bat', 'CRIAR_ATALHO_NA_AREA_DE_TRABALHO.bat', 'LEIA-ME.md']


def emitir_janela(chat, pub, pasta):
    srv = os.path.join(pasta, 'servidor_local')
    os.makedirs(srv, exist_ok=True)
    _nucleo(srv, pub)
    shutil.copy(os.path.join(MOD, 'servidor_site.js'), os.path.join(srv, 'servidor.js'))
    escrever(os.path.join(srv, '.env'), 'PORTA=8787\nORIGENS_PERMITIDAS=http://localhost\n')
    shutil.copy(os.path.join(MOD, 'conector.py'), os.path.join(pasta, 'conector.py'))
    escrever(os.path.join(pasta, 'config_conector.json'), json.dumps({
        '_explicacao': 'Preencha com o que o comando  python conector.py listar "Título"  mostrar.',
        'servidor': 'http://localhost:8787',
        'janela_titulo_re': '.*Nome do programa de chat.*',
        'historico': {'auto_id': '', 'control_type': 'List', 'title': ''},
        'campo_resposta': {'auto_id': '', 'control_type': 'Edit', 'title': ''},
        'prefixo_das_minhas_mensagens': '',
        'pessoa_padrao': 'cliente-janela', 'intervalo_segundos': 2, 'juntar_linhas': True,
        'so_mostrar_sem_digitar': True,
    }, ensure_ascii=False, indent=2))
    escrever(os.path.join(pasta, 'LIGAR_SERVIDOR_LOCAL.bat'), '@echo off\r\ncd /d "%~dp0servidor_local"\r\nnode servidor.js\r\npause\r\n')
    escrever(os.path.join(pasta, 'TESTAR_NO_TERMINAL.bat'), '@echo off\r\nchcp 65001 >nul\r\ncd /d "%~dp0"\r\npython conector.py teste\r\npause\r\n')
    escrever(os.path.join(pasta, 'LEIA-ME.md'), f"""# Chat {chat['id']} dentro de um programa que já está aberto no PC · {pub['nome']}

## Primeiro: existe jeito oficial?
Antes de usar este conector, pergunte ao fornecedor do programa de chat da empresa:
- **Tem API ou integração/webhook?** (ex.: Chatwoot, Zendesk, Blip, Octadesk, RD Conversas, Digisac têm.) → então o certo é ligar o
  **servidor_local** a essa API (o endereço `POST /responder` recebe `{{"pessoa","texto"}}` e devolve a resposta).
- **Não tem nada?** → aí este **conector de janela** é a saída: ele "olha" a janela e digita como se fosse uma pessoa.

## ⚠ Aviso honesto
- É **automação de interface** (Windows UI Automation, pela biblioteca pywinauto). Dá certo em muitos programas, mas é **frágil**:
  atualização do programa, janela minimizada, outra janela por cima ou mudança de layout podem fazer parar ou digitar no lugar errado.
- Comece com `"so_mostrar_sem_digitar": true` (só mostra a resposta, não digita). Só troque para `false` quando tiver certeza.
- **Não use em WhatsApp Web, WhatsApp comum, Instagram ou Facebook pelo navegador:** viola os termos e pode banir a conta.

## Passo a passo
1. Instale **Node.js** (nodejs.org) e **Python** (python.org). No terminal: `pip install pywinauto`.
2. Dois cliques em **LIGAR_SERVIDOR_LOCAL.bat** (deixe a janela aberta).
3. Dois cliques em **TESTAR_NO_TERMINAL.bat**: converse pelo terminal para ver se o chat responde.
4. Abra o programa de chat da empresa. No terminal: `python conector.py listar "parte do título da janela"`.
   Vai aparecer a lista de controles. Ache **onde ficam as mensagens** (geralmente `List`, `Document` ou `Edit` grande) e **a caixa de digitar** (`Edit`).
5. Abra **config_conector.json** no Bloco de Notas e preencha `janela_titulo_re`, `historico` e `campo_resposta` com o `auto_id` ou o `title` que apareceu.
6. Rode `python conector.py rodar`. Com `so_mostrar_sem_digitar: true` ele só mostra o que responderia.
7. Tudo certo? Mude para `false` e ele passa a digitar e apertar Enter sozinho.

## Limites
- Atende **uma conversa por vez** (a que está aberta na tela). Para várias ao mesmo tempo, só com API.
- Se as mensagens da empresa e do cliente aparecem iguais na tela, preencha `prefixo_das_minhas_mensagens` (ex.: "Você:") para ele não responder a si mesmo.
""")
    return ['conector.py', 'config_conector.json', 'servidor_local/', 'LIGAR_SERVIDOR_LOCAL.bat', 'TESTAR_NO_TERMINAL.bat', 'LEIA-ME.md']


FUNCOES = {'site': emitir_site, 'whatsapp': emitir_whatsapp, 'instagram': emitir_instagram, 'windows': emitir_windows, 'janela': emitir_janela}

PASSOS_CURTOS = {
    'site': ['Mande o arquivo .js para quem cuida do site.', 'Cole uma linha antes de </body>: <script src="criachat-….js" defer></script>.', 'Abra o site: o balão 💬 aparece no canto.'],
    'whatsapp': ['SÓ PARA CONTA EMPRESARIAL NA API OFICIAL DA META. Número comum com robô pode ser banido.', 'O cliente cria o app na Meta e cadastra um número só para o robô.', 'Sobe a pasta num servidor https com Node, preenche o .env e roda node servidor.js.', 'Cadastra o webhook /webhook no painel da Meta e manda "oi" para testar.'],
    'instagram': ['Instagram profissional ligado a uma Página do Facebook.', 'App na Meta com permissões de mensagens (precisa da Análise do app para o público).', 'Servidor https + .env + node servidor.js; webhook /webhook no painel.'],
    'windows': ['Copie a pasta para o PC.', 'Dois cliques em ABRIR_CHAT.bat.', 'Opcional: CRIAR_ATALHO_NA_AREA_DE_TRABALHO.bat.'],
    'janela': ['Pergunte se o programa tem API (é o melhor caminho).', 'Sem API: ligue o servidor local, rode o conector no modo teste.', 'Configure a janela com "listar" e comece só mostrando, sem digitar.'],
}


def emitir(chat, destinos, pasta_saida, cfg, manual_pdf=None):
    if not isinstance(chat.get('id'), str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', chat['id']):
        raise ValueError('ID inválido: use letras ASCII, números, hífen ou sublinhado')
    pub = dados_publicos(chat, cfg)
    carimbo = datetime.now().strftime('%Y%m%d-%H%M%S')
    raiz = os.path.join(pasta_saida, chat['id'], f"v{int(pub['versao'])}_{carimbo}_{uuid.uuid4().hex[:8]}")
    os.makedirs(raiz, exist_ok=True)
    res = []
    for d in destinos:
        if d not in FUNCOES:
            continue
        pasta = os.path.join(raiz, d)
        os.makedirs(pasta, exist_ok=True)
        from studio_contract import channel
        diagnostic=channel(chat,d)
        if not diagnostic['ok']:raise ValueError('Fluxo incompatível com '+d+': '+str(diagnostic['issues']))
        arquivos = FUNCOES[d](chat, pub, pasta)
        if os.path.exists(os.path.join(pasta,'nucleo_servidor.js')):
            arquivos.extend(['privacidade.js','operador_local.js'])
            with open(os.path.join(pasta,'LEIA-ME.md'),'a',encoding='utf8') as doc:doc.write('\n## Sessões persistentes (opcional, Node 22.13+)\nConfigure CRIA_CHAT_PERSIST_CONSENT=1 somente após estabelecer base legal e informar o consumidor. Guarda estado e IDs de eventos em SQLite. CRIA_CHAT_RETENTION_DAYS (1–90, padrão 30). Comando apagar meus dados remove registros ativos e JSONL local identificado; cópias externas exigem tratamento separado. Não habilite logs JSONL paralelos. Fila local (SQLite): node operador_local.js fila, assumir ID, liberar ID, apagar ID, limpar. Assumir não envia mensagem externa; operador responde pelo canal oficial.\n')
        if manual_pdf and os.path.exists(manual_pdf):
            shutil.copy(manual_pdf, os.path.join(pasta, os.path.basename(manual_pdf)))
            arquivos.append(os.path.basename(manual_pdf))
        escrever(os.path.join(pasta,'VERSAO.json'),json.dumps({'cliente':chat['id'],'versao':pub['versao'],'destino':d,'experimental':True},ensure_ascii=False,indent=2))
        arquivos.append('VERSAO.json')
        manifest={os.path.relpath(os.path.join(r,a),pasta).replace(os.sep,'/'):hashlib.sha256(Path(r,a).read_bytes()).hexdigest() for r,_,aa in os.walk(pasta) for a in aa}
        escrever(os.path.join(pasta,'MANIFESTO_SHA256.json'),json.dumps(manifest,indent=2));arquivos.append('MANIFESTO_SHA256.json')
        z = zipar(pasta)
        res.append({'destino': d, 'nome': DESTINOS[d]['nome'], 'icone': DESTINOS[d]['icone'], 'pasta': pasta, 'zip': z,
                    'sha256': hashlib.sha256(Path(z).read_bytes()).hexdigest(), 'arquivos': arquivos, 'passos': PASSOS_CURTOS[d], 'leia_me': ler(os.path.join(pasta, 'LEIA-ME.md'))})
    return {'pasta': raiz, 'versao': pub['versao'], 'quando': datetime.now().isoformat(timespec='seconds'), 'destinos': res}

# V12.4 additional targets (only loaded after core functions are defined).
import sys as _sys
from studio_destinations import extend as _extend_destinations
_extend_destinations(_sys.modules[__name__])
