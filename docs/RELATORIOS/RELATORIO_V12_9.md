# V12.9 — Academia, formação inicial e venda consultiva
Base: V12.8. Escopo: didática, estética, apresentação empresarial e técnicas de venda; motor conversacional preservado.

## Implementações
- Quatro entradas no modo aula: formação, tutorial, quiz e apresentação comercial. Paleta sálvia, cartões, cabeçalho compacto, faixa de navegação, exemplos em balões, contraste, foco de teclado e adaptação a telas estreitas. Movimento reduzido respeitado.
- 16 aulas inéditas: fundamentos (4), construção (3), negócios (7), operação (2). Cada aula contém objetivo, motivação, sequência de quatro passos e exemplo. 16 questões adicionais, com quatro alternativas e explicação; os oito IDs originais permanecem estáveis.
- 21 exercícios guiados preservados e reorganizados. A etapa de conhecimento interno encaminha a Treino; não expõe grafo. Práticas isoladas, não são operação real. Demonstrações específicas: antes/depois, cálculo de retorno e roteiro editável/copiar.
- 11 slides para apresentar ao empresário, navegáveis sem pontuação. A apresentação é interna ao programa e ao index público; não é arquivo PPTX.
- Progresso da formação, do quiz e do guia no mesmo armazenamento local com validação e compatibilidade anterior. Acesso pelo index conserva o progresso no navegador, separado da instalação local. Pontuação máxima 4.250 XP. Nenhuma estatística ou garantia comercial inventada.
- Distribuição: 0.12.9, Windows x64 e ARM64 recompilados; ícone e atualização reaproveitados. Index público conserva download direto sem release existente.

## Evidências
- 6 novos testes de servidor (`studio_v19.py`), incluindo compatibilidade, faixas, deduplicação, rejeição sem alteração, persistência e isolamento.
- Chromium, código real da Academia + ponte para HTTP real: percorreu 16 aulas, 11 slides, 24 quizzes, 21 práticas, cálculo com cenário negativo, comparação, roteiro, retomada, largura de 390px, ausência de cadastro real. Capturas em `docs/ACADEMIA_*_V12_9.png`.
- 12 testes do motor V12.8 reexecutados: aprovados. Teste de inicialização HTTP com dependências e novo progresso: aprovado. 14 verificações de download aprovadas. PE GUI e conteúdo embutido das duas arquiteturas conferidos.
- Sintaxe dos módulos JS modificados e servidor Python conferida. Não executei todas as suítes históricas nem as bancadas extensivas; não houve alteração no motor. Não testei instalação/atualização nativa Windows nem publicação real GitHub. Primeira instalação online e EXE sem assinatura digital, como antes.
- Referências e fórmulas: LEIA_V12_9.md. Conteúdo original; cálculos fictícios e estimativas, não garantias. A decisão de criar uma apresentação dentro do aplicativo, em vez de arquivo de slides externo, mantém a distribuição integrada.
