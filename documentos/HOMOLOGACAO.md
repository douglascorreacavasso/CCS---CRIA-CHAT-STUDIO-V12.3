# Homologação V12.21 — consolidação

Resultado provisório: **NÃO HOMOLOGADO PARA DISTRIBUIÇÃO FINAL**. Base integral do RAR e atualizações 17–21 integradas. Código operacional preservado; esta organização altera caminhos, página, empacotamento e documentação.

- Academia Chromium via ponte HTTP: 36 aulas, 44 perguntas, 21 práticas, 11 slides, gravação e retomada, largura 390px. Evidência `evidencias/academy_final.log`.
- Windows GUI x64/ARM64 compilados por Go no Linux; cabeçalhos PE, ícones, payload e download local verificados anteriormente. Isso não prova instalação nativa.
- Não testados: execução nativa Windows, instalação limpa/atualização/reparo/desinstalação; Linux/macOS, integrações externas, PWA offline real, tradução integral e licença.
- Resultados desta organização em `evidencias/`. Sem release final.

## Reorganização do pacote
- APROVADO: 115 arquivos da fonte operacional e de seus testes preservados byte a byte; 177 itens históricos reunidos em um único acervo; 41 referências locais da documentação/página atual conferidas; nenhum diretório de atualização solto.
- APROVADO: 197 testes unitários Python da rodada principal concluídos antes do limite de execução e 23 complementares executados separadamente; 14 verificações do seletor de download; bootstrap refeito, PE, arquitetura, ícones, payload e downloads HTTP locais aprovados.
- NÃO TESTADO integralmente nesta rodada: regressão JavaScript completa após reorganização; a execução geral foi interrompida por limite do ambiente. Código operacional foi comparado byte a byte.
- NÃO PUBLICADO: pacote reorganizado integral; o ambiente de arquivos não resolve github.com para enviar a árvore completa. As correções pontuais da fase anterior foram publicadas separadamente.

## Revisão 2 — sincronização com o repositório reorganizado

- O envio do autor (commit `18d8a07a82b923719313b83fe3d336af636be555`) contém a V12.21 integrada, antes das correções de download da revisão 2. A execução Pages 48912577786 registrou sucesso.
- APROVADO localmente no pacote revisão 2: 26 verificações do seletor, 521 verificações web com o motor real, 10 verificações adicionais e 6 testes de seleção do navegador. O seletor e seus testes foram sincronizados byte a byte com essa revisão.
- NÃO TESTADO no navegador deste ambiente: a navegação HTTP em loopback foi bloqueada com ERR_BLOCKED_BY_ADMINISTRATOR. Foi criada a workflow Homologação web para testar o ZIP exportado em Chromium, entradas, reinício e acesso offline nas duas URLs. A aprovação depende do resultado real do job; não presumir êxito.
- O pacote ZIP histórico inclui logs e payload gerado que não foram enviados no commit do autor (ignorados pelo Git). O manifesto SHA256 anterior corresponde ao pacote local, não ao checkout remoto; não use esse manifesto histórico para validar a árvore atual. A release gera seu próprio manifesto de binários. Nenhuma licença, instalação nativa ou integração externa real foi aprovada nesta rodada.

## Revisão 3 — PWA e motor desktop

- APROVADO: GitHub Actions [48913388655](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/actions/runs/48913388655), commit `177f3b95db8df436d4922ba2764af3b4a66d4948`, job web em Ubuntu, Chromium real. O log confirma 26 verificações do seletor, 521 web, 10 complementares e 6 testes de seleção do navegador. Exportação ZIP, navegação, entrada inválida, reinício e PWA offline em / e /index.html aprovados. Não abrange todos os navegadores, instalação móvel ou hospedagem externa. Publicação Pages [48913388619](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/actions/runs/48913388619) concluída com sucesso.
- Novo portão: workflow Homologação desktop executa regressão integral e compila/testa o motor nativo em Windows, Linux e macOS x64. Testa dados fictícios em pasta isolada, persistência após reinício, backup, autenticação HTTP, token antigo e importação YAML. O bootstrap x64/ARM64 é recompilado e verificado estaticamente em Linux, sem simular uma instalação nativa.
- Corrigida criação da pasta de evidências no executor de homologação (pasta vazia não preservada no Git). O teste do motor compilado passou a limitar espera de inicialização e término do subprocesso. O resultado dos novos jobs deve ser consultado antes de classificá-los como aprovados.
- Não equivale a testar Electron/instalador GUI, atualização nativa, reparo, desinstalação, ARM64 em execução, assinatura digital, tradução integral ou integrações comerciais. Licença e e-mail público continuam sem definição.

## Revisão 5 — idioma e licenças

- Fonte: 69 entradas explícitas PT-BR/EN, incluindo os 22 rótulos de navegação (Conhecimento continua oculto como antes), cabeçalho, configurações e controles centrais. Seletor em Configurações, persistido no diretório de dados, sem traduzir conteúdo dos clientes. Tradução integral dos módulos, academia, instaladores e mensagens do servidor **não concluída**. Testes unitários e de interface Chromium acrescentados ao CI; aprovação depende do resultado. Os executáveis online da raiz ainda não foram reconstruídos/publicados com essa revisão.
- Licenciamento: inventário automatizado da árvore instalada de dependências Python de runtime, com versão, metadados, avisos originais e hashes em artefatos de CI. Não certifica redistribuição, não abrange runtimes Node/Electron/Python e seus avisos completos, nem integrações externas. Nenhuma licença do CCS foi escolhida em nome do autor.
- A execução desktop 48915322973 confirmou bootstrap estático Windows, mas falhou em três jobs de motor: Windows na regressão, Linux/macOS no caminho relativo de dados do PyInstaller. Caminhos absolutos corrigidos; relatório de falhas agora aparece no log. Nova matriz deve confirmar os resultados.

## Revisão 6 — quiz inglês, avisos de terceiros e compatibilidade Windows

- APROVADO na revisão anterior: [CI web 48916322943](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/actions/runs/48916322943), incluindo seleção e persistência do idioma em Chromium, retorno ao português, PWA offline e regressão web. Inventários Python de Windows, Ubuntu e macOS foram efetivamente gerados em [48916322837](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/actions/runs/48916322837). Ubuntu x64 aprovou motor compilado e reinício; macOS x64 aprovou em [48916216683](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/actions/runs/48916216683). Esses resultados não são homologação dos instaladores gráficos.
- Quiz: 44 perguntas traduzidas integralmente (título, enunciado, quatro opções e explicação), mantendo IDs, resposta correta e XP; 44 comparações de contrato e um teste de fallback por alteração do texto original aprovados em execução JS isolada. O teste Chromium percorre todas as perguntas e valida persistência; consulte o resultado do novo CI. Cursos, guia, apresentação e módulos especializados ainda não são integralmente traduzidos.
- Windows: o job anterior falhou em test_trace_site por divergência LF/CRLF; o emissor site lê texto com novas linhas normalizadas. A qualificação agora usa o mesmo texto normalizado, mantendo hashes do ZIP e comparação binária dos demais destinos. Adicionado teste de regressão CRLF e política de finais de linha Git. Aprovação Windows depende do novo CI.
- Licenciamento: ampliação da coleta de avisos locais de Python, Node e Electron/Chromium, com marcação explícita de avisos ausentes e revisão pendente. Pacotes completos gerados pela workflow release incorporam a pasta de inventário e avisos; nova compilação de release e revisão dos artefatos ainda necessárias. Termos NSIS em PT-BR/EN; bootstrap Windows ainda em português. Licença autoral não definida; nenhum runtime externo comercial recebe autorização automática. Os EXE da raiz ainda não foram substituídos com a nova fonte; não anunciar o quiz inglês como presente no instalador antigo.
