# Bot do Clima BR 🌤️ — Telegram + n8n + OpenWeather

Projeto acadêmico: recebe mensagens de texto com o município e a UF brasileira, consulta a temperatura atual em Celsius via OpenWeather e responde em português pelo Telegram. O workflow principal está preparado e inativo, sem credenciais incorporadas. As temperaturas dos testes são sintéticas; não representam o clima de hoje.

## Arquivos

- `workflow-chatbot-telegram.json`: entrega principal, como solicitado na seção Entrega do enunciado.
- `workflow-telegram-chatbot.json`: alias idêntico (o enunciado usa as duas grafias). **Importe somente um**.
- `docker-compose.yml`, `.env.example`, `.gitignore`: reprodução local isolada opcional.
- `logica.js`, `gerar-workflow.js`, `testes/`: fonte determinística e testes de validação com dados fictícios; o JSON importado não depende destes arquivos.

## 1. Como funciona

```text
Telegram Trigger → Set "Capturar queue" → Normalizar e validar → IF entrada válida
  ├─ inválida → Telegram - Mensagem de erro
  └─ válida → HTTP - Geocodificar → Confirmar cidade e UF → IF localização confirmada
      ├─ inválida → Telegram - Mensagem de erro
      └─ válida → IF nome único?
          ├─ sim → HTTP - Clima por queue → validar coordenadas / temperatura
          │          ├─ localização divergente / 404 → HTTP - Clima por coordenadas
          │          └─ resposta válida ou erro definitivo → IF resposta válida
          └─ homônimos → HTTP - Clima por coordenadas
                        → Extrair temperatura e validar HTTP → IF resposta válida?
                             ├─ sim → Telegram - Temperatura
                             └─ não → Telegram - Mensagem de erro
```

A variável `queue` é capturada por um Set node; o Code node normaliza acentos, caixa e espaços. A entrada pode ser `Cidade,UF,BR` ou `Cidade,UF` (BR inferido; apenas Brasil aceito). A UF separada é obrigatória. O formato final de consulta é `cidade,BR` e `queueCompleta` mantém o país e UF. O parâmetro oficial da OpenWeather é **q**, não `queue`. A pesquisa por state code na consulta por nome só é documentada para os EUA. Por isso usamos Geocoding API (até cinco candidatos), conferimos nome/local_names, país e uma das 27 UFs, e selecionamos coordenadas do candidato. Em nomes repetidos, usamos latitude/longitude. Quando o nome é único no conjunto de candidatos não saturado, o HTTP Request de clima por nome utiliza `q={{ $json.queue }}` por compatibilidade com o enunciado, mas só aceita o resultado se ele corresponder ao país, código HTTP, temperatura e coordenadas do candidato (até 5 km). Se faltar a correspondência ou retornar 404, consulta por coordenadas. A geocodificação por nome tem cobertura e limite da API; se não houver candidato com estado comprovado ou se houver duas localizações diferentes na mesma UF, é preferível responder erro a adivinhar. Não prometemos que toda localidade esteja cadastrada no serviço.

HTTP Request para `https://api.openweathermap.org/data/2.5/weather`, `Send Query Parameters` habilitado, `units=metric`, `lang=pt_br`, `appid={{ $env.OPENWEATHER_API_KEY }}`; query por nome ou coordenadas de acordo com a condição. HTTP status e campos obrigatórios são verificados antes de arredondar. Falhas de conexão, limites e configuração produzem mensagens amigáveis sem expor o erro interno/token. Sem Gemini: opcional no enunciado, não incluído para não depender de outra conta, chave ou custo.

## 2. Preparar o n8n

Ambiente de referência: n8n 2.27.5, Docker Desktop local. O Docker Compose opcional usa somente a instância dedicada `n8n-pos-clima` em `127.0.0.1:5679`, sem alterar a instância de outros projetos. Caso ela já esteja preparada e importada, pule para a seção 3: não crie outra instância. Não execute comandos de exclusão de volumes.

1. Escolha a pasta do projeto (preferencialmente disco E: para o Docker do projeto). No Explorador de Arquivos, copie `.env.example` para `.env`; mantenha o arquivo privado.
2. Verifique a imagem local: `docker image ls n8nio/n8n`. A máquina de referência tinha a imagem `n8nio/n8n:latest` com label 2.27.5. Se você confirmou que é a versão correta e a tag 2.27.5 não existe, pode ajustar `N8N_IMAGE=n8nio/n8n:latest` no .env. O compose não baixa imagem automaticamente (`pull_policy: never`). Para reprodução em outra máquina instale primeiro a versão oficial específica por meio do Docker.
3. A partir da pasta do projeto, execute `docker compose up -d` somente para essa instância dedicada. Os dados são persistidos na pasta `N8N_DATA_DIR`; não aponte para dados do n8n anterior.
4. Abra **http://localhost:5679/** no navegador. Nesta primeira utilização, complete a conta proprietária do n8n (se for solicitada).
5. Não use o token do Telegram como variável de ambiente do container. O token fica somente na credencial nativa do n8n; diferente da chave OpenWeather, ele não é utilizado pelo Code node.
6. A expressão exigida para OpenWeather requer acesso às variáveis do ambiente. O compose permite isso **somente nesta instância dedicada** (`N8N_BLOCK_ENV_ACCESS_IN_NODE=false`), que não deve receber workflows desconhecidos, usuários não confiáveis ou outros segredos. Não altere essa configuração no serviço compartilhado. Logs de execução persistidos desabilitados; durante testes manuais o editor ainda mostra os dados em tempo real. Não exponha a interface administrativa na Internet.

## 3. Importar o workflow (ou usar a importação já feita)

1. No n8n, abra **Workflows**, crie um workflow apenas se ainda não foi importado.
2. Abra o menu de três pontos no editor → **Import from File** (Importar de arquivo).
3. Escolha `workflow-chatbot-telegram.json`. Há 17 nós. O arquivo está inativo.
4. Salve. Aponte para os três nós Telegram na seção seguinte. Os nós de validação, condições, parâmetros HTTP e expressões já estão configurados.

## 4. Obter as duas credenciais (precisa do titular da conta)

### Telegram — TELEGRAM_BOT_TOKEN

1. No aplicativo Telegram, abra a conta oficial [@BotFather](https://t.me/BotFather).
2. Envie /newbot, escolha nome e username terminado em bot. Guarde privadamente o token fornecido pelo Telegram.
3. No n8n, abra o nó **Telegram Trigger**. Em Credentials, crie **Telegram API**, cole o token no campo Access Token e salve. O nome `TELEGRAM_BOT_TOKEN` representa este segredo na documentação, não é um valor embutido no workflow.
4. Selecione essa mesma credencial nos nós **Telegram - Temperatura** e **Telegram - Mensagem de erro**. Não compartilhe screenshots que mostrem token, não coloque o token em arquivo público, não envie para terceiros.
5. O Trigger está configurado para eventos de mensagem (Telegram também pode enviar foto/sticker); somente texto válido segue para OpenWeather. O bot responde apenas ao chat que mandou a mensagem. É possível restringir testes a seu chat ID no campo Additional Fields do Trigger, se desejar.

### OpenWeather — OPENWEATHER_API_KEY

1. Abra [cadastro OpenWeather](https://home.openweathermap.org/users/sign_up) ou entre com sua conta existente. Confirme seu email, se necessário.
2. Acesse [API Keys](https://home.openweathermap.org/api_keys). Copie a chave do serviço atual gratuito compatível com Current Weather.
3. No arquivo **.env privado da instância dedicada**, atribua o valor a `OPENWEATHER_API_KEY` (sem colar a chave dentro de qualquer nó JSON).
4. Atualize somente essa instância com `docker compose up -d --force-recreate n8n` na pasta correta. A operação mantém sua pasta de dados e não exige nova importação. Se o serviço local foi preparado por outro método, peça a quem o iniciou para ajustar o ambiente do **mesmo container dedicado**, não crie contêiner paralelo.
5. As três consultas HTTP usam a expressão `={{ $env.OPENWEATHER_API_KEY }}` e não devem precisar de credencial adicional do n8n. Quando a API responder 401, conferir ativação/serviço permitido da chave em vez de alterar código ou compartilhar chave.

## 5. Webhook Telegram: requisito adicional de operação real

O Telegram só entrega eventos a URL de webhook HTTPS pública acessível com certificado válido. A instância local não expõe a porta publicamente, portanto **só preencher as chaves não basta para receber eventos externos** se não há endpoint público. Escolha e configure uma URL HTTPS aprovada (proxy reverso/TLS) para a rota de webhook, mantendo editor administrativo local e protegido. Não foi criado túnel nem aberta porta externa. Em .env, defina `WEBHOOK_URL=https://seu-host-aprovado.example/` e reinicie somente o serviço dedicado quando estiver pronto. Atrás de um proxy, siga a configuração oficial n8n de webhook/reverse proxy e proteja a administração; confira TLS e encaminhamento. Não encaminhe acesso irrestrito ao editor. O Telegram só registra um webhook por bot: evite testar e publicar simultaneamente; se necessário use um bot só para desenvolvimento.

## 6. Testar

1. Sem publicar o workflow, após credenciais e URL HTTPS configuradas, clique **Test Workflow / Execute Workflow** no n8n e envie mensagem no seu bot (inicie a conversa com ele).
2. Exemplos: `Belo Horizonte,MG,BR`, `São Paulo,SP,BR`, `Curitiba,PR,BR`. A temperatura deve variar com o horário real. Resposta esperada no formato: **🌤️ A temperatura em Belo Horizonte (MG) é de 25°C.** (25 é um exemplo ilustrativo, não uma previsão).
3. Cidade inexistente: `Cidade Imaginária,SP,BR` → **❌ Cidade não encontrada. Use o formato Cidade,UF,BR (ex.: São Paulo,SP,BR).**
4. Homônimos podem ser diferenciados pela UF quando a API retorna os candidatos necessários. Sem evidência, o bot responde erro. Consulte o log manual no editor, não copie URLs com appid, tokens ou IDs reais para seu repositório.
5. Só publique/ative quando concluir as provas de envio/retorno. Verifique a resposta no próprio Telegram. Desative o teste antes de publicar.

### Teste sem credenciais

Com Node.js instalado, na pasta do pacote rode `node testes/testar.js`. Bateria determinística compara lógica efetivamente inserida no JSON e grafo. O arquivo `testes/resultado.txt` registra **29/29 verificações aprovadas**, zero consultas externas: três cidades, homônimos, formato inválido, cidade inexistente, erro HTTP 401/429, timeout, JSON inválido, falhas de localização e arredondamento. Não é teste real da API nem do Telegram.

Para testar a estrutura dos nós no n8n sem chaves, importe separadamente `testes/workflow-fixture-local.json` (opcional, nome TESTE LOCAL INERTE). Os nós Telegram/HTTP foram substituídos por Manual Trigger/Code com dados fictícios; o fluxo real de condições e tratamento permanece igual. Na cópia de teste execute Manual Trigger; a última saída deve ser `pass:true`, caso Belo Horizonte, com 25°C sintéticos. O nó Escolher fixture define `caseIndex=0`; pode mudar para 1/2 (São Paulo/Curitiba) ou até 20 e testar. Não publique a cópia de teste; ela não é o workflow de entrega. Para a homologação acadêmica completa ainda são obrigatórios testes reais após credenciais e HTTPS.

## 7. Entrega acadêmica

1. Exporte/baixe o workflow principal do n8n pelo menu Download. Verifique se não inclui valores de tokens/credenciais ou dados fixados. O JSON fornecido já foi limpo de chaves e está inativo; para enviar, prefira esse arquivo original, evitando referências reais de credenciais criadas localmente.
2. Acesse sua conta GitHub e escolha um repositório público autorizado que contenha somente os arquivos desse desafio. O enunciado sugere `chatbot-telegram`. Não foi criado nem publicado nenhum repositório; publique apenas se você quiser e tiver confirmado o conteúdo.
3. Entregue `workflow-chatbot-telegram.json` e `README.md` (alias opcional). Inclua compose e .env.example, se desejar. Nunca inclua .env, diretório n8n-data, banco de dados ou token. Faça os testes reais e anexe evidência sem segredo.
4. Confira checklist: Trigger, queue, HTTP GET, °C, português, variável env, IF, sucesso/erro, três cidades e inexistente, JSON sem credenciais, README e visibilidade pública. O nome oficial da query é q.

## Referências oficiais

- [OpenWeather Current Weather Data](https://openweathermap.org/api/current)
- [OpenWeather Geocoding API](https://openweathermap.org/api/geocoding-api)
- [n8n HTTP Request](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
- [n8n Credenciais Telegram](https://docs.n8n.io/integrations/builtin/credentials/telegram/)
- [n8n Telegram Trigger — problemas comuns](https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.telegramtrigger/common-issues/)
- [n8n segurança e variáveis do ambiente](https://docs.n8n.io/hosting/configuration/environment-variables/security/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
