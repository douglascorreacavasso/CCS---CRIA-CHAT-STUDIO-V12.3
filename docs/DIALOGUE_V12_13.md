# CCS V12.13 — candidato inicial de fluxos portáteis

11/12/2026. Evolução incremental do CCS V12.12. Não substitui o motor conversacional, o editor, a FAQ ou os exportadores anteriores.

## O que foi implementado

Automações → Laboratório de fluxos portáteis: formato CCS Dialogue v1 com menus, opções numeradas, aliases, respostas finais, ciclos com caminho de saída, importação JSON local, validação de referências/alcance/saídas, simulação de múltiplos turnos e comparação de versões. O editor desta etapa é textual JSON, com exemplo pronto; não é editor visual universal. Alterações não são gravadas nos projetos antigos.

Exporta o formato portátil, um workflow n8n candidato com Webhook Header Auth + Code + Respond to Webhook e uma aba Node-RED candidata com Inject/Function/Debug. Ambos são gerados desativados. O mesmo interpretador é usado na simulação e nos códigos exportados. O n8n recebe POST com JSON message/state e devolve message/state/ended/invalid. O chamador deve guardar o estado isolado por conversa; estado não é autenticação. Node-RED demonstra localmente, sem endpoint público. Não suporta ações externas, transações, dados privados, credenciais, ou conversão automática de qualquer fluxo externo. O módulo anterior permanece acessível.

## Provas

1220 verificações executadas no ambiente JS: validação estrutural, opções ambíguas, ciclos, destinos ausentes, estados inválidos, reinício, comparação, bloqueio heurístico de segredos e 600 casos com comparação do resultado da simulação com o JavaScript gerado para n8n e Node-RED (duas verificações por caso). Não representa execução real nos runtimes. Teste reproduzível: node PROGRAMA_V1/testes/dialogue_v1213.js. Suíte geral atualizada; regressão integral, navegador, n8n, Node-RED, instaladores ainda não homologados.

## Próximos incrementos

Editor visual para o formato portátil, adaptadores de canais, importação reversa de modelos reconhecidos, gerenciamento de sessão autenticado, contratos de capacidades e relatório de perdas de conversão. Nenhum runtime externo redistribuído; observar licenças e termos. Reverter o commit para rollback sem excluir dados de clientes.
