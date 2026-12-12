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
