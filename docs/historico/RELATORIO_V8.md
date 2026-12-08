# V8 — Entrega agrupada de evolução
Autoria do projeto: Douglas Corrêa Cavasso. Base: V7, preservada separadamente.

## Alterações e justificativas
- studio_evolution.py: 100 perfis parametrizados (10 estilos x 10 objetivos), com troca de ordem e repetição em alguns estilos. Reduz dependência de perguntas isoladas; não são agentes independentes completos.
- studio/evolution_runner.js: verifica cada turno, intenção esperada e ausência de resultado comercial/carrinho em consultas. Evita aprovar só o último turno.
- Três bancos sintéticos com frases-base disjuntas, semente determinística, deduplicação de sequências. Evita testar exatamente o mesmo texto aprendido. Os bancos são conhecidos pelo desenvolvedor, não cegos; frases e regras compartilham conceitos. A repetição com novas sementes não implica necessariamente novos casos.
- Motor web/motor.js: regras conceituais opcionais para consultas de horário, endereço, contato e catálogo, com exclusões conservadoras; melhora generalização lexical. Não é modelo neural, nem proteção absoluta contra fluxos legados. emissor.py propaga flag aos pacotes.
- Comparação de candidato: aprende apenas associações sintéticas informativas que falharam no treino; testa validação, teste e casos anteriores. Promoção manual exige ganho, ausência de regressões e hashes atuais. Não altera chatbot automaticamente.
- studio/evolution.js: agenda até cinco rodadas após 60 s de inatividade, enquanto Studio aberto; para ao encontrar candidato elegível. Cancelamento impede próximas rodadas, não interrompe processo já iniciado. Limite evita consumo indefinido.
- Quarentena e restauração local de associações: remove relações frase/intenção ativas e invalida provas; evita reintrodução pelo candidato V8. Não bloqueia reconhecimento independente por regras nem todos os mecanismos de ensino anteriores. Histórico de quarentena não é restaurado junto com snapshots antigos.
- Inspetor de grafo: resumo, nós, relações, quarentena; textual, não editor gráfico completo.
- Revisão formal local: nome exato, aceites explícitos, mínimo 48/50, ausência de problemas/truncamento na auditoria limitada. Não autoriza produção, não substitui prova de cobertura completa. Resultado vinculado a hash de configuração e cenários, deve ser reexecutado após alteração.
- Integração: rotas locais, nova seção na Produção V8, inicializador e versão 0.8.0. Mantidos recursos da V7.

## Resultados efetivos
78 testes (64 anteriores e 14 novos) aprovados nas suítes executadas; sintaxe JS/Python verificada. No exemplo Bella Massa, partições de 300 conversas cada, 550 turnos em cada partição de validação e teste. Validação 30/300 -> 219/300; teste 55/300 -> 217/300. Zero regressões observadas nos conjuntos comparados e provas básicas do exemplo. Base da comparação: configuração padrão do exemplo, sem ativação opcional da V7; não comparação contra V7 ativada. A melhoria combina regras conceituais escritas e associações sintéticas, não pode ser atribuída exclusivamente ao treinamento. 83 falhas restantes no teste. Não representa clientes reais. O gerador possui espaço finito; solicitadas 500 por partição, produzidas 300 distintas por partição. Não são 1,15 milhão de testes.

## Limites
Sem testes de navegador real, compilação/homologação de instaladores, APIs externas, benchmark cego, motor neural, memória universal, treinamento como serviço independente, editor visual ou integração com frameworks web nesta entrega. Exportações continuam experimentais. Não incluiu MATERIAL_BASE do RAR. Valores de mercado, e-mail e licença permanecem pendentes. Faça backup dos dados antes de migrar.
