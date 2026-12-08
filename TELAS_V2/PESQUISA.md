# Cria Chatbot — pesquisa para o desenho V2 (16/11/2026)

*Pesquisa feita pelo Claude na internet em 16/11/2026, mais funda que a de 13/11 (que ficou em Typebot, Botpress, Rasa e duas listas). Quase tudo é página de empresa ou de fornecedor. Onde as fontes não batem, está escrito. **Os preços da Meta precisam ser conferidos na página oficial antes de qualquer orçamento real.** Os valores das telas são exemplos do protótipo.*

## 1. Tarifas do WhatsApp (o que muda o orçamento)

- **Cobrança por mensagem de modelo, por categoria e país, desde 01/07/2025.** Categorias: marketing, utilidade, autenticação e serviço. A resposta do freguês dentro da janela de 24 h (serviço) é grátis. A página oficial diz que as tarifas em BRL já são publicadas e faturadas pela Facebook Brasil. → [Meta: Pricing on the WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/pricing)
- **Valores do Brasil (as fontes não batem):** marketing de US$ 0,0625 a US$ 0,0719 por mensagem; utilidade de US$ 0,0068 a US$ 0,0078. Um guia brasileiro dá de R$ 0,31 a R$ 0,38 para marketing, de R$ 0,04 a R$ 0,05 para utilidade e de R$ 0,15 a R$ 0,19 para autenticação. → [Typebot: WhatsApp Business API pricing](https://typebot.com/blog/whatsapp-business-api-pricing) · [SleekFlow: per-message pricing](https://help.sleekflow.io/en_US/pricing) · [TalkAll: tarifas WhatsApp 2026](https://talkall.com.br/en/novidades/tarifas-whatsapp-2026)
- **A partir de 01/10/2026,** segundo uma fonte, o modelo de utilidade mandado dentro de uma janela de 24 h já aberta passa a ser cobrado. Para o desenho, isso quer dizer que o aviso "pedido saiu" entra no custo de cada pedido. Falta confirmar na página oficial. → mesma busca acima
- **Limites de envio:** o limite começa em 250 números únicos por 24 h, fora da janela de atendimento, e sobe para 2.000, 10.000 e 100.000. Ele vale para a carteira de negócios inteira, não para cada número. → [Meta: Messaging limits](https://developers.facebook.com/docs/whatsapp/messaging-limits)
- **Versões da Graph API** ficam no ar por cerca de 2 anos. A v24.0 saiu em 08/10/2025. → [Meta: Graph API v24.0](https://developers.facebook.com/docs/graph-api/changelog/version24.0/)

**No desenho:** o orçamento separa três partes (desenvolvimento, mensalidade e tarifas da Meta), calcula 3 volumes, guarda a data da tabela e uma validade de 30 dias, e congela as tarifas em cada orçamento. Os lembretes de versão da API ficam na tela Instalados.

## 2. Regras do WhatsApp que travam a exportação

- **Mensagens interativas:** até 3 botões de resposta (título até 20 caracteres) e até 10 linhas de lista no total, com título da linha até 24 caracteres. Uma mensagem leva botões ou lista, nunca os dois. → [Meta: Interactive messages](https://developers.facebook.com/docs/whatsapp/guides/interactive-messages/) · [Bird: WhatsApp list menus](https://bird.com/docs/guides/whatsapp/message-types/interactive/list-menus)
- **Chatbot de uso geral proibido desde 15/01/2026.** A Meta tirou das regras os "provedores de IA" cujo produto principal é um assistente geral. Atendimento de uma empresa continua permitido. → [TechCrunch, 18/10/2025](https://techcrunch.com/2025/10/18/whatssapp-changes-its-terms-to-bar-general-purpose-chatbots-from-its-platform/)
- **Consentimento e categorias reguladas:** a empresa escolhe como pede o consentimento (opt-in) e responde pela lei. Bebida alcoólica pode ser anunciada seguindo a lei local e as regras de idade; outras categorias são proibidas. → [WhatsApp Business Messaging Policy](https://business.whatsapp.com/policy)
- **Coexistência (desde março de 2025):** o mesmo número funciona no app WhatsApp Business e na Cloud API ao mesmo tempo. Isso resolve o problema do "cliente perde o WhatsApp do celular". Cuidados: os aparelhos acompanhantes são desligados ao entrar, e a Página do Facebook precisa estar ligada ao número. → [Meta: API solutions for WhatsApp Business users](https://developers.secure.facebook.com/blog/post/2025/03/19/introducing-api-solutions-for-whatsapp-business-users-launched/) · [360dialog: WhatsApp Coexistence](https://docs.360dialog.com/docs/hub/embedded-signup/whatsapp-coexistence)

**No desenho:** o verificador por destino (tela 04), o bloqueio de mensagem livre fora das 24 h, a pergunta de idade antes de oferecer bebidas e a coexistência no formulário (tela 02) e no manual (tela 12).

## 3. Outros destinos de exportação

- **Instagram:** até 13 respostas rápidas, cada uma com até 20 caracteres, só texto. → [Meta: Instagram quick replies](https://developers.facebook.com/docs/messenger-platform/instagram/features/quick-replies)
- **Messenger/Instagram:** a etiqueta de agente humano permite que uma pessoa responda até 7 dias depois. É obrigatório ter um caminho até um humano. → [Meta: Messenger Platform and IG Messaging policy](https://developers.facebook.com/documentation/business-messaging/messenger-platform/policy)
- **Telegram:** o `callback_data` de cada botão tem de 1 a 64 bytes, contados em UTF-8. Emoji e acento ocupam mais bytes. → [python-telegram-bot: InlineKeyboardButton](https://docs.python-telegram-bot.org/telegram.inlinekeyboardbutton.html)
- **Typebot:** exporta e importa o fluxo em JSON pelo menu do editor, e importar cria um bot novo. A licença atual é a Functional Source License (FSL), que proíbe serviço concorrente; o código de dois anos atrás vira Apache 2.0. → [Typebot: export/import](https://docs.typebot.io/editor/export-import) · [Typebot: self-hosting](https://docs.typebot.com/self-hosting/get-started)
- **Script do Typebot no site:** o padrão `@typebot.io/js@0` é uma faixa de versões, não uma versão fixa. → [jsDelivr: @typebot.io/js](https://www.jsdelivr.com/package/npm/@typebot.io/js)
- **Botpress Cloud:** importa e exporta só `.bpz` e avisa para não abrir nem editar o arquivo. Importar substitui o bot inteiro. Os `.tgz` da v12 não entram na nuvem. → [Botpress: Import & Export](https://botpress.com/docs/cloud/studio/import-export)
- **Chatwoot:** caixa de atendimento aberta ligada à API oficial. Na passagem para humano, o padrão usado é uma marca por freguês para o bot parar de responder quando o atendente entra. → [Chatwoot: WhatsApp](https://www.chatwoot.com/features/whatsapp-for-business) · [Comunidade n8n: o que entregar ao cliente](https://community.n8n.io/t/when-you-build-a-whatsapp-ai-agent-for-a-client-what-do-you-give-them-to-manage-the-conversations/323422)

**No desenho:** 12 formatos na tela 08. O Botpress sai como "pacote de montagem" (tabelas + roteiro), porque gerar `.bpz` por fora não é documentado. O Typebot sai só como arquivo, com a versão alvo gravada. O widget próprio fica hospedado no site do cliente, com versão fixa.

## 4. Mercado e preços

- **Freelancer no Brasil (2026):** criar chatbot custa de R$ 1.500 a R$ 20.000 por projeto, e de R$ 1.500 a cerca de R$ 8.000 para empresa pequena. → [FreelaSemCrise: quanto cobrar para criar chatbot](https://www.freelasemcrise.com.br/quanto-cobrar/criar-chatbot)
- **Custo para o cliente:** plataforma + API + tarifas por mensagem. → [Digisac: quanto custa um chatbot para WhatsApp](https://digisac.com.br/blog/quanto-custa-um-chatbot-para-whatsapp-e-como-calcular-o-retorno)
- **BotConversa:** plano Starter perto de R$ 189 (conecta por QR code). O PRO permite coexistência com a API oficial. A Meta cobra à parte. → [Dealism: BotConversa review](https://dealism.ai/blog/botconversa-price-setup-whatsapp-api-review)
- **ManyChat:** desde 02/03/2026 cobra por contato ativo no mês. Pro de US$ 29 a US$ 39, e o WhatsApp sai à parte (as fontes não batem). → [eesel: ManyChat pricing 2026](https://www.eesel.ai/blog/manychat-pricing)

**No desenho:** a base é ajustável (tela 14) e a faixa de alerta vale por modelo. A faixa "com IA" saiu, e o PDF mostra as três partes do custo separadas.

## 5. Dados pessoais e acessibilidade

- **LGPD para empresa pequena:** a Resolução CD/ANPD nº 2/2022 dispensa o encarregado em alguns casos, mas exige um canal simples para o titular e atendimento por meio eletrônico. A ANPD tem um guia de segurança com lista de conferência. → [ANPD: guia de segurança para agentes de pequeno porte](https://www.gov.br/anpd/pt-br/centrais-de-conteudo/materiais-educativos-e-publicacoes/anonimizado___guia_orientat-_seg_da_inf_p_atpp.pdf) · [Demarest: guia LGPD para pequeno porte](https://www.demarest.com.br/wp-content/uploads/2022/03/DEMAREST-Guia-LGPD-para-os-Agentes-de-Tratamento-de-Pequeno-Porte.pdf)
- **Dados vindos da API do WhatsApp** não podem treinar modelos de IA de terceiros (resumo de fornecedor; conferir nos termos). Isso reforça a decisão de que só a estrutura limpa entra no grafo.
- **Contraste:** o texto precisa de pelo menos 4,5:1, e 3:1 no texto grande, sem arredondar. → [W3C: Understanding SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

**No desenho:** o prazo de guarda e o setor sensível vêm do formulário. O comando "apagar meus dados" está em todo fluxo. Os dados de cada cliente ficam fora do grafo comum. A exportação confere e corrige o contraste.

## 6. O que ainda não tem fonte boa

- A tabela oficial em BRL não pôde ser lida nesta pesquisa (a página não carregou).
- Não existe guia da ANPD específico para chatbot.
- Não há formato documentado para gerar `.bpz` do Botpress por fora.
- A lista de países da coexistência veio de fornecedores, não da Meta.
