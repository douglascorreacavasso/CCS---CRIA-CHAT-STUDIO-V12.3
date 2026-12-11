# CCS V12.14 — candidato: edição por cartões e laboratório de canais

11/12/2026. Incremento da V12.13. Não modifica o motor principal, projetos de clientes, exportadores antigos ou instaladores.

## Uso
Automações → Laboratório de fluxos portáteis → Carregar no editor. Os cartões mostram níveis, menus, respostas e conexões de retorno. Editar mensagem/título, criar ramificação, transformar resposta final em menu, ligar a nó existente, editar destino/rótulo/aliases, reordenar e remover opções, desfazer/refazer (50 operações). Toda operação valida o grafo antes de aplicar; remoção de nós desconectados exige confirmação. Atualiza o JSON e invalida a simulação antiga. Não grava no cadastro do cliente. Não é editor gráfico com arrasto.

Automações → Laboratório multicanal. Escolha Discord, Slack, LINE ou Matrix. Inicialize um fluxo, gere eventos fictícios, processe e examine a resposta. O adaptador filtra formatos não suportados, isola estado por plataforma/instalação/conversa/usuário, suprime eventos repetidos durante a sessão e limita capacidade sem remover silenciosamente deduplicação. Nenhuma mensagem é enviada. Sem autenticação externa, persistência de produção ou credenciais. A prévia LINE omite o token real. Discord usa /ccs com opção string mensagem e resposta efêmera; Slack limita-se a DM simples, sem bot/subtype; LINE limita-se a usuário individual; Matrix somente m.text sem criptografia, edições ou threads. Configuração de usuário próprio disponível na biblioteca; aplicação real deve fornecê-la. Não aceitar payloads não verificados em produção.

## Fontes oficiais
- Discord: https://docs.discord.com/developers/interactions/receiving-and-responding
- Slack: https://docs.slack.dev/reference/methods/chat.postMessage/ e https://docs.slack.dev/authentication/verifying-requests-from-slack/
- LINE: https://developers.line.biz/en/docs/messaging-api/receiving-messages/ e https://developers.line.biz/en/docs/messaging-api/verify-webhook-signature
- Matrix: https://spec.matrix.org/latest/client-server-api/

## Provas
2060 verificações executadas em JavaScript: operações e invariantes do editor, 400 sequências de cinco mensagens (2.000 comparações com motor), isolamento, deduplicação, limites e filtros. Arquivo reproduzível: node PROGRAMA_V1/testes/channels_v1214.js. Não são chamadas reais. Regressão geral adaptada, não integralmente executada. Interface não homologada em navegador nesta rodada. Sem novos binários. Próxima etapa: autenticação, adaptadores de transporte, persistência, testes de integração e empacotamento autorizado. Rollback por revert do commit, preservando dados.

## Academia e regressão
Duas aulas adicionais: edição por cartões e simulação multicanal. Total de 24 aulas, 32 questões e 21 etapas guiadas originais. Limites do servidor e testes visuais atualizados; o teste visual não foi executado. Suítes JS de intercâmbio, diálogo e canais repetidas diretamente sobre o código publicado: 342 verificações de intercâmbio aprovadas; 116 verificações de recuperação inversa aprovadas; 1220 verificações de diálogo aprovadas; 2060 verificações de edição e canais aprovadas.
