# V10 — Construção e integração
Base: CRIA_CHAT_V9_ESPECIALIZACOES.zip. Autoria do projeto preservada.

## Mudanças e justificativas
- studio_construction.py: valida e normaliza blocos menu/text/end, máximo 50 blocos, 12 opções por bloco. Exige IDs únicos, destinos existentes, início válido, alcance e ausência de ciclos. Impede fluxos informativos inconsistentes. Gera rascunho com respostas preenchidas da entrevista (não inventa respostas). Exige revisão manual.
- studio/construction.js: editor operacional por cartões e campos, conexões por ID, configuração de tom, contexto e integração ZIP. Não é canvas drag-and-drop. Interface ainda não testada em navegador real.
- web/motor.js: executa fluxos informativos a partir de botão ou gatilho textual, controla nó atual na sessão, rejeita opções sem contexto e durante etapas comerciais pendentes. Não realiza pedidos, cobranças ou APIs via novos blocos. Cinco opções de tom com prefixos informativos e repetição do último assunto (horário, endereço, contato); não equivale a personalidade neural ou memória universal. Configuração opt-in.
- studio/runner.js: inclui prova de percurso para cada bloco alcançável (um caminho por bloco); não prova todas as combinações de caminhos. studio/audit.js inclui nó atual na chave de estado.
- emissor.py: inclui fluxo e configuração V10 nos dados públicos exportados, mantendo o mesmo motor da simulação. Revisar textos para não publicar informações internas.
- Integração ZIP estático: preserva recursos e injeta script nas páginas HTML UTF-8 com body único e sem base. Limite de 300 entradas e 15 MB descompactados, aproximadamente 1,3 MB de upload. Rejeita caminhos relativos perigosos, links simbólicos, duplicatas e alguns formatos executáveis/sensíveis. Não executa arquivos, não garante ausência de conteúdo malicioso em sites fornecidos. Não é integração estrutural com frameworks, não verifica CSP. Exige provas locais atuais. Gera cópia; não modifica original.
- Sugestões de testes por especialização: gera perguntas a partir do catálogo V9; não treina automaticamente nem comprova correção sem respostas esperadas verificadas.
- studio_server.py, app.js, index.html: integração de rotas e interface, invalidação de provas ao salvar configuração; versão atualizada. Histórico existente captura alterações do chat.

## Testes
105 casos aprovados: 90 anteriores e 15 novos, conforme TESTES_V10.txt. Incluem execução real de fluxo, proteção de confirmação, exportação de configuração, validação, sugestão de testes, integração ZIP e rejeição de travessia de diretório. Não foram executadas bancadas massivas nesta leva.

## Pendências
Editor gráfico arrastável; condições/variáveis/blocos transacionais; conectores/API; importação por URL com proteção de rede; integração de frameworks; memória ampla e detecção de contradições; treinamento efetivamente especializado; biblioteca compartilhada por segmento; personalização visual aprofundada; homologação de exportações/instaladores e navegador; modo aula prático. Mantidas as limitações das versões anteriores. Não foram publicados releases nem compilados instaladores nativos. Biblioteca MATERIAL_BASE continua no RAR original.
