# V12.10 — seleção e demonstração sincronizadas
- Motor compartilhado: numeração do último menu, mapeamento em sessão, texto original no log, opções condicionais filtradas, numeração local em catálogos paginados. Aceita número e “opção N”. Validações comerciais preservadas. Número inválido repete opções sem avançar.
- Atalhos contextuais de garantia, preço e especificações, usando dados confirmados.
- Dois painéis responsivos, texto e prévia celular. Sessão única, listas, opções clicáveis, entrada dos dois lados, Play/Pause/Reiniciar. Rejeição de cliques enfileirados de menus antigos.
- Gravador canvas 720×1280, 15 FPS, MP4 via MediaRecorder, contador, máximo 10 minutos, sem captura da área de trabalho ou áudio. Composição do conteúdo do chat, não captura pixel a pixel. Codec depende do ambiente.
- Servidores delegam numeração ao motor, widget e conectores Meta mostram números; fallback em texto para mensagens longas. Integrações externas experimentais.
- Index e instaladores atualizados, grafo interno invisível, sem Nerael.
Referências: https://developers.facebook.com/docs/whatsapp/guides/interactive-messages ; https://developers.google.com/assistant/conversation-design/questions ; https://developers.google.com/assistant/conversation-design/confirmations ; https://developers.google.com/assistant/conversation-design/informational-statements .
Limitações: Windows nativo e WhatsApp real não homologados; MP4 depende do codec. Não foram repetidas as bancadas de milhões de casos.

## Verificações executadas
196 testes Python (incluindo 12 novos e a suíte de mineração) e 19 JavaScript aprovados; uma expectativa antiga de texto literal foi ajustada para verificar também a nova lista numerada. Sintaxe JS aprovada, integração Chromium por ponte HTTP real, exportação MP4 H.264 verificada por ffprobe. Executáveis Windows x64/ARM64 recompilados e verificados, 14 verificações do mecanismo de download. Não foi feita instalação nativa no Windows.
