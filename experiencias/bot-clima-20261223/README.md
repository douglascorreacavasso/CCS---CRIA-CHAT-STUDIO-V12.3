# CCS + New API — Bot do Clima, prova local 23/12/2026

Código CCS base 073576cfacc01b0560cad57e93177f4e271cc667, motor nativo automation_core.js SHA256 0c12e38ed47e609efbadd8ced4f0c9e352c24e71db48cf429d6ac9bc7a60762f. O próprio CCS (interface Automações, modelo Telegram clima) gerou 16 nós e 19 conexões, inativo e sem credenciais. O arquivo original do desafio não foi lido em seu conteúdo de segredos nem alterado; o modelo CCS autônomo não é clonagem exata do JSON original de 17 nós.

New API real, [servidor operacional candidato](https://github.com/douglascorreacavasso/New-API/blob/experimento/new-api-operacional-v01/programa/candidato/server.py), blob Git 4177b2dec6f8b81cebee858126e3810c359b3be5, recebeu operação fixa ccs.weather.generate por HTTP loopback autenticado. Token efêmero em memória. Capabilities/OpenAPI, rejeição sem sinal de autenticação, rejeição modelo não autorizado, fila e conclusão. A operação executa exclusivamente o motor CCS pinado. O resultado JSON é canonicamente idêntico à saída baixada por botão na interface real CCS no Edge.

- 595 verificações nativas CCS.
- 12 verificações do corredor UI/API (incluindo download, simulação Curitiba 25°C fictícios e zero erros JS).
- 10 verificações do transporte REST oficial com fixture de resposta; nunca enviou credenciais nem acessou instância real.
- SHA256 JSON canônico (chaves ordenadas, UTF-8 sem escape ASCII, sem espaços): 4a2fdb098258e25b4cde5759182c47544fd9cf6083401bce8cbe76e3868bb908.
- A rota CCS existente POST /api/v21_import exige confirmed true, somente portas 5678/5679, utiliza POST /api/v1/workflows e chave do operador, sem armazenar a chave. Neste candidato, resposta sem ID ou sem active:false não será reportada como sucesso. Não ativar automaticamente.

## Reprodução isolada
Em pasta nova de teste, copie o diretório PROGRAMA_V1 do checkout CCS pinado para `ccs/PROGRAMA_V1`; obtenha o arquivo server.py do blob New API acima como `new_api_server.py`; coloque proof_run.py e transport-test.py ao lado. Use Python 3, Node, Playwright e Edge já disponíveis (Windows).
1. `python -B proof_run.py` (usa somente 127.0.0.1:8766 temporário para CCS, além de porta aleatória loopback do New API; não execute se porta 8766 estiver em uso). 
2. Aplicar ao checkout de teste o guard em studio_automation.py deste candidato (não copiar para produção).
3. `python -B transport-test.py` (simulação estrita da camada de transporte). 
4. `proof/workflow-ccs-weather.json` e relatórios, screenshots reais extraídos ficam na pasta proof. Importar manualmente ou com o CCS, mediante chave oficial e confirmação explícita; configure credenciais Telegram e OpenWeather somente pela instância autorizada. Não execute fluxo externo sem aprovação e teste próprio.

A prova desta etapa não demonstra execução real com Telegram/OpenWeather nem homologação de instalador.

## Importação Docker n8n real (prova separada)
A instância existente local Docker n8n 2.27.5 recebeu por CLI oficial o JSON gerado pelo CCS, com ID separado **ccsWeather202623**, nome **CCS demo — weather**, inativo. O processo foi realizado uma única vez após a prova gerador/UI/API. O workflow original permaneceu preservado. A leitura de volta via exportação oficial Base64 confirmou 16 nós, 19 conexões, zero credenciais; same_nodes=true e same_connections=true. SHA256 do **grafo canônico** (somente nós + conexões) 0cfe2482410b9c8eacc885c8f8cabea76295175e7cf6d459243862be043a0167 antes/depois. Este hash difere do hash do workflow completo devido ao escopo distinto. Não houve publicação/ativação nem execução Telegram/OpenWeather. O transporte REST nativo CCS foi testado em fixture separada, não utilizado para esta importação real. Não duplicar a importação.
Acesso local da instância: http://localhost:5679/workflow/ccsWeather202623 (sujeito à autenticação do operador; não público).
