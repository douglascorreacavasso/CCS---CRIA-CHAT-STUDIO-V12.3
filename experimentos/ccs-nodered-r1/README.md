# Candidato CCS → Node-RED R1 (webhook)

Base CCS R2: d846c711d952ba9f036f1cc86562f1e87a23db88. O compilador n8n original permanece intacto. Não houve mudança do Climex, produção, serviços externos, instalação Windows ou New API. Essa bancada é CLI experimental, não uma integração com a interface do CCS.

## Escopo e execução

Entrada JSON: {chat, config, workflow}; workflow é exatamente o resultado nativo de CCSProjectN8n.compile(chat, config).workflow, inativo e sem credenciais. Apenas canal webhook, menu de turno único e respostas terminais. O compilador é verificado por SHA-256 antes de uso; rejeita grafo divergente, nó extra, credenciais, Telegram, GET, clima, estados e ações desconhecidas. Não traduz JavaScript arbitrário.

```sh
node experimentos/ccs-nodered-r1/convert.js . < entrada.json > flow.json
node experimentos/ccs-nodered-r1/test.js .
# Runtime opcional isolado na própria bancada:
npm install --prefix experimentos/ccs-nodered-r1/runtime --ignore-scripts --no-audit --no-fund node-red@5.0.12
node experimentos/ccs-nodered-r1/runtime-test.js . disabled
node experimentos/ccs-nodered-r1/runtime-test.js . enabled
```

Importar JSON manualmente, aba desativada. Para futuro uso, configurar no runtime (não no arquivo) CCS_NR_HEADER_NAME e CCS_NR_HEADER_VALUE, revisar conflitos de rota, TLS e exposição HTTP, habilitar deliberadamente. Sem configuração válida, negar 401. Preserva o contrato de autenticação por cabeçalho, não copia credencial n8n. Rotas /ccs-project-ID representam o caminho lógico, sem assumir o prefixo/proxy do n8n. Variáveis de ambiente desta R1 são por runtime; não usar múltiplos clientes isolados com a mesma credencial. Nunca guardar tokens no GitHub.

## Evidências em nuvem

Node v24.24.0; 46 verificações de fixture/CLI PASS: paridade com compilador/simulador CCS, recusa em contraprovas, integridade de fios, determinismo e autenticação. Fonte: 117e9778ebcba76456dc993ed42711cea646c66c246b67d683d6346dbf58249f; saída: d7e8863bb27bb4768197a13ea916543492e5f329f3c263f02ab0e1746a958c19.

Node-RED v5.0.12 real, instalado em diretório descartável, sem scripts de instalação: 1/1 HTTP desativado (404), 8/8 HTTP na cópia habilitada (5 respostas válidas, 3 recusas 401). A primeira tentativa habilitada sem aguardar o evento de inicialização retornou 404; corrigido o harness para aguardar flows:started e retestado. Listener 127.0.0.1 porta efêmera, pasta temporária e segredo fictício. Nenhum POST remoto. O teste não prova suporte Telegram, OpenWeather, interface gráfica, deploy remoto ou migração geral de n8n.

Documentação oficial: https://nodered.org/docs/user-guide/editor/workspace/flows ; https://nodered.org/cookbook/http/create-an-http-endpoint ; https://nodered.org/cookbook/http/post-json-data-to-a-flow ; https://nodered.org/docs/writing-functions ; https://nodered.org/docs/user-guide/environment-variables .
