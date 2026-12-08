# V7 — Inteligência contextual e avaliação separada
Base: ZIP V6 original. Autoria do projeto: Douglas Corrêa Cavasso.

## Alterações e justificativas
- `PROGRAMA_V1/web/motor.js`: modo V7 opcional, reconhecimento de múltiplas intenções informativas (horário, endereço e contato), vocabulário conceitual por regras, contexto de horário com duração limitada e correção explícita do tamanho de um único item pendente. Motivo: reduzir falhas de interpretação sem substituir o motor consolidado. Não é modelo neural; não resolve múltiplos pedidos, alergias ou alterações gerais. A lógica antiga permanece para os outros casos; suas limitações não desaparecem.
- `studio_intelligence.py`: comparação da configuração atual com candidato V7 usando 150 frases sintéticas de 15 moldes e 10 estilos, distintas da biblioteca V6. Motivo: não medir somente frases usadas para ensinar o bot. O conjunto é conhecido pelo desenvolvedor, não cego; não comprova desempenho em produção. Catálogo de 100 combinações de estilo e contexto, ainda não 100 agentes comportamentais implementados.
- Ativação manual condicionada à avaliação elegível, assinatura da configuração e assinatura dos cenários; desativação disponível. Motivo: evitar promover avaliação obsoleta. Mudanças invalidam provas anteriores.
- Diagnóstico numérico 48/50 com deduplicação de sequências normalizadas, informações da auditoria e indicador de prontidão sempre falso. Motivo: preservar os critérios originais sem declarar homologação incompleta como concluída. O portão formal de produção ainda não existe; exportações experimentais mantidas.
- `emissor.py`: inclui flag V7 nos dados exportáveis, para usar o mesmo motor na simulação e nos pacotes.
- `studio/growth.js`, `studio/app.js`, `studio/index.html`: controles de avaliação, ativação, desativação e diagnóstico; botão de cancelamento do treinamento ocioso já existente. Treinamento contínuo ainda não foi implantado; V6 continua sendo uma rodada.
- `package.json`, `INICIAR_V7.bat`: versão 0.7.0 e inicializador. Preservados GitHub, modo aula, ícones, empacotamento e ferramentas comerciais.

## Resultados
64 testes: 12 regressão JS, 7 novos JS, 12 V3, 10 V4, 14 V6, 9 novos Python. Todos passaram na execução final. A primeira tentativa de regressão JS faltava o argumento do arquivo de dados, corrigido gerando fixture pelo CLI; registro final é da execução corrigida.
Avaliação sintética Bella Massa: 53/150 antes, 128/150 candidato, nenhuma regressão observada nas verificações executadas. 22 casos não passaram no candidato. Não houve treinamento de modelo neural. A comparação mede regras V7, não aprendizado autônomo.

## Pendências
Sem teste visual em navegador, sem compilação de instaladores nativos, sem homologação em plataformas externas, sem bancada de milhões de ciclos. Não implementados: embeddings, 100 agentes comportamentais efetivos, treinamento contínuo, correção contextual geral, portão completo 50 provas e validação de segurança ampla. O e-mail de contato e licença continuam a confirmar. Preservar o RAR original com material de referência.
