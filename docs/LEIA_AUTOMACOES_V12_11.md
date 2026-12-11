# CCS V12.11 — candidato de código-fonte: Central de Automações

Data: 11/12/2026. Autor do CCS: Douglas Corrêa Cavasso. Preserva motor, exportadores e dados V12.10. Os EXE/ZIP existentes continuam V12.10 até recompilação e homologação.

## Navegação e uso

Abra **Automações** no Studio local ou o link na Ajuda. Escolha modelo e vários destinos. FAQ usa somente pares revisados do cliente aberto, com correspondência normalizada exata e fallback; não converte motor completo. Consulta HTTPS é GET para URL pública e extrai campo configurado; revise autorização e proteção SSRF do runtime (DNS e IP precisam ser controlados no ambiente de execução). Clima usa Telegram, geocodificação com validação UF, consulta por nome e coordenadas quando necessário, erros e arredondamento. Simulação é fictícia.

n8n gera JSON nativo candidato para 4 modelos; Node-RED gera fluxo FAQ desabilitado (Inject/Debug e HTTP). Outros destinos produzem guias específicos, não JSON importável. Nenhuma integração é publicada automaticamente. A Academia acrescenta três lições sem renumerar anteriores.

## Instalação assistida

Instale e inicie Docker pelo fabricante. O botão verifica contexto local, instala imagem oficial n8n com tag fixa (sugerida 3.5.6), cria volume próprio rotulado e mapeia somente 127.0.0.1:5679. Não modifica 5678, não apaga volumes, recusa atualização automática e colisão de nomes. Não instala Docker/WSL, que dependem de autorização do sistema. Abra instância, crie conta proprietária e chave API n8n; use Importar rascunho (porta 5679 ou 5678), POST /api/v1/workflows sem salvar a chave. Também pode importar manualmente. Se falhar, confira se rascunho foi criado antes de repetir.

Configure Telegram API em Trigger e Send, OpenWeather com HTTP Query Auth (Name=appid), Webhook com Header Auth. Não use token no workflow. O desafio acadêmico usa $env.OPENWEATHER_API_KEY; o modelo CCS prefere credencial nativa sem liberar acesso global ao ambiente. Não substitui a entrega acadêmica. Telegram exige HTTPS público corretamente configurado, proxy autorizado, bot exclusivo e teste real; nunca exponha o Studio ou editor sem proteção. Não use polling e webhook no mesmo bot. Não há criação automática de contas, OAuth, proxy ou credenciais externas.

## Pesquisa de mercado e decisão

- n8n: JSON, API/CLI, Docker. https://docs.n8n.io/hosting/installation/docker/ ; https://docs.n8n.io/hosting/cli-commands/ ; https://docs.n8n.io/hosting/configuration/configuration-examples/webhook-url/
- Node-RED: JSON, eventos e automação local; proteger editor/HTTP. https://nodered.org/docs/user-guide/editor/workspace/import-export
- Activepieces: gatilhos, actions, router e API de flows; versões/licenças variam. https://www.activepieces.com/docs/flows/building-flows ; https://www.activepieces.com/docs/endpoints/flows/create
- Make: blueprints próprios, Connections. https://help.make.com/blueprints
- Zapier: exportação conforme plano e tipo de Zap. https://help.zapier.com/hc/en-us/articles/8496308481933-Import-and-export-Classic-Zaps-in-your-Team-or-Enterprise-account
- Pipedream: passos programáveis e conexões. https://pipedream.com/docs/workflows/
- Power Automate: soluções/Dataverse e referências de conexão. https://learn.microsoft.com/pt-br/power-automate/export-flow-solution
- Botpress, Typebot e Chatwoot: preservados adaptadores experimentais e guias de montagem.
- Licença n8n: criação interna e consultoria têm condições distintas de produtos que permitem a clientes configurar workflows. Confirme autorização comercial antes de distribuir integração comercial. https://support.n8n.io/article/can-i-use-your-license-for-my-use-case

## Testes

Executar: node PROGRAMA_V1/testes/automacoes_v1211.js e python PROGRAMA_V1/testes/test_automacoes_v1211.py. Foram executadas 595 verificações de lógica/estrutura e 18 verificações de código gerado em ambiente JavaScript, incluindo 500 variações e simulação de três cidades. Os nove testes Python do gerenciador foram executados com mocks e o hash do módulo foi conferido com o GitHub. A suíte de regressão geral e a prova de interface da Academia foram adaptadas para a nova versão, mas não foram executadas integralmente. A importação real precisa de n8n operacional. Sem homologação externa, Windows, Docker, Node-RED ou n8n comprovada nesta rodada. Sem recompilação de instaladores.

## Rollback

Reverta commit de código-fonte se necessário. Não apague dados de clientes nem volumes. Parar container CCS preserva dados. Antes de upgrade, faça backup do volume e siga documentação da versão.
