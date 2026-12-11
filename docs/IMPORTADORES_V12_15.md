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
