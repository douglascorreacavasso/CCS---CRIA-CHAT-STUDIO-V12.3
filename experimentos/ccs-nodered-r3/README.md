# Node-RED R3 — GET controlado

Bancada CLI adicional; R2 (interface CCS e operação New API) e Climex preservados. Aceita exclusivamente grafo n8n inativo compilado e verificado pelo CCS R2, webhook com uma ação GET JSON e respostas terminais. Recusa grafos alterados, Telegram, clima, múltiplas ações GET, estados, POST, campos sensíveis e origem insegura. Reusa canais/normalização R1; o digest fonte é do grafo n8n original completo. A aba permanece desativada.

**Não é conector público de produção:** R3 executa GET apenas por ponte administrada em loopback. CCS_NR_GET_SOURCE deve coincidir exatamente com URL HTTPS declarada no projeto; CCS_NR_GET_BASE deve ser http://127.0.0.1:PORTA. A URL, o caminho e o campo/parâmetro são validados; apenas comando reconhecido, normalizado e declarado é encaminhado à ponte. Sem entrada livre, credencial, cookie ou header do chamador. Não segue redirecionamentos, timeout 1 s, resposta textual JSON limitada a 262144 caracteres na interpretação, status 200 e scalar de até 500 caracteres. Configurar runtime sem proxy para loopback (teste usa proxyOptions.env.no_proxy=127.0.0.1 e excludeNpm=true). Não autentica nem administra uma eventual ponte pública. Sem valores secretos no pacote.

## Evidências novas

Node-RED real v5.0.12, Node 24.24.0. 17/17 checks conversor e 22/22 checks runtime; 13 GETs efetivos em mock 127.0.0.1. Testa status HTTP, JSON válido/inválido, campo ausente, escalares false e zero, comprimento, aliases, fallback textual, redirect não seguido, timeout, configuração destino divergente, ausência de autenticação inbound e cookie no mock. Compara respostas com CCSProjectN8n.simulate e CCSAutomacao.lookupResult nativos. O primeiro teste revelou resposta HTTP duplicada no timeout; foi corrigida pela opção nativa senderr:true (somente Catch) e retestada sem ERR_HTTP_HEADERS_SENT. Fonte SHA256 3dca3552cb3ca7567dcc53f2334750e5769c4902095b4b0883e6532f8e5aa26c; saída f8a1205b9460fa2411b774261f87234027761002f7ae61294e1db67e70267db5.

## Reproduzir

```sh
npm install --prefix /tmp/ccs-node-red-r3 --ignore-scripts --no-audit --no-fund node-red@5.0.12
export CCS_NODE_RED_MODULE=/tmp/ccs-node-red-r3/node_modules/node-red
node experimentos/ccs-nodered-r3/test.js .
node experimentos/ccs-nodered-r3/convert.js . < entrada.json > flow.json
```

Entrada JSON {chat, config, workflow} exatamente workflow nativo compilado. Não usar em produção; aprovação futura da ponte e integração da New API/UI para GET ainda pendentes. Nenhum POST remoto, nenhuma chamada API externa. Documentação oficial Node-RED: https://nodered.org/cookbook/http/handle-request-errors , https://nodered.org/cookbook/http/parse-json-response , https://nodered.org/docs/user-guide/messages .
