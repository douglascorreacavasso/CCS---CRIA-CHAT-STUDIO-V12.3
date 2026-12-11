# CCS V12.12 candidato — Intercâmbio, internacionalização e web

11/12/2026. Evolução incremental da V12.11, sem substituição de motores, exportadores ou instaladores. Código-fonte candidato; sem homologação de plataformas reais.

## Implementado

Automações → Intercâmbio: importar JSON n8n único, Node-RED ou Make blueprint; inspecionar tipos, conexões conhecidas e alertas; reexportar no mesmo formato com edição limitada de título e coordenadas (n8n/Node-RED). Campos desconhecidos são preservados semanticamente quando JSON válido e representável em JS. Não preserva whitespace. Chaves duplicadas e inteiros fora da precisão segura são recusados. Números fracionários seguem representação JS. Não executa código externo. n8n sai inativo; abas Node-RED desabilitadas. Make deve ser importado manualmente como novo cenário e permanecer desligado. Não há conversão universal nem equivalência garantida; preserve o original. A detecção de segredos é heurística e bloqueia campos de credenciais e dados de execução não vazios. Não cole segredos nem dados pessoais; remova-os antes de exportar da origem. Nunca envie o arquivo a serviços externos durante a análise.

FAQ CCS v1: gera documento portátil a partir de FAQ revisada do cliente; admite edição/importação de JSON na tela e gera n8n FAQ webhook/Telegram, Node-RED FAQ e widget Web Component. Não modifica automaticamente cadastro existente, não converte todo motor conversacional. Recuperação inversa reconhece somente modelos FAQ CCS n8n e Node-RED, compara código, parâmetros e conexões; recusa alterações de lógica e modelos desconhecidos. Perguntas recuperadas já estão normalizadas. Exporte Node-RED com aba completa. Web Component é offline, usa Shadow DOM, textContent, formulário e aria-live; sem segredos ou chamadas externas. Hospede JS/CSS/HTML juntos; dados são públicos. Não é plugin WordPress/Shopify homologado. Não publicar dados internos, nem usar para informações dinâmicas sem backend autorizado.

Catálogo navegável com 17 canais, 14 destinos web, 6 registros de licença e 10 ideias de serviços. Guias e checklists não equivalem a conectores executáveis. A Academia recebe três aulas/quiz, preservando IDs anteriores.

## Pesquisa e fontes de 11/12/2026

- LINE — Japão, Taiwan, Tailândia. Conta oficial; channel secret/token; webhook HTTPS com assinatura; resposta com reply token; quotas locais. https://developers.line.biz/en/docs/messaging-api/
- WeChat / WeCom — China. Conta oficial ou corporativa elegível; revisar permissões, verificação e criptografia de callbacks, hospedagem e regras regionais. https://developers.weixin.qq.com/doc/
- KakaoTalk — Coreia do Sul. Canal empresarial e chatbot; conectar skill server autorizado; revisar payload, homologação e permissões. https://business.kakao.com/info/chatbot/
- Zalo — Vietnã. Official Account, app e escopos OpenAPI; autorização, renovação de tokens e quotas. https://developers.zalo.me/docs
- Viber — Europa oriental e mercados internacionais. Bot sob condições comerciais e contrato; não incorporar a API em projeto open source sem autorização; verificar parceiro e webhook. https://developers.viber.com/docs/api/rest-bot-api/
- Discord — Comunidades e jogos. Aplicativo bot, comandos, permissões mínimas; validar Ed25519 em interações HTTP; respeitar intents e limites. https://discord.com/developers/docs/intro
- Slack — Empresas. App OAuth, escopos mínimos, Events API, assinatura e deduplicação; usar workspace de teste. https://api.slack.com/apis/events-api
- Microsoft Teams — Empresas. App/bot registrado, manifesto, consentimento do tenant e políticas corporativas; verificar SDK vigente. https://learn.microsoft.com/en-us/microsoftteams/platform/bots/what-are-bots
- Matrix / Element — Comunidades e organizações. Conta de bot, homeserver autorizado, sync, salas e controle de criptografia; não prometer leitura de salas E2EE sem suporte. https://spec.matrix.org/latest/client-server-api/
- RCS for Business — Mensageria móvel. Agente de marca, aprovação e disponibilidade por operadora; webhook, consentimento e eventual fallback SMS. https://developers.google.com/business-communications/rcs-business-messaging
- VK — Mercados de língua russa. Comunidade autorizada, API de mensagens e callbacks; verificar requisitos regionais, termos e disponibilidade. https://dev.vk.com/
- Telegram — Internacional. BotFather, credencial segura, webhook HTTPS ou polling exclusivo; respeitar limites. https://core.telegram.org/bots/api
- WhatsApp Business — Internacional. Cloud API oficial, empresa/número elegíveis, templates e janela de atendimento; nunca automatizar WhatsApp Web. https://developers.facebook.com/docs/whatsapp/
- Messenger / Instagram — Internacional. App Meta, conta elegível, escopos, revisão e assinatura de webhook. https://developers.facebook.com/docs/messenger-platform/
- SMS — Internacional. Provedor autorizado, consentimento, opt-out, registro de remetente, custo por mensagem e regras locais. https://www.twilio.com/docs/messaging
- E-mail — Internacional. OAuth ou serviço SMTP autorizado; thread, respostas automáticas limitadas, antispam e prevenção de loops. https://developers.google.com/gmail/api
- Chatwoot — Atendimento multicanal. Inbox e webhook oficial; handoff, operador humano e prevenção de respostas duplicadas. https://www.chatwoot.com/docs/
- HTML estático / intranet: Web Component e arquivos externos; CSP, HTTPS, acessibilidade; dados FAQ ficam públicos. https://html.spec.whatwg.org/
- WordPress / WooCommerce: Plugin ou enqueue_script; revisão de tema, cache, consentimento e autorização de administrador. https://developer.wordpress.org/plugins/
- Shopify: Theme app extension/app embed; não depender de ScriptTag legado; teste em loja de desenvolvimento. https://shopify.dev/docs/apps/build/online-store
- Wix: Custom Code/elemento ou app conforme plano; testar iframe, origens e editor publicado. https://dev.wix.com/
- Webflow: Custom Code/Embed conforme plano; verificar CSP e domínio publicado. https://help.webflow.com/
- Squarespace: Code Injection/Embed conforme plano; validar páginas e checkout suportados. https://support.squarespace.com/
- Nuvemshop / Tiendanube: App/integração oficial e escopos de loja; não alterar checkout sem suporte. https://dev.nuvemshop.com.br/
- Magento / Adobe Commerce: Módulo de storefront, CSP, cache e build; testar tema e versão. https://developer.adobe.com/commerce/
- PrestaShop: Módulo e hooks de storefront; conferir versões e política de atualização. https://devdocs.prestashop-project.org/
- React / Next.js: Carregar JS no cliente; lidar com SSR/hydration; não acessar DOM no servidor. https://react.dev/
- Vue / Nuxt: Custom element no cliente; configuração do compilador, SSR e CSP. https://vuejs.org/
- Angular: Custom Elements Schema quando necessário; carregar módulo externo e testar SSR. https://angular.dev/
- PWA / Capacitor / WebView: Empacotar recursos próprios, detectar capacidades; revisar permissões e política de loja. https://capacitorjs.com/docs
- LMS / Moodle: Plugin/bloco autorizado, escopos e isolamento de alunos; sem dados privados no bundle. https://moodledev.io/

HTML é Living Standard WHATWG, não existe migração obrigatória para um suposto HTML6. https://html.spec.whatwg.org/ ; https://html.spec.whatwg.org/multipage/custom-elements.html . Planejar detecção de recursos, fallback de iframe isolado, CSP, postMessage com origem exata, testes de navegador, WCAG 2.2 e exportação de Web Components. https://www.w3.org/TR/WCAG22/ . Shopify informa que ScriptTags não podem ser criadas/atualizadas após 01/10/2026 e deixarão de ser adicionadas ao storefront em 01/03/2027; priorizar app embed/theme app extension. https://shopify.dev/docs/apps/build/online-store .

## Licenças

- Node-RED — Apache-2.0 (núcleo). Possível redistribuição após conferir LICENSE/NOTICE, alterações, marcas e dependências. https://nodered.org/about/license/
- Activepieces — MIT (Community Edition); comercial (enterprise/cloud). Redistribuir apenas partes elegíveis com avisos; separar código enterprise. https://github.com/activepieces/activepieces/blob/main/LICENSE
- n8n — Sustainable Use / comercial. Não assumir direito de incorporar, redistribuir ou oferecer editor/automação comercial a clientes. Confirmar modalidade com fornecedor. https://support.n8n.io/article/can-i-use-your-license-for-my-use-case
- Make / Zapier / Pipedream — Serviços e termos próprios. Intercâmbio de arquivos autorizado não concede licença de runtime nem revenda; verificar plano e direitos. https://help.make.com/blueprints
- Viber — Termos comerciais e de desenvolvedor. Não incorporar API a projeto open source sem autorização; verificar contrato e distribuição. https://www.viber.com/en/terms/viber-developer-distribution-agreement/
- CCS e templates de cliente — Direitos próprios e de terceiros a verificar. Inventariar origem, licença, versão e permissão dos dados, imagens, fontes, código e templates antes de distribuir. https://spdx.org/licenses/

Interoperabilidade não altera licenças. Não redistribuir binários externos nesta versão. Antes de redistribuir Node-RED ou Activepieces CE, inventariar versão, hash, licença de cada dependência, avisos, marcas, alterações, SBOM SPDX/CycloneDX, atualizações e responsabilidade de manutenção. Para n8n comercial, confirmar acordo adequado; instalar separadamente não resolve por si só restrição de uso. Para Viber, verificar termos vigentes, inclusive restrição de incorporação da API em open source.

## Roadmap técnico (não implementado)

1. IR versionada de fluxo conversacional, automação e mensagens, com tipos, condições, estado, dependências e metadados de origem. Registro de adaptadores, migração e testes de ida e volta por versão. Conversão parcial deve mostrar nós incompatíveis, perda e ação necessária; nunca substituir lógica desconhecida por invenção.
2. Adicionar importadores nativos verificados Activepieces, Dify DSL YAML, Flowise/Langflow e Power Automate; Make/Zapier/Pipedream conforme exportações oficialmente disponíveis. Importação de arquivos não executa código; separar visualização, aprovação, sandbox e execução.
3. Priorizar adaptadores oficiais Discord, Slack, LINE, Matrix; depois Teams, RCS, KakaoTalk, Zalo, WeChat e demais conforme contas de teste. Contrato comum de mensagens, capacidade de texto/botões/listas/mídia, fallback de texto, tradução, RTL, Unicode, fuso, consentimento, handoff, idempotência, retries, filas, quotas e assinatura de webhook.
4. Evoluir editor visual com blocos de API/OpenAPI, HTTP, condição, variáveis tipadas, JSON Schema, espera, fila, calendário, CRM, ERP, estoque, webhooks, MQTT, banco de dados somente leitura, chamadas humanas e ferramentas IA opcionais com fallback. Não executar operações financeiras ou críticas sem confirmação e controles.
5. Web: widget completo do motor existente, Web Components, iframe sandbox opcional, pacote WordPress, Shopify theme extension, integrações CMS, PWA/Capacitor. Testar Chromium/Firefox/WebKit, CSP, SSR, acessibilidade, teclado, touch, layouts e temas. Manter exportação clássica.
6. Implantação: detecção local/externa, verificação de versões, licença por componente, instaladores autorizados, runtime isolado, credenciais em cofre, diagnóstico, logs sem segredo, rollback, backup e atualização. Distribuição somente após licença e homologação.
7. Academia prática por profissão: descoberta do cliente, escolha de canal, montagem, segurança/LGPD, orçamento, proposta, contrato, custos recorrentes, demonstração, suporte, indicadores, idiomas e piloto. Modelos de serviços sem promessa de renda.
8. Teste por contrato: fixtures, diferenças semânticas, fuzzing, replay fictício, testes de falhas, integração real com contas de teste, verificação de exportação/importação, CI multiplataforma e teste visual.

## Verificações

342 verificações executadas no ambiente JS: formatos, ida/volta FAQ, campos desconhecidos, immutability, credenciais, erros, coordenadas, 300 variações e sintaxe do widget. Não equivale a executar n8n/Node-RED/Make ou interface Chromium. Teste reproduzível: node PROGRAMA_V1/testes/intercambio_v1212.js. Integração na suíte geral. Regressão integral, execução em navegador, validação de contas externas, binários e contratos comerciais ainda não homologados.

Rollback: revert dos commits da V12.12, sem excluir dados dos clientes. Nenhum runtime externo redistribuído.

Revisão adicional: 116 verificações de recuperação inversa, rejeição de código alterado, JSON duplicado, inteiros inseguros e exportação Node-RED parcial. A bancada anterior de 342 verificações foi repetida.
