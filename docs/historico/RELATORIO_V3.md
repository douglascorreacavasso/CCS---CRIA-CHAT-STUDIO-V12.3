# CRIA CHAT ESPECIALIZADO — V3 | Integração incremental e justificativas

## Escopo e base
Continuação de CRIA_CHAT_V2_REVISAO.zip, com leitura de DESENHO.md, ESTADO.md, TELAS_V2/NAVEGACAO.md e código dos motores. O projeto original prevê formulário, conferência humana, edição de fluxo, simulação, treinamento, provas, exportação, orçamento e monitoramento. Os quinze protótipos V2 continuam intactos. A V3 adiciona uma interface operacional separada com as mesmas quinze seções, sem afirmar que reproduz os layouts originais pixel a pixel.

## Alterações e por que foram feitas
| Arquivo novo | Alteração | Justificativa |
|---|---|---|
| PROGRAMA_V1/studio_server.py | API local conectada aos motores Python | Os mockups não conseguiam executar análise, persistência, treino e exportação reais. |
| PROGRAMA_V1/studio_server.py | Cadastro JSON por cliente, ID validado, escrita atômica, revisão otimista e lock | Evitar sobrescrever clientes e alterações feitas em outra janela; separar dados de projetos diferentes. |
| PROGRAMA_V1/studio_server.py | Conferência explícita de dados e validação de preços/IDs | Extração heurística pode errar; impedir gravação de preços negativos, não finitos e IDs duplicados. Validação ainda não é completa. |
| PROGRAMA_V1/studio_server.py | Preservação das IDs e ações das falas editadas | Permitir personalização de textos e gatilhos sem quebrar os comandos que o motor reconhece. |
| PROGRAMA_V1/studio_server.py | Ensino explícito por cliente, usando grafo.py | Evitar promoção automática de frases entre empresas, respostas não verificadas e vazamento de dados por aprendizado global. |
| PROGRAMA_V1/studio_server.py | Provas vinculadas ao hash do chatbot e invalidadas após mudanças de dados, falas, ensino e cenários | Uma prova antiga não deve autorizar emissão de uma versão alterada. |
| PROGRAMA_V1/studio_server.py | Emissão experimental apenas após aprovação das provas básicas atuais e confirmação exata do nome | Permitir testar a cadeia de exportação antes de completar o portão formal de produção. Não substitui as 50 provas, 48/50, verificação de diferenças, becos e laços descritas no protótipo. |
| PROGRAMA_V1/studio_server.py | Servidor loopback, validação Host/Origin, token local, limite de corpo | Reduzir acesso externo e requisições indevidas. Não equivale a autenticação multiusuário ou segurança de produção. |
| PROGRAMA_V1/studio/runner.js | Executor de provas com motor JS original | Testar o comportamento real do bot, não simular aprovação por números fixos. Cenários exigem intenção esperada no último turno. |
| PROGRAMA_V1/studio/index.html, app.js, style.css | Interface local responsiva, navegação, dados editáveis, falas, simulação e treinamento | Tornar utilizáveis os motores existentes, com visual verde inspirado nos protótipos e sem depender da moldura externa. |
| PROGRAMA_V1/testes/studio_v3.py | 12 testes automatizados novos | Cobrir persistência, segurança básica, isolamento, revisão, preço, edição, cenário, provas, emissão e HTTP. |
| PROGRAMA_V1/testes/navegador_v3.py | Roteiro de teste ponta a ponta Chromium | Permitir repetir cadastro até emissão no navegador; execução aqui bloqueada pelo ambiente. |
| INICIAR_V3.bat, LEIA_V3.md | Inicialização Windows e instruções | Evitar exigir que o usuário monte o ambiente por tentativa e erro. |

## O que foi preservado
Os motores analisador.py, roteiros.py, grafo.py, emissor.py, manual_pdf.py, web/motor.js, modelos de integração e CLI da V2 não foram alterados nesta leva. As 15 telas V2, suas imagens e documentação permanecem como referência. Não foi duplicada a biblioteca MATERIAL_BASE do RAR original. A V3 não adiciona modelo neural nem treinamento autônomo.

## Estado por seção
- Início, Cliente, Conferir dados: cadastro, extração de texto e revisão JSON persistente.
- Fluxo: edição de textos e gatilhos existentes; ainda sem editor visual de nós e conexões.
- Simular: interface usa diretamente o motor JS existente; estado em memória no navegador.
- Treino: ensino explícito e cenários com expectativa de intenção, isolados por cliente.
- Provas: testes básicos reais e cenários cadastrados; portão formal de 50 ainda pendente.
- Exportar/Pacote pronto: geração experimental dos cinco destinos; caminhos locais, sem homologação.
- Instalados: registro manual, sem consulta remota ou monitoramento.
- Manual: chamada do gerador PDF existente; dependência ReportLab.
- Grafo: inspeção dos nós e arestas em JSON, sem visualização gráfica interativa.
- Orçamento: pendente, não inventa valores de mercado.
- Configurações/Ajuda: informativas; tabela Meta, configurações avançadas e F1 contextual pendentes.

## Resultados realmente observados
12 testes V3 aprovados, 12 assertions V2 aprovadas; sintaxe Python e JS validada. Cinco destinos gerados no teste de integração, em diretório temporário. Manual PDF de exemplo gerado: cinco páginas, 28.492 bytes, texto extraível; layout não auditado. Servidor HTTP respondeu 200 ao acesso autorizado e 403 sem token. Chromium retornou ERR_BLOCKED_BY_ADMINISTRATOR antes de carregar a página local; interface não homologada em navegador. Não foram realizados 100 mil ciclos, testes das plataformas Meta, automação real do Windows nem teste em produção.

## Decisões e limitações
- Interface nova separada, não substituição dos protótipos; mantém possibilidades de refinamento visual posterior.
- Persistência JSON escolhida para reduzir dependências e permitir inspeção local; não é banco robusto multiusuário. Não há backup automático, criptografia ou migração de schema.
- Provas básicas habilitam somente pacotes experimentais, gravados em exportados_experimentais. O portão formal de produção ainda está pendente. O emissor original continua acessível por CLI como na V2.
- Validação de entradas parcial; não expor o servidor nem exportações a uso público sem revisão de privacidade, segurança e homologação.
- A navegação das quinze seções foi implementada, mas não todas as funcionalidades projetadas; navegador e Windows precisam de validação adicional.

## Próxima leva recomendada
V4: completar formulário guiado, edição de catálogo sem JSON, editor visual com grafo de fluxo separado do grafo de conhecimento, histórico e rollback de revisões, persistência mais robusta e portão formal de provas. Depois integrar orçamento com dados de mercado datados, aprendizado supervisionado avançado e monitoramento real.
