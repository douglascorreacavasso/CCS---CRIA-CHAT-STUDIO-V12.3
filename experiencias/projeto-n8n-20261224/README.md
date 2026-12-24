# Candidata separada: mesas do cliente/projeto + n8n (24/12/2026)

Base: f1c9dfbd69f8ee42b2f4fbc9b0a7d2315382aacf, ramo candidate/bot-clima-ccs-newapi-20261223. Alterações aditivas: preservar as telas, formatos de dados e APIs existentes. Não substituir o instalado.

## Executar uma cópia de QA local, sem credenciais
Python 3 e Node.js (já usados pelo CCS). Use outro diretório e porta livre.
PowerShell: `$env:CRIA_CHAT_DATA = "$PWD\dados_qa"`; `py -3.14 -B PROGRAMA_V1/studio_server.py --port 8766`.
Em outro terminal: `py -3.14 -B experiencias/projeto-n8n-20261224/seed_clima.py --port 8766 --create`.
Em http://127.0.0.1:8766, abra o cliente Clima BR – Telegram, Mesas do projeto. O script de seed só cria um projeto com dados demonstrativos, via API CCS, sem sobrescrever existentes.

## Corte vertical / roteiro de evolução
1. Clientes/Projetos: cadastro, lista e revisão do CCS, amostras reabríveis.
2. Construção: chat existente e bloco de configuração por folha; intenção por comando.
3. Fluxograma: edição existente de menu/texto/fim; compilação server-side e auditoria de grafo.
4. Conectores: detecção de Telegram; OpenWeather (3 chamadas) ou entrada Webhook HeaderAuth. Credenciais novas/reutilizadas do cofre n8n.
5. Simulação: dados fictícios, respostas, UF/cidade e transformação de temperatura, sem rede externa.
6. Publicação: compilar revisão salva, revisar, confirmar; destino n8n local, importar como inativo, ler de volta e verificar nós e conexões. Nenhuma ativação é realizada.

Próximos cortes: mesas completas e submesas com histórico, biblioteca de clientes, gestão de permissões, versões de conectores, execução controlada, mais ações de API, persona/variáveis, conversação multi-turn e rotas de erro. Esta candidata suporta um grafo de menus e folhas single-turn; rejeita estruturas não suportadas em vez de fingir fidelidade. Não é um transpilador arbitrário nem requer substituir o app estável.

## Testes
`python -B experiencias/projeto-n8n-20261224/test_project_n8n.py` usa a API HTTP real do CCS, dois clientes persistidos, edições e leitura após reinício e servidor REST n8n fictício isolado. `--ui` usa Playwright/Edge headless, perfil temporário, sem mouse nem rede externa. `CCS_TEST_BROWSER` pode apontar para navegador instalado. `python -B experiencias/conectores-n8n-20261224/test_connected.py --backend-only` testa módulo de credenciais. report.json descreve o escopo real de cada execução. Credenciais e serviços reais não foram testados.

n8n: usar API oficial local, não copiar tokens para JSON, GitHub, arquivos ou relatórios. A chave n8n deve ter as permissões de leitura/criação de workflow e credenciais necessárias conforme a versão. Entrada de token mascarada e efêmera neste CCS. O destino solicitado usa o próprio cofre de credenciais. Exportação de rascunho inativo não significa bot ativo ou webhook público configurado.


## New API genérica (opcional, pin obrigatório)
Escolha o arquivo operacional do New API já autorizado: `$env:CCS_NEW_API_SOURCE = "E:\CCS_QA_TEMP\Bot-Clima-Candidato-20261223\new_api_server.py"`. A fonte deve corresponder ao blob Git `4177b2dec6f8b81cebee858126e3810c359b3be5`. O CCS cria um servidor New API efêmero IPv4 loopback com escopo único `ccs.project.compile`, autenticação local efêmera, contrato fechado project_id/revision/expected_digest e resultado grafo/digest sem credenciais. O preflight verifica digest independentemente; nenhuma mutação n8n ou Docker é concedida à New API. Depois da confirmação do usuário, o CCS transmite o grafo ao n8n por REST autenticado usando a chave n8n inserida privadamente na ficha, não no chat. Sem fonte New API configurada, a interface indica compilação local CCS, não simula uma conexão New API. Fonte configurada divergente é recusada. Teste `python -B experiencias/projeto-n8n-20261224/test_project_newapi.py` com a variável configurada; `test_project_n8n.py --ui` comprova também a entrada de usuário.
