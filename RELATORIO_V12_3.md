# V12.3 — Mineração, diagramas, demonstrações e qualificação

## Alterações aplicadas
- Cadastro integrado de fontes (até 20 arquivos de 25 MiB): texto, CSV, HTML, DOCX, XLSX, PPTX, PDF e imagens. Texto extraído revisável; não são armazenados os binários originais.
- OCR com Tesseract ou fallback nativo Windows (Windows OCR com idioma disponível). PDFs digitalizados passam por renderização e OCR, com limite de 30 páginas OCR; páginas não lidas ficam registradas como pendências. O OCR nativo Windows não foi executado neste ambiente.
- Revisão dos dados, edição das pendências e FAQ, regra de mineração genérica com reanálise e isolamento de valores por cliente. Corrigida a reabertura das fontes e a perda de edição de pendências.
- Diagrama visual e textual sincronizados; novos blocos, conexões, movimentação, validação, caminho animado, gravação de posições. O início personalizado é opcional. Ações comerciais nativas continuam separadas.
- Simulação com saudação do fluxo ativo, gravação exclusiva do chat; correção do ciclo de gravação ao trocar de página/cliente. MP4 quando disponível, WebM como fallback.
- Ensino de frases e até 30 variações, FAQ com origem, perfis e cenários. Catálogo procedural de 10.000 cenários, seleção individual/lote, relatórios HTML/JSON e correção sugerida de associações informativas com regressão.
- Tutorial de 21 etapas atualizado para cadastro por fontes, pendências, diagrama, vídeo, treino e provas. Quiz e pontuação preservados.
- Windows x64 e ARM64: instaladores online recompilados com a versão 0.12.3, código embutido e dependências de PDF/OCR. Página pública e documentação GitHub atualizadas.

## Resultados
- Suítes históricas V2–V12: 130 verificações aprovadas na regressão executada durante a revisão. Suite V12.3: 13 testes aprovados após o ajuste final do reconhecimento de catálogo.
- Chromium: interface real testada com HTML/JS/CSS servidos pelo backend e API HTTP real por ponte de Playwright. O ambiente bloqueia navegação direta ao localhost. Cadastro, OCR, reanálise, aprendizagem de rótulo, conexão visual, modo textual, simulação, exportação de vídeo e relatório foram verificados. Academia testada separadamente com API simulada.
- Vídeo MP4 gerado no Chromium, H.264, 720 × 900, duração aproximada de 1,39 s. Exemplo de teste fictício em docs/demonstracao.mp4.
- Bancada de 10.000 cenários (19.000 turnos) com Bella Massa: 7.000 aprovações iniciais, 9.800 depois de corrigir o oráculo de encaminhamento humano solicitado e a interpretação de consultas explícitas de catálogo. 200 falhas de intenção restantes, associadas ao prefixo técnico de confirmação. 3.000 cenários demandam avaliação de conteúdo; não são homologação. A elevação combina correção do teste e do motor, não é uma medida independente de inteligência. Não foram executadas 100 empresas reais.
- Instaladores PE GUI compilados para as duas arquiteturas. A verificação do pacote embutido e dos downloads está em TESTES_EXE_V13.txt.

## Limites
- Windows nativo, OCR WinRT, instalação de dependências e codecs Electron no Windows não homologados. Instaladores online não assinados. Linux/macOS dependem das releases.
- OCR de documentos Office focado em textos extraíveis; não interpreta completamente elementos gráficos ou imagens internas. A revisão é obrigatória.
- Não substitui o sistema comercial por um diagrama universal nem corrige automaticamente toda falha de fluxo. Aprendizado de rótulos é baseado em regras; autocorreção limitada a associações seguras.
- Exportação continua experimental; as provas desta bancada não validam os canais externos.
- Acervo MATERIAL_BASE externo do RAR original não foi duplicado; não é dependência operacional.

## Reprodução
`python testar.py`, `python desktop/test_feedback.py`, `python desktop/test_academy.py`, `python desktop/stress_full.py`, `python desktop/test_bootstrap.py` (dependências de desenvolvimento e Chromium/Playwright para testes visuais).
