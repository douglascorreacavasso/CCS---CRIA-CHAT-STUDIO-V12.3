# CCS R37 — vidro e janela desktop Windows

Candidato aditivo sobre R36 (52327199c516d6ad9a9d09fe987c0a8f3979a820).
Não substitui INICIAR.exe, não instala nem modifica a instalação original ou dados do usuário.
O launcher usa o runtime local Electron 45.6.1 / Python 3.13 existente e o backend da árvore candidata. Não abre uma URL em navegador externo: cria BrowserWindow nativa protegida, porta HTTP dinâmica somente 127.0.0.1, subprocesso encerrado ao fechar.

## Build e execução
Em Windows com .NET Framework 4.x e runtime já instalado do CCS:
    powershell -NoProfile -ExecutionPolicy Bypass -File desktop/build_candidate_launcher.ps1
Abra **Cria Chat Studio - R37.exe** na pasta raiz do candidato. O executável depende da árvore de código candidata e do runtime instalado, não é instalador autônomo. Opcionalmente indique o runtime com CCS_CANDIDATE_RUNTIME. O perfil exclusivo fica em desktop-profile-r37. Não abre o perfil da instalação original, não copia automaticamente projetos ou credenciais. O backup/migração de experiências do R36 permanece disponível; utilize antes de migrar dados reais, com origem/destino explícitos e sem sobreposição.
CCS_NEW_API_SOURCE e CCS_NEW_API_N8N_SOURCE são opcionais e sujeitos aos pins do R36. Um checkout irmão NewAPI-R3-Health-20261224 pode ser descoberto, sem baixar ou clonar conteúdo.
Para smoke, execute com --smoke: janela oculta, perfil desktop-smoke-r37, verificação DOM, screenshot e JSON em logs. O modo adicional CCS_R37_SMOKE_PROJECT=clima-br-telegram exige fixture sintético previamente preparado; nunca aponte o modo smoke ao perfil real.

## Verificação
- Windows AMD64, executável compilado via csc, Electron real em janela oculta: exit 0; 6 estações, 22 recursos originais, logo original 256px, gradiente de vidro e sombra, loopback.
- Segunda execução com cópia exclusivamente sintética do projeto Clima BR – Telegram v4: canvas SVG, simulador e prévia Telegram lado a lado (546.594px / 364.391px), screenshot real.
- Paleta verde e logotipo original mantidos, contraste e foco, reduced-motion/reduced-transparency, fallback opaco e sem alterar DOM do fluxo/phone.
- Nenhum Docker, n8n, webhook ou Telegram real acionado; readback real permanece bloqueado pelo estado negativo anterior do engine. Sem homologação da instalação autônoma NSIS/ARM64.
- Regressão Windows de origem: Python global UTF-8 passou V3 a V12 (111 casos); V13 11/13. Dois erros de fixture OCR por caminho hardcoded Linux /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf. Suíte interrompida ali; R36 já homologou suíte fonte em ambiente compatível. Python embarcado executou smoke de produção, mas não serve como runner de testes por isolamento sys.path. Não foi alterado runtime instalado.
