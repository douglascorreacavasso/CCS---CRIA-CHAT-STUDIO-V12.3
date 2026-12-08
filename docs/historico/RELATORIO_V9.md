# V9 — Especializações e curadoria comercial
Base: V8. Alterações aditivas; motor de conversação e exportadores anteriores preservados.

- Catálogo de 100 segmentos: 20 existentes e 80 novos com perguntas específicas. Reduz lacunas na entrevista; não equivale a 100 motores comerciais completos.
- Entrevista adaptativa: salva respostas e pendências, usa analisador existente para propor dados. Evita publicar informações não confirmadas.
- Rascunho de fluxo: menu, consultas por assunto e encaminhamento; não executável pelo motor atual. Prepara o editor visual.
- Importadores locais TXT, CSV, HTML, DOCX, XLSX, PDF textual: extração com limites, SHA-256, proposta de análise. HTML não executa scripts nem acessa rede. Não suporta OCR, DOC/XLS legados, fórmulas Excel sem cache ou layouts complexos. Limite de upload 1,3 MB, texto 100 mil caracteres. XML e ZIP possuem limites básicos; arquivos hostis não foram auditados exaustivamente.
- FAQ confirmada com origem declarada: rejeita pergunta duplicada normalizada, incrementa versão e invalida provas. Não transfere dados entre clientes. Origem é metadado separado, não incluído no histórico restaurável anterior.
- Consistência comercial: detecta campos pendentes, preços ausentes, tamanhos duplicados e respostas conflitantes. Não confirma veracidade de políticas.
- Interface: seção Especializações V9; integração com API autenticada e controle de revisão existente.
- Dependência pypdf adicionada à configuração de build; empacotamento nativo não executado.

Pendências: regras transacionais por segmento, treinamento específico, memória multiassunto, editor avançado de personalidade, contradições durante conversas, importação remota por URL, fluxo executável, validação visual em navegador e homologação dos instaladores. Exportações permanecem experimentais. A biblioteca de referência do RAR original não foi duplicada.

Testes: ver TESTES_V9.txt. 71 testes Python (12 novos + 59 anteriores), 19 verificações JS (12 regressão + 7 V7). Não são provas de homologação comercial.
