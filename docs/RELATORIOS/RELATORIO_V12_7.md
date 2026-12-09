# V12.7 — Correção dos validadores e identificação do cliente

## Causa confirmada
Na V12.6 o campo Identificador era validado por uma expressão regular ASCII antes da mineração. Um nome comercial legítimo com espaços, acentos ou ponto final não passava. O campo também não recebia foco ou mensagem contextual.

## Alterações
- Separação do nome comercial e do identificador interno. Aceita nome completo ou referência opcional; preenche a partir de rótulos de identidade no texto/fontes e utiliza o nome minerado após a análise. O nome comercial fica editável na conferência; o identificador técnico existente permanece estável. Novos identificadores são normalizados, limitados a 80 caracteres e protegidos de nomes reservados do Windows e colisões sem sobrescrever projetos existentes.
- A análise é permitida sem preenchimento prévio do nome. Caso não haja informação suficiente, o campo correspondente recebe foco e explicação. Nenhum cliente é gravado antes da confirmação.
- Contorno, pulsos temporários, erro junto ao campo, aria-invalid, associação label/controle e respeito ao movimento reduzido. Erros de modal também aparecem dentro da janela. O erro específico desaparece ao editar o campo.
- Validação contextual ampliada para dados faltantes, produtos, preços, tamanhos, FAQ, políticas, ensino de rótulos, frases de treino, cenários e JSON do fluxo. Validação no servidor mantida e reforçada para tipos de objetos e valores de produtos. A revisão não significa que todos os validadores do programa foram individualmente homologados.
- Reconhecimento de nomes rotulados em texto simples ou Markdown e tabelas coladas com tabulação. Preservado o analisador legado para cardápios simples. A extração continua baseada em regras.
- Tutorial e documentação atualizados. Index público, ícone original, instalação/atualização, grafo oculto e ausência de comunicação com o Nerael preservados.

## Evidências
- 166 testes Python + 19 JavaScript = 185 aprovados (11 novos Python).
- Teste Chromium com servidor HTTP real via ponte: campo vazio, foco, erro removido, nome automático Lumina Tech, nome comercial manual, colisão, preço negativo, salvamento. Regressão da interface de cadastro/conferência/diagrama/Play/Pause também aprovada.
- 14 verificações de download; dois executáveis PE GUI recompilados e verificados, com ícones e payload; inicialização real do backend por caminho com espaços.
- Não houve teste do instalador em Windows real nem auditoria exaustiva de todos os campos/canais. Os instaladores continuam online na primeira instalação.
