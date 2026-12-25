# CCS R41 — bancada sincronizada e janela integrada

Data: 24/12/2026 (BRT). Revisão candidata Windows, base R40 e compatibilidade com fluxos anteriores. Idealização e desenvolvimento: Douglas Corrêa Cavasso.

## Uso
Abra o executável `Cria Chat Studio - R41.exe` da pasta candidata junto do código e do runtime CCS Windows já disponível. Entre em Construção do chat → Bancada simultânea. A conversa inicia em modo simulado e não envia mensagens reais. Para a demonstração local existente do Climex, o lançador aceita a variável de sessão `CCS_R41_OPEN_PROJECT=clima-br-telegram` (não contém chave e só abre o cliente salvo nesse perfil).

- Conversa e fluxograma lado a lado, campo de mensagem fixo e área de edição independente. Inverter painéis, ajustar largura da conversa e modo foco.
- Diagrama com enquadramento, zoom, busca de bloco, minimapa, acompanhamento do bloco ativo e acesso direto a ele.
- Editar blocos, desfazer/refazer e reprojetar a conversa a partir das entradas anteriores; salvar explicitamente com a revisão do cliente visível.
- O topo usa a moldura integrada do Electron, com controles nativos de janela sobre o cabeçalho verde e região arrastável. A barra branca antiga não aparece.
- Prévia Telegram distinta, menus longos recolhidos. Em tom natural opt-in, a variante de resposta usa a mesma função determinística do compilador n8n. Fluxos estritos preservam o contrato anterior.

## Homologação observada
- Execução nativa do EXE em perfil QA: 1280×850 e 1024×768. Capturas reais em `experiencias/ccs-r41-bancada-sincronizada/`. Campo de mensagem confirmado por hit-test; dois painéis sem sobreposição. Teste de “oi”, destaque de saudação, edição, desfazer/refazer, replay com histórico, salvamento HTTP 200 e revisão incrementada, inversão, foco, busca, enquadramento.
- Janela interativa aberta no Windows: topo integrado, controles minimizar/maximizar/fechar e resposta de “Oi” confirmada com bloco de saudação destacado.
- 28/28 regressões geográficas e autenticação; grafo estrito byte idêntico ao R1 (ambiente e cofre). 32/32 verificações da API CCS com n8n fixture, sem publicação real.
- O compilador natural do Climex R40 e R41 produziu saída idêntica, 36 nós, SHA-256 0fd4a39d1bef34acdc990dd21ad47dcc3e3963bd9f0a4fe50a0365a52141049f; quatro simulações comparadas idênticas.
- Evidência negativa preservada localmente: primeira captura compacta tinha campo recortado; corrigido e novo teste de ponto clicável aprovado. Primeiro teste de salvamento esperava pouco tempo; revisão 13 confirmada em arquivo isolado e novo teste aguardou o retorno real. O teste de regressão estrita inicialmente falhou; corrigido preservando o compilador legado em bytes e separando o modo natural opt-in.

## Distribuição e limites
A fonte e o launcher R41 foram testados; o pacote usa o runtime CCS previamente instalado. Não representa novo instalador autônomo homologado em máquina independente. A versão instalada, dados originais e fluxo Climex ativo no n8n não foram alterados. R40 preservada para rollback. Não há credenciais, tokens, bases de cliente ou logs privados nesta publicação.

Próximas melhorias de usabilidade para avaliação separada: atalho Ctrl+F para blocos, editor de condições com validação inline, histórico visual de revisões, painel de cenários comparáveis e configuração explícita do destino antes de exportar.
