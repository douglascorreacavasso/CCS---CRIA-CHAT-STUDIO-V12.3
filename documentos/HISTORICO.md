# Histórico consolidado — V12.21

Ordem decrescente. A organização atual integra os incrementos, elimina cinco pastas de atualização e concentra documentos e evidências. Relatos anteriores abaixo são históricos, não instruções atuais.

| Versão | Alteração |
|---|---|
| V12.21 | Homologação integrada, revisão visual, PWA offline aprovado em Chromium CI; novos testes nativos do motor e persistência; tradução da navegação, 44 perguntas, 36 aulas, 21 tutoriais e 11 slides, avisos de terceiros nos pacotes e correções de compilação Windows, sujeitos aos resultados da matriz |
| V12.20 | Academia profissional e missões |
| V12.19 | Ateliê comercial e cálculos |
| V12.18 | Implantação, diagnóstico e licenças |
| V12.17 | Web/PWA e WordPress |
| V12.16 | APIs e webhooks |
| V12.15 | Importadores avançados |
| V12.14 | Canais e cartões |
| V12.13 | Diálogo portátil |
| V12.12 | Intercâmbio |
| V12.11 | Automações |
| V12.10 | Seleção numérica e simulação sincronizada |
| V12.9 | Academia e apresentação comercial |
| V12.8–12.3 | OCR, vídeo, grafo, catálogo e provas |
| V12 e anteriores | Motores, treinamento, operações e backups |

## Registros técnicos históricos consolidados

---

# CCS V12.21 — revisão integrada (candidato)

Pacote cumulativo para fonte V12.16, 12.17, 12.18, 12.19 ou 12.20. Preserva recursos e dados, aplica etapas ausentes em cópia temporária, cria backup único e não publica no GitHub. Não atualiza EXEs.

Correções: comandos reservados /start e /restart não podem ser alternativas de menus; PWA atende também URL raiz do escopo na navegação; mensagem de estado offline aguarda service worker ativo, sem afirmar que offline foi homologado; Node-RED valida configuração antes de parar container gerenciado. A suíte adicional valida regras de diálogo e lógica de cache simulada. A revisão não altera formatos anteriores.

Execute `HOMOLOGAR_WINDOWS.bat` na raiz da fonte após aplicar. Requer Python 3.10+ e Node.js 22+; dependências Python conforme requirements-build.txt. Opcional: `py -3 HOMOLOGAR.py --visual`, com Playwright instalado e navegador preparado. Teste visual existente da Academia pode escrever capturas em docs. O relatório JSON fica ao lado da raiz e distingue sucesso, falha e bloqueio. Não ativa integrações, instala dependências ou envia relatórios. Revise logs antes de compartilhá-los.

Regressão efetivamente executada: 8.038 verificações JS dos módulos V12.11–V12.16, recuperados do commit 58e8fd4c3ed4105380dc0f336047ecda3f360127; 11.719 verificações JS das quatro atualizações locais, usando funções reais de diálogo, API e auditoria extraídas do mesmo commit e conferidas por comprimento e FNV-1a. 10 testes Python do gerenciador Node-RED com mocks. A árvore integral do repositório não pôde ser baixada (DNS). A execução de navegador em file:// foi bloqueada por política do ambiente; não foi comprovado PWA offline, WordPress, integração real com serviços externos, Windows ou instaladores. O relatório local deve ser executado com o repositório completo. Não declarar versão comercial homologada antes dos testes reais.

Revisão após as correções: 11.719 verificações JS das quatro etapas locais repetidas e aprovadas; 10 verificações JS adicionais (cache e comandos reservados); 12 testes Python de implantação com mocks (10 originais e 2 novos); 4 testes unittest do atualizador cumulativo, incluindo cinco versões iniciais, recusa de instalação parcial, proteção contra alterações posteriores e reversão após falha simulada de escrita. Os testes de atualização usam árvore mínima fictícia, não a instalação integral.

Regressão V12.11–V12.16 também repetida após a correção do diálogo, em memória com os arquivos GitHub, sem publicação remota: 8.038 verificações aprovadas. Total das suítes JS distintas na revisão final: 19.767 (8.038 + 11.719 + 10).


---

# CCS V12.20 — Academia prática (candidato)

Atualização incremental do código-fonte V12.19. Autor do CCS: Douglas Corrêa Cavasso. Não substitui os motores ou cadastros existentes. Não há novo EXE.

## Acesso

Aplique V12.17, V12.18 e V12.19 em ordem, se necessário. Feche o Studio, extraia este ZIP em pasta separada e execute APLICAR_WINDOWS.bat. Selecione a raiz do CCS (contém PROGRAMA_V1). Requer Python 3.9+ e Tkinter para selecionar a pasta. O programa verifica as âncoras de compatibilidade, preserva os arquivos originais em backup irmão e só então escreve os arquivos. Abra o Studio pelo código-fonte, Automações → Academia prática.

## Missões

| Área | Missões | Critérios |
|---|---|---:|
| Diálogos | Loja, hotel, escola, suporte, pet shop, logística | 42 |
| APIs | Disponibilidade, agenda pública, quantidade de catálogo | 21 |
| Negócios | Piloto individual, cinco clientes, manutenção | 21 |

Selecione uma missão, leia os requisitos fictícios, ajuste a solução pelos campos guiados ou pelo JSON, avalie e corrija. A avaliação mostra sete critérios binários e nota arredondada de 0 a 100. Uma missão concluída atende todos os critérios locais. Não equivale a certificação, auditoria de segurança ou homologação externa. Os requisitos são conhecidos pelo aluno; a proposta é prática guiada, não prova inviolável. As missões usam CCS Dialogue v1, CCS API read v1 e o contrato financeiro da V12.19. Não realizam rede, agendamento, pagamentos ou ações reais. Dados e valores são fictícios.

Em diálogos, os campos editam as respostas dos nós finais; para mudar a estrutura, use o JSON ou exporte para o Laboratório de fluxos. Nas APIs, edite campo de resposta, igualdade tipada e mensagens; o endereço é fictício e somente GET. Em negócios, preencha os valores em reais e horas inteiras e compare os saldos. A avaliação não substitui orçamento, contrato, licenciamento ou orientação contábil.

## Progresso e exportação

Melhor nota e quantidade de avaliações válidas por missão são guardadas em localStorage do navegador sob a chave ccs.practice.progress.v1. Não são salvos textos de soluções, credenciais ou dados de clientes. O progresso depende da origem (inclusive porta) do Studio e do perfil do navegador; se o armazenamento estiver indisponível, vale apenas na sessão da tela. O usuário pode baixar relatório JSON ou apagar somente esse progresso. O arquivo não é certificado nem prova de autoria. Não há sincronização entre aparelhos. As soluções podem ser baixadas separadamente: diálogo para Laboratório de fluxos, plano API para Editor de APIs e orçamento para referência no Ateliê (preenchimento manual). Não alteram o cadastro original.

Duas aulas e questões acrescentadas à Academia existente, total esperado após aplicação: 36 aulas, 44 questões, 21 etapas guiadas originais. O teste de Academia é atualizado; não foi executado em navegador real.

## Provas e limitações

Executado: 1.868 verificações de missões/progresso, com 600 mutações sistemáticas de soluções, notas, proteção heurística de segredos, entradas inválidas, restauração de progresso e melhor nota. Usou doubles de contrato D/A/X e a calculadora comercial V12.19 real. Não representa regressão integral do CCS nem execução nos serviços externos. Sintaxe dos dois módulos JS verificada com Node 22. O atualizador foi testado com fixture sintética encadeada V12.18 → V12.19 → V12.20, incluindo bloqueio de reaplicação e reversão com proteção de edições posteriores. Não houve teste visual no CCS real, compilação Windows, runtime externo ou publicação GitHub.

Após aplicar em uma cópia real, executar `node PROGRAMA_V1/testes/practice_v1220.js` (usa os motores reais) e `python testar.py` com dependências de desenvolvimento. Testar manualmente cada missão, campos, nota, progresso após reabrir, exportação e navegação por teclado; conferir que o restante do Studio continua funcionando. O modo `--isolated` da prova local requer a pasta V12.19 extraída como irmã do pacote V12.20; não substitui o teste integrado.

## Reversão

Use `py -3 APLICAR.py --rollback "C:\caminho\backup"`. O atualizador verifica hashes antes de reverter; se houver alterações posteriores, cancela. Para voltar várias versões, reverta em ordem inversa. Feche o CCS durante a atualização ou reversão.


---

# CCS V12.19 — Ateliê comercial

Autor do CCS: Douglas Corrêa Cavasso. Atualização incremental de código-fonte sobre V12.18. Mantém motores, exportadores, dados e instaladores existentes. Não publica no GitHub.

## Como utilizar

Automações → Ateliê comercial. Selecione um dos 22 segmentos, revise empresa, horários, oferta pública e canal de contato. Cada modelo gera quatro nós (menu inicial e três respostas finais). Simule as opções 1, 2, 3 e reinício. Exporte CCS Dialogue v1 e importe o JSON no Laboratório de fluxos portáteis para expandir o modelo e selecionar destinos existentes. Não grava no cadastro do cliente. Os exemplos são fictícios; não constituem catálogo, preços, vagas ou dados reais. As extensões de integração são sugestões, não funções executadas pelos modelos.

A entrevista tem oito itens de levantamento e revisão. A proposta individual JSON registra escopo, exclusões, critérios de aceite, valores em centavos, checklist e status de rascunho. Não é contrato, certificação nem confirmação de direitos. A calculadora estima receitas e saldos separados de implantação e recorrência, descontando trabalho, serviços, despesas fixas mensais e reserva percentual. A reserva é uma estimativa informada, não cálculo tributário. Não inclui despesas de aquisição de clientes ou outros custos não informados. Valores de exemplo não são preços de mercado ou promessa de renda.

### Fórmulas

- Receita implantação = clientes × preço de implantação.
- Saldo implantação = receita implantação − clientes × horas de implantação × valor da hora − reserva de implantação.
- Receita mensal = clientes × mensalidade.
- Saldo mensal = receita mensal − clientes × custo mensal de serviços − despesas fixas mensais − clientes × horas mensais × valor da hora − reserva mensal.
- Reserva = receita × percentual / 100, arredondada ao centavo. A aritmética usa inteiros em centavos e BigInt para evitar perda silenciosa de precisão; valores finais fora da faixa inteira segura são rejeitados.

## Academia

Aulas 33 e 34: construção por profissão e estimativas/propostas. Após aplicar: 34 aulas, 42 questões e 21 etapas de tutorial original. Os identificadores anteriores são preservados.

## Testes e limites

A suíte `node PROGRAMA_V1/testes/business_v1219.js --isolated` foi executada com 5.228 verificações aprovadas, usando doubles dos contratos de diálogo e auditoria. Inclui 440 instâncias de modelos (22 × 20), 1.000 cenários financeiros e casos inválidos. `node --check` dos novos scripts aprovado. No repositório atualizado, execute `node PROGRAMA_V1/testes/business_v1219.js` sem `--isolated`, para verificar integração com os módulos reais; depois `python testar.py`. Testes visuais e execução dos destinos externos não foram realizados. Nenhum novo EXE; não redistribui runtimes. O próximo incremento é Academia profissional com exercícios práticos e homologação.

## Reversão

Use APLICAR.py --rollback com a pasta de backup criada ao aplicar. Não substitua arquivos alterados depois da atualização. Faça cópia da pasta do código-fonte e dos dados antes de testar. Não aplique sobre EXE instalado sem código-fonte.

Atualizador testado sobre fixture sintética com aplicação encadeada do pacote V12.18, rejeição da versão incorreta, backup, preservação dos dados, bloqueio de reaplicação, proteção contra alterações posteriores e restauração em ordem inversa. A base completa do usuário não foi testada.


---

# CCS V12.18 — implantação e licenciamento (candidato)

Evolução incremental da V12.17. Não modifica dados dos clientes nem EXE antigos. Autor do CCS: Douglas Corrêa Cavasso.

## Uso
Automações → Implantação e licenças. Atualize diagnóstico: sistema, arquitetura, disponibilidade dos comandos Docker/Node/npm/Python/Git, conexão TCP local nas portas 5678/5679/1880/1881 e estado do container gerenciado. Uma porta acessível não identifica nem confirma saúde do runtime. Docker precisa estar instalado e iniciado pelo fabricante; o CCS não instala Docker/WSL, nem eleva privilégios. O gerenciador n8n anterior continua acessível em Criar automações.

Node-RED: confirme uma tag X.Y.Z existente e adequada no registro oficial, a licença e a autorização. O botão solicita criação/início em Docker local, nome exclusivo ccs-nodered-v1218, volume ccs_nodered_v1218_data, porta 127.0.0.1:1881, sem privilégios adicionados, limites de memória e processos. Rejeita contexto remoto, nome/volume alheio, versão divergente e porta ocupada. Não remove volume ou container; parar preserva dados. Reiniciar um container previamente configurado pode executar fluxos existentes. Não exponha o editor à rede; configure adminAuth e credenciais antes de importar/deploy. O ambiente Docker e a imagem devem ser homologados no PC. O operador deve conferir imagem/tag/digest, atualização, segurança e backup do volume. Não há migração automática de versões, publicação de fluxo, instalação real ou backup do volume nesta rodada.

## Licenças
O catálogo de oito plataformas contém referências oficiais e orientações. Registre versão/edição, hash SHA-256 conferido por você e oito itens de revisão. O registro JSON não é SBOM completo, não verifica automaticamente o hash, nem concede autorização comercial. Nenhum runtime, executável ou licença de terceiros foi incorporado nesta versão. A redistribuição depende da licença específica, avisos, dependências, marca, contrato e autorização aplicáveis. Node-RED núcleo Apache-2.0; Activepieces Community sob MIT, outras edições têm condições distintas; n8n exige atenção a licença Sustainable Use e acordos comerciais. Consulte fontes e versão real.

- https://nodered.org/docs/getting-started/docker
- https://nodered.org/about/license/
- https://docs.n8n.io/sustainable-use-license/
- https://www.activepieces.com/docs/install/overview
- https://github.com/activepieces/activepieces/blob/main/LICENSE
- https://spdx.org/licenses/

## Testes e limites
4.102 verificações JavaScript executadas (todas as 256 combinações de oito itens para oito plataformas, duas asserções por combinação, mais seis verificações). Dez métodos unittest Python executados com mocks: autorização, Docker remoto, validação de versão, porta ocupada, montagem de argumentos, propriedade do container/volume e isolamento. Não houve instalação Docker real. Aplique em uma cópia da V12.17. Execute python testar.py no ambiente completo; testes visuais, integrações reais e recompilação de EXE continuam necessários. Duas novas aulas (32 aulas, 40 questões e 21 tutoriais originais previstos após aplicação).


---

# CCS V12.17 — Entrega web e aplicativos (candidato)

Autor do CCS: Douglas Corrêa Cavasso. Base consultada no GitHub: V12.16, commit `58e8fd4c3ed4105380dc0f336047ecda3f360127`. Este pacote incremental é destinado ao desenvolvimento local, não é instalador compilado nem cópia integral do repositório. Nenhuma alteração remota foi realizada nesta rodada.

## Como usar

Automações → Entrega para sites e aplicativos. Cole ou importe CCS Dialogue v1, use o editor por cartões, escolha um identificador exclusivo e tema. Valide e exporte o ZIP web ou plugin WordPress. O motor portátil inclui menus, opções, sinônimos, respostas finais, retorno, reinício e estado local de cada widget. Não usa rede para responder nem persiste conversas. Os exportadores anteriores continuam disponíveis. O código novo chama a validação do diálogo e a auditoria do CCS antes de gerar um pacote.

## Destinos

- Web Component: JavaScript externo, Shadow DOM, CSS externo, texto via textContent; botão/teclado e log acessível. Use o snippet do INSTALAR.txt. Identificadores únicos para projetos diferentes.
- Site independente: index.html com layout responsivo, tema do chat, assets separados.
- PWA: manifest, PNGs de 192 e 512 pixels, service worker com cache dos recursos próprios. Hospede cada projeto em pasta exclusiva HTTPS, ou teste em localhost. Instalação depende do navegador; offline exige primeira carga completa. Não instale sob escopo de outro PWA.
- WordPress/WooCommerce: ZIP de plugin candidato, shortcode e enqueue do script; não modifica checkout nem consulta estoque. Instale em ambiente de desenvolvimento autorizado; valide PHP, tema, cache, CSP e shortcode. A versão atual usa dados públicos e não possui tela administrativa própria.
- Shopify, Wix, Webflow, Squarespace, React, Vue, Angular e Capacitor: orientações de montagem/implantação. Não são plugins nativos ou APKs homologados. Para Shopify, preferir extensões de tema/App Embed; não depender de ScriptTag legado. Para outros CMS, verificar plano e permissões. Iframe opcional usa sandbox allow-scripts, sem permissões adicionais; instalação PWA deve ocorrer na página própria.

HTML continua evoluindo como Living Standard. Referências: https://html.spec.whatwg.org/ ; https://developer.mozilla.org/en-US/docs/Web/API/Web_components ; https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps ; https://developer.wordpress.org/plugins/ ; https://shopify.dev/docs/apps/build/online-store .

## Segurança e limites

O arquivo JS contém o fluxo inteiro: não inclua dados pessoais, segredos, documentos internos ou informações comerciais restritas. A auditoria existente é heurística, não garantia. Não use o widget para autenticação, pagamentos ou operações privadas. Nenhum runtime de terceiros é redistribuído. O código utiliza APIs nativas do navegador. Verifique CSP e políticas de hospedagem; componentes carregam CSS da mesma pasta do script. A integração de backend/API e a publicação real nos CMS exigem etapas próprias.

## Academia

Duas aulas acrescentadas pelo atualizador: 29 — publicar chats em sites e PWA; 30 — entregar chat para CMS e clientes. Contagens previstas após aplicação: 30 aulas, 38 perguntas e 21 etapas do guia original. O teste de interface da Academia é atualizado pelo script, mas não executado nesta bancada.

## Provas locais

521 verificações JavaScript executadas com fixture e referência do interpretador consultado (validação e auditoria simuladas nesta bancada). 500 comparações de comportamento; demais verificações incluem sintaxe dos scripts, manifesto, formatos, ZIP e identificador inválido. O teste `node PROGRAMA_V1/testes/webdelivery_v1217.js` usa os módulos reais da base quando instalado. Dois ZIPs de demonstração passaram em CRC e leitura Python. PHP do plugin passou em `php -l`. O navegador Chromium foi iniciado, mas a navegação ao servidor localhost foi bloqueada pelo ambiente (ERR_BLOCKED_BY_ADMINISTRATOR); não se considera interface, mobile ou offline homologados. WordPress real, demais CMS, regressão integral do CCS e novos executáveis não foram homologados. Os arquivos de demonstração contêm somente dados fictícios.

## Homologação local sugerida

1. Aplique o pacote em cópia do CCS V12.16 e rode `python testar.py` (Python, Node e dependências do projeto necessárias).
2. Abra o Studio pelo iniciador de código-fonte que já usa; abra a nova tela e gere os dois ZIPs.
3. Na pasta DEMO_WEB, execute `python -m http.server 8000 --bind 127.0.0.1` e abra http://127.0.0.1:8000/index.html. Teste menus, texto inválido, reinício, múltiplos widgets, zoom, teclado e celular. Aguarde o service worker controlar a página, desconecte a rede usando DevTools e recarregue index.html; confirme as respostas. Teste atualização do pacote, instalação PWA e cache em Chromium/Firefox/WebKit conforme suporte.
4. Instale DEMO_WORDPRESS.zip em WordPress de teste; ative e use `[ccs_chat_demo_chat]`. Confira o visual, tema e o console. Não publique dados reais sem revisão.
5. Recompile instaladores somente após regressão e homologação. O atualizador não altera instaladores antigos, configurações ou dados de clientes.


---

# CCS V12.16 — candidato: editor de APIs e webhooks

11/12/2026. Incremento da V12.15. Mantém motores, dados, integrações e exportadores anteriores.

Automações → Editor de APIs e webhooks. Importa contratos OpenAPI 3.0/3.1/3.2 em JSON, inventaria operações e motivos de incompatibilidade. Compila somente subconjunto GET 3.0/3.1: servidor HTTPS fixo declarado, path com segmentos simples, parâmetros path/query escalares simples e sem autenticação própria de API. Referências, schemas complexos, parâmetros de header/cookie, escrita, 3.2 e servidores com variáveis não são compilados. Não é validador completo da especificação. Plano CCS API v1 pode ser editado e exportado. Configura mensagens, campo JSON escalar e igualdade tipada opcional. Simulação de resposta fictícia, erros HTTP, dados incompletos, tipos, codificação e parâmetros. Nenhuma requisição externa realizada pelo Studio.

Exportação candidata n8n inativa: Webhook Header Auth → Code valida entrada → IF → HTTP GET com timeout e redirecionamentos desligados → Code extrai somente campo permitido → Respond to Webhook. A origem fixa não garante segurança DNS/SSRF; antes da execução, administrador deve autorizar domínio, bloquear IPs privados/reservados, limitar egress, validar DNS, quotas e logs. Não usar para dados pessoais ou recursos privados. Não guardar credenciais no plano; configure Header Auth no destino. Nenhum runtime externo instalado ou redistribuído. O trabalho acadêmico Telegram permanece separado.

Referências: https://spec.openapis.org/oas/v3.1.html ; https://spec.openapis.org/oas/v3.2 ; https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/ ; https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/ .

Provas: 2046 verificações JS executadas, incluindo 1.000 casos comparando duas etapas do código gerado com o simulador. Reproduzir: node PROGRAMA_V1/testes/api_v1216.js. Não equivale a homologação real de n8n, HTTP, browser ou instalador. Rollback por revert do commit, preservando dados.

## Complemento
Formulário de parâmetros tipados, incluindo seleção de opcionais, carrega plano e gera entrada JSON validada. Duas aulas adicionais na Academia (28 aulas, 36 questões, 21 etapas guiadas originais). Quatro verificações adicionais de campos security malformados. Regressão JS recente: 342 + 116 + 1220 + 2060 + 1655 + 2046 + 4 = 7443 verificações aprovadas. Teste visual adaptado, não executado nesta rodada.


---

# CCS V12.15 — candidato: importadores avançados e compatibilidade

11/12/2026. Evolução incremental da V12.14. Os motores e exportadores anteriores permanecem.

Automações → Importadores avançados. Selecione Activepieces (árvore de trigger/ações ou template flows), Dify (DSL de app com workflow.graph), Flowise (grafo direto ou flowData JSON serializado), Langflow (data.nodes/data.edges). O módulo inventaria nós, conexões, dependências reconhecidas, nós isolados, referências ausentes e possíveis segredos, compara inventário e conexões entre versões e exporta revisão limitada no mesmo formato (título e posição quando suportados). Não executa código importado. Os campos desconhecidos são preservados no JSON representável. Dify YAML é lido via PyYAML SafeLoader com limites, rejeição de duplicatas, aliases, tags, tipos não JSON e inteiros inseguros; a saída .yml usa JSON, sintaxe compatível com YAML, sem comentários ou formatação original. PyYAML é opcional para fonte (pip install PyYAML==6.0.3) e incluído nas dependências de build. JSON permanece disponível sem essa biblioteca. O analisador local não grava projeto no cadastro. Nenhum workflow é enviado a plataforma externa, instalado ou publicado.

O relatório marca todos os nós sem mapeamento semântico validado; não há conversão automática destes quatro formatos para CCS/n8n. Dependências, expressões, código, plugins e segurança exigem revisão. Não utilizar dados pessoais ou segredos; auditoria heurística não é garantia. A edição não modifica status de execução do arquivo original: importe como novo projeto em ambiente isolado e não execute antes de testar.

## Referências
- Activepieces: https://www.activepieces.com/docs/endpoints/templates/schema
- Langflow: https://docs.langflow.org/concepts-flows-import
- Flowise: https://docs.flowiseai.com/contributing ; https://docs.flowiseai.com/api-reference/chatflows
- Dify DSL: https://github.com/langgenius/dify/discussions/31561 ; https://github.com/langgenius/dify

## Verificações
1655 verificações JS executadas sobre exemplos estruturais fictícios: 800 revisões, preservação, análise, comparação, segurança, estruturas inválidas, referências e grafo interno serializado. Teste: node PROGRAMA_V1/testes/imports_v1215.js. Testes Python do leitor YAML incluídos em testar.py (requer PyYAML); dois testes unittest executados com PyYAML 6.0.3 (incluindo dez entradas inválidas); hashes Git dos arquivos locais coincidem com os publicados. Importação real ainda não comprovada. Não equivale a homologar versões reais dos quatro produtos. Sem testes visuais completos ou novos executáveis. Reverter commit para rollback, mantendo dados.

## Academia e regressão adicional
Duas novas aulas e questões, total 26 aulas, 34 questões, 21 etapas guiadas originais. Validação de contagens executada; teste visual adaptado e ainda não executado. Suítes JS repetidas sobre os arquivos publicados: 342 verificações de intercâmbio aprovadas; 116 verificações de recuperação inversa aprovadas; 1220 verificações de diálogo aprovadas; 2060 verificações de edição e canais aprovadas; 1655 verificações de importadores aprovadas.


---

# CCS V12.14 — candidato: edição por cartões e laboratório de canais

11/12/2026. Incremento da V12.13. Não modifica o motor principal, projetos de clientes, exportadores antigos ou instaladores.

## Uso
Automações → Laboratório de fluxos portáteis → Carregar no editor. Os cartões mostram níveis, menus, respostas e conexões de retorno. Editar mensagem/título, criar ramificação, transformar resposta final em menu, ligar a nó existente, editar destino/rótulo/aliases, reordenar e remover opções, desfazer/refazer (50 operações). Toda operação valida o grafo antes de aplicar; remoção de nós desconectados exige confirmação. Atualiza o JSON e invalida a simulação antiga. Não grava no cadastro do cliente. Não é editor gráfico com arrasto.

Automações → Laboratório multicanal. Escolha Discord, Slack, LINE ou Matrix. Inicialize um fluxo, gere eventos fictícios, processe e examine a resposta. O adaptador filtra formatos não suportados, isola estado por plataforma/instalação/conversa/usuário, suprime eventos repetidos durante a sessão e limita capacidade sem remover silenciosamente deduplicação. Nenhuma mensagem é enviada. Sem autenticação externa, persistência de produção ou credenciais. A prévia LINE omite o token real. Discord usa /ccs com opção string mensagem e resposta efêmera; Slack limita-se a DM simples, sem bot/subtype; LINE limita-se a usuário individual; Matrix somente m.text sem criptografia, edições ou threads. Configuração de usuário próprio disponível na biblioteca; aplicação real deve fornecê-la. Não aceitar payloads não verificados em produção.

## Fontes oficiais
- Discord: https://docs.discord.com/developers/interactions/receiving-and-responding
- Slack: https://docs.slack.dev/reference/methods/chat.postMessage/ e https://docs.slack.dev/authentication/verifying-requests-from-slack/
- LINE: https://developers.line.biz/en/docs/messaging-api/receiving-messages/ e https://developers.line.biz/en/docs/messaging-api/verify-webhook-signature
- Matrix: https://spec.matrix.org/latest/client-server-api/

## Provas
2060 verificações executadas em JavaScript: operações e invariantes do editor, 400 sequências de cinco mensagens (2.000 comparações com motor), isolamento, deduplicação, limites e filtros. Arquivo reproduzível: node PROGRAMA_V1/testes/channels_v1214.js. Não são chamadas reais. Regressão geral adaptada, não integralmente executada. Interface não homologada em navegador nesta rodada. Sem novos binários. Próxima etapa: autenticação, adaptadores de transporte, persistência, testes de integração e empacotamento autorizado. Rollback por revert do commit, preservando dados.

## Academia e regressão
Duas aulas adicionais: edição por cartões e simulação multicanal. Total de 24 aulas, 32 questões e 21 etapas guiadas originais. Limites do servidor e testes visuais atualizados; o teste visual não foi executado. Suítes JS de intercâmbio, diálogo e canais repetidas diretamente sobre o código publicado: 342 verificações de intercâmbio aprovadas; 116 verificações de recuperação inversa aprovadas; 1220 verificações de diálogo aprovadas; 2060 verificações de edição e canais aprovadas.


---

# CCS V12.13 — candidato inicial de fluxos portáteis

11/12/2026. Evolução incremental do CCS V12.12. Não substitui o motor conversacional, o editor, a FAQ ou os exportadores anteriores.

## O que foi implementado

Automações → Laboratório de fluxos portáteis: formato CCS Dialogue v1 com menus, opções numeradas, aliases, respostas finais, ciclos com caminho de saída, importação JSON local, validação de referências/alcance/saídas, simulação de múltiplos turnos e comparação de versões. O editor desta etapa é textual JSON, com exemplo pronto; não é editor visual universal. Alterações não são gravadas nos projetos antigos.

Exporta o formato portátil, um workflow n8n candidato com Webhook Header Auth + Code + Respond to Webhook e uma aba Node-RED candidata com Inject/Function/Debug. Ambos são gerados desativados. O mesmo interpretador é usado na simulação e nos códigos exportados. O n8n recebe POST com JSON message/state e devolve message/state/ended/invalid. O chamador deve guardar o estado isolado por conversa; estado não é autenticação. Node-RED demonstra localmente, sem endpoint público. Não suporta ações externas, transações, dados privados, credenciais, ou conversão automática de qualquer fluxo externo. O módulo anterior permanece acessível.

## Provas

1220 verificações executadas no ambiente JS: validação estrutural, opções ambíguas, ciclos, destinos ausentes, estados inválidos, reinício, comparação, bloqueio heurístico de segredos e 600 casos com comparação do resultado da simulação com o JavaScript gerado para n8n e Node-RED (duas verificações por caso). Não representa execução real nos runtimes. Teste reproduzível: node PROGRAMA_V1/testes/dialogue_v1213.js. Suíte geral atualizada; regressão integral, navegador, n8n, Node-RED, instaladores ainda não homologados.

## Próximos incrementos

Editor visual para o formato portátil, adaptadores de canais, importação reversa de modelos reconhecidos, gerenciamento de sessão autenticado, contratos de capacidades e relatório de perdas de conversão. Nenhum runtime externo redistribuído; observar licenças e termos. Reverter o commit para rollback sem excluir dados de clientes.


---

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


---

# CCS V12.11 — candidato de código-fonte: Central de Automações

Data: 11/12/2026. Autor do CCS: Douglas Corrêa Cavasso. Preserva motor, exportadores e dados V12.10. Os EXE/ZIP existentes continuam V12.10 até recompilação e homologação.

## Navegação e uso

Abra **Automações** no Studio local ou o link na Ajuda. Escolha modelo e vários destinos. FAQ usa somente pares revisados do cliente aberto, com correspondência normalizada exata e fallback; não converte motor completo. Consulta HTTPS é GET para URL pública e extrai campo configurado; revise autorização e proteção SSRF do runtime (DNS e IP precisam ser controlados no ambiente de execução). Clima usa Telegram, geocodificação com validação UF, consulta por nome e coordenadas quando necessário, erros e arredondamento. Simulação é fictícia.

n8n gera JSON nativo candidato para 4 modelos; Node-RED gera fluxo FAQ desabilitado (Inject/Debug e HTTP). Outros destinos produzem guias específicos, não JSON importável. Nenhuma integração é publicada automaticamente. A Academia acrescenta três lições sem renumerar anteriores.

## Instalação assistida

Instale e inicie Docker pelo fabricante. O botão verifica contexto local, instala imagem oficial n8n com tag fixa (sugerida 3.5.6), cria volume próprio rotulado e mapeia somente 127.0.0.1:5679. Não modifica 5678, não apaga volumes, recusa atualização automática e colisão de nomes. Não instala Docker/WSL, que dependem de autorização do sistema. Abra instância, crie conta proprietária e chave API n8n; use Importar rascunho (porta 5679 ou 5678), POST /api/v1/workflows sem salvar a chave. Também pode importar manualmente. Se falhar, confira se rascunho foi criado antes de repetir.

Configure Telegram API em Trigger e Send, OpenWeather com HTTP Query Auth (Name=appid), Webhook com Header Auth. Não use token no workflow. O desafio acadêmico usa $env.OPENWEATHER_API_KEY; o modelo CCS prefere credencial nativa sem liberar acesso global ao ambiente. Não substitui a entrega acadêmica. Telegram exige HTTPS público corretamente configurado, proxy autorizado, bot exclusivo e teste real; nunca exponha o Studio ou editor sem proteção. Não use polling e webhook no mesmo bot. Não há criação automática de contas, OAuth, proxy ou credenciais externas.

## Pesquisa de mercado e decisão

- n8n: JSON, API/CLI, Docker. https://docs.n8n.io/hosting/installation/docker/ ; https://docs.n8n.io/hosting/cli-commands/ ; https://docs.n8n.io/hosting/configuration/configuration-examples/webhook-url/
- Node-RED: JSON, eventos e automação local; proteger editor/HTTP. https://nodered.org/docs/user-guide/editor/workspace/import-export
- Activepieces: gatilhos, actions, router e API de flows; versões/licenças variam. https://www.activepieces.com/docs/flows/building-flows ; https://www.activepieces.com/docs/endpoints/flows/create
- Make: blueprints próprios, Connections. https://help.make.com/blueprints
- Zapier: exportação conforme plano e tipo de Zap. https://help.zapier.com/hc/en-us/articles/8496308481933-Import-and-export-Classic-Zaps-in-your-Team-or-Enterprise-account
- Pipedream: passos programáveis e conexões. https://pipedream.com/docs/workflows/
- Power Automate: soluções/Dataverse e referências de conexão. https://learn.microsoft.com/pt-br/power-automate/export-flow-solution
- Botpress, Typebot e Chatwoot: preservados adaptadores experimentais e guias de montagem.
- Licença n8n: criação interna e consultoria têm condições distintas de produtos que permitem a clientes configurar workflows. Confirme autorização comercial antes de distribuir integração comercial. https://support.n8n.io/article/can-i-use-your-license-for-my-use-case

## Testes

Executar: node PROGRAMA_V1/testes/automacoes_v1211.js e python PROGRAMA_V1/testes/test_automacoes_v1211.py. Foram executadas 595 verificações de lógica/estrutura e 18 verificações de código gerado em ambiente JavaScript, incluindo 500 variações e simulação de três cidades. Os nove testes Python do gerenciador foram executados com mocks e o hash do módulo foi conferido com o GitHub. A suíte de regressão geral e a prova de interface da Academia foram adaptadas para a nova versão, mas não foram executadas integralmente. A importação real precisa de n8n operacional. Sem homologação externa, Windows, Docker, Node-RED ou n8n comprovada nesta rodada. Sem recompilação de instaladores.

## Rollback

Reverta commit de código-fonte se necessário. Não apague dados de clientes nem volumes. Parar container CCS preserva dados. Antes de upgrade, faça backup do volume e siga documentação da versão.


Manuais e relatórios anteriores completos no acervo histórico único.

- Revisão 9 (V12.21): CI da revisão 8 confirmado; candidatos Windows gerados; expansão do catálogo de interface para 374 entradas e testes adicionais de módulos especializados. Tradução geral permanece parcial.

- Revisão 10 (V12.21): 456 entradas de interface, tradução de automações e diálogos, janela online Windows bilíngue com opção explícita de idioma, CI da revisão 9 confirmado. Homologação gráfica e licença autoral pendentes.

- Revisão 11 (V12.21): catálogo central com 698 entradas, localização adicional de telas clássicas e correção da verificação de status da automação; testes de interface ampliados.

- Revisão 12 (V12.21): CI da revisão 11 confirmado; catálogo central com 866 entradas; tradução ampliada de conferência detalhada, diagrama, simulação, gravação e treinamento; teste de preservação de cadastro fictício em inglês.

- Revisão 13 (V12.21): homologação da revisão 12 confirmada; catálogo de 989 entradas, localização residual de módulos legados e missões; construção de candidatos completos e verificação dos avisos incorporados. Resultados novos a verificar.

- Revisão 14 (V12.21): instalador completo Windows x64 gerado na revisão 13; ícone macOS corrigido, preparação de dependência ARM64 e teste do aplicativo efetivamente instalado. Linux aguarda AUTHOR_EMAIL.
