# V12.6 — Revisão de cadastro, conferência e fluxo (08/12/2026)
Base: V12.5. Feedback do usuário: quatro capturas e texto fictício Lumina Tech.

- Cadastro sem botão de confirmação; ação principal de análise encaminha à conferência e marca a aba correta, sem criar cliente.
- Conferência compacta, contagens, listas roláveis, modal de detalhes, botões + e complemento textual. A mesclagem mantém dados existentes em conflitos, gera pendências e contabiliza acréscimos. Salvamento de dados e fontes em uma revisão, com validação e controle de concorrência.
- Mineração estruturada por cabeçalhos/colunas e rótulos. Caso Lumina: 4 produtos (SKU, preço, garantia, especificações), 9 políticas e 9 FAQ, 1 horário, 0 pessoas e 0 cargos inicialmente; frete grátis não vira taxa fixa. Regras não inferem dados ausentes.
- Fluxo em dois cartões expansíveis, miniatura, arraste, conexões com ponteiro e alternativa por seletor, edição textual, JSON avançado, zoom, salvamento explícito e simulação real com Play/Pause/fila. Diagrama informativo; ações nativas permanecem separadas e recolhidas. Rascunho em memória enquanto a sessão está aberta; fechar o aplicativo pode perder alterações não salvas.
- Preservados index público, atualização Windows, ícone, dados e grafo interno sem integração Nerael. Instaladores x64/ARM64 recompilados; Windows real não homologado.
- Testes de regressão: consultar registro, sem declarar aprovação de suítes interrompidas. Seis testes específicos e percurso Chromium com HTTP real via ponte aprovados; 14 verificações de download e inspeção dos dois PE aprovadas. Capturas em docs.
