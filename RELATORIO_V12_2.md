# V12.2 — revisão de instalação, identidade e aprendizado

## Alterações justificadas

1. Ícone: extraído da prancha LOGO_16NOV.png na caixa (45,60)-(375,390), somente o símbolo quadrado verde. Remoção do fundo externo por conectividade, preservando o desenho branco interior. PNG transparente e ICO com seis resoluções; recompilação dos recursos COFF e dos dois EXE. A prancha original permanece intacta.
2. Instalador Windows online: janela Win32 com ícone, condições, aceite obrigatório, botão Instalar desabilitado até aceitar, cancelamento antes do início, progresso visual de 0 a 100%. Downloads reportam bytes reais e porcentagem do arquivo quando Content-Length existe. Progresso global é ponderado por etapas; pip/extração/testes avançam na conclusão de etapas, sem relógio falso. Durante instalação, o cancelamento é desabilitado para não interromper a gravação de componentes. Após sucesso abre o Studio. A instalação anterior é detectada por versão; a nova versão não apaga dados. NSIS de release preparado com as condições de instalação.
3. Academia: dois percursos independentes. Quiz com 8 perguntas e quatro alternativas, seleção separada de Responder, feedback correto/incorreto, transição de cards e XP único. Guia de 21 telas do Studio com interfaces de prática fictícia, destaques, tarefas, exemplos visuais, navegação anterior/próxima/pular e acesso à ferramenta real. As tarefas são demonstrações locais, não operações reais; as seis atividades anteriores da Central V12 permanecem. Pontuação máxima nos dois percursos: 1850 XP. Progresso salvo no backend local, compatível com os oito IDs anteriores; página pública utiliza armazenamento do navegador quando disponível. O guia não toca em clientes reais. A ferramenta real pode ser aberta e destacada, com retorno ao guia.
4. Acessibilidade: controles de teclado, foco visível, feedback aria-live, layout estreito e preferência de movimento reduzido.

## Referências pesquisadas para UX
- https://www.humanstandards.org/checklists-playbooks/onboarding-playbook/ — tarefas interativas e progresso.
- https://envydesign.jp/patterns/en/quiz-one-per-screen/ — uma pergunta por tela, alternativas em cartões e navegação.
- https://screensdesign.com/articles/mobile-quiz-wrong-answer-feedback-ux/ — feedback explícito e opção de prosseguir.

## Testes e limites
Executáveis PE GUI x64 e ARM64 recompilados e inspecionados, incluindo o ícone correto e código novo. A página fornece os EXE diretamente sem release. Regressão anterior, teste HTTP e teste Chromium da academia, com capturas em docs. O Chromium carregou o JS/CSS da academia diretamente em uma página de teste, com API simulada; persistência real foi verificada separadamente pelo HTTP do backend. Não houve execução do instalador nativo em Windows nesta sessão, nem validação completa do Electron, assinatura digital ou release publicada. Instalador online exige internet inicial. Termos de instalação não são uma licença de distribuição aprovada pelo autor.
