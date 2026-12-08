# Cria Chat Studio V6 — Dez melhorias, primeira implementação
Base: V5 Distribuição e DESENHO.md. Autor do projeto: Douglas Corrêa Cavasso.

| Melhoria | Implementação | Justificativa / limites |
|---|---|---|
| Treinamento ocioso | Timer local de 60 s, acionado pelo operador, executa uma rodada candidata | Evita interromper a operação; não é serviço permanente nem treino durante PC desligado |
| Aprendizado reaproveitável | Biblioteca de frases sintéticas aprovadas, indexadas por ação, importação explícita | Não compartilha conversas nem dados privados; não generaliza automaticamente textos reais |
| Especializações | 20 segmentos com perguntas específicas | Evita entrevistas genéricas; ainda não são 20 motores comerciais completos |
| Entrevistador | Formulário adaptativo ao segmento com lacunas e persistência | Reduz omissões; respostas ficam no dossiê da entrevista, não alteram automaticamente preços ou catálogo |
| Inteligência híbrida | Motor original lexical/grafo + fallback de edição de distância, limitado a consultas não transacionais | Melhora tolerância a erros; não possui LLM, embeddings ou memória contextual avançada |
| Simulação | 5 estilos sintéticos, frases por intenção, comparação baseline/candidato e regressões | Testa comportamento real; não são 100 agentes independentes nem conversas realistas completas |
| Incorporação | HTML estático + cópia original + widget exportado, exige provas atuais | Preserva arquivo original; não migra React/WordPress, não copia recursos externos, não valida CSP/navegador |
| Personalização | Nome público, cor, posição e três tons (fallback de linguagem) exportados | Preserva identidade comercial; tom ainda limitado à resposta de não entendimento |
| Orçamento/documentação | Cálculo Decimal, proposta HTML versionada, manual PDF V5 preservado | Evita preço impreciso; valores definidos pelo operador, sem pesquisa atual de mercado |
| Pós-venda | Registro local de manutenção com data, status e versão | Permite acompanhamento; sem telemetria, atualização remota ou SLA automático |

## Segurança e decisões
- Não substituir o núcleo existente; rotas novas usam token, revisão, persistência e validação existentes.
- Candidato de aprendizado é separado do bot ativo. Promoção exige ganho, ausência de regressões observadas e hashes atuais de configuração e cenários.
- Importação direta da biblioteca é explícita e invalida provas. Nenhuma exportação de produção foi liberada.
- A integração de HTML preserva original e não executa o HTML no Studio; a cópia gerada pode executar os scripts originais quando aberta, devendo ser de fonte autorizada.
- Não há homologação nativa dos instaladores, GitHub Releases, navegador ou plataformas reais nesta entrega. O instalador continua configurado como na V5.
- Biblioteca de referência original não incluída novamente. Contato e licença continuam pendentes.
- Testes de treinamento incluem frases usadas na construção do candidato; não comprovam generalização. Não foram executados milhões de cenários.

## Arquivos
PROGRAMA_V1/studio_growth.py, studio_server.py, studio/growth.js, studio/app.js, studio/index.html, web/motor.js, emissor.py, modelos/widget_ui.js, testes/studio_v6.py, package.json, README.md e documentação.

## Uso
Iniciar o servidor com INICIAR_V6.bat (Python e Node para código-fonte), abrir http://127.0.0.1:8765, cadastrar/abrir cliente e selecionar Produção V6. Para distribuição empacotada, seguir LEIA_DISTRIBUICAO.md; o GitHub Actions ainda precisa compilar e homologar.
