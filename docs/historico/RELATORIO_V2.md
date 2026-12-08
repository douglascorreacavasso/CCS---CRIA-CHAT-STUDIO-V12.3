# Cria Chat Especializado — revisão incremental V2

## Escopo
RAR original: 34.846 entradas, aproximadamente 595 MB descompactados. Foram extraídos os arquivos próprios PROGRAMA_V1, TELAS_V2 e documentos/imagens da raiz; a biblioteca MATERIAL_BASE e o backup histórico permanecem no RAR original. O pacote desta revisão é uma atualização do núcleo próprio, não uma cópia integral do RAR. Preserve o original. Não foi encontrado no núcleo um aplicativo principal que conecte as 15 telas ao Python; as telas são mockups com dados demonstrativos e dependências externas da moldura e do servidor de feedback.

## Arquitetura identificada
- analisador.py: extração heurística de empresa, catálogo, contatos, horários e FAQ.
- roteiros.py: seis famílias de atendimento e leitura de modelos.
- web/motor.js: regras, gatilhos, aproximação lexical, estado e pedidos.
- grafo.py: registro de conversas, pesos, frases ensinadas e desenho do grafo. Não equivale a treinamento neural.
- emissor.py: cinco destinos, templates JS/HTML/Python e ZIP.
- manual_pdf.py: gerador de manual com ReportLab.
- TELAS_V2: 15 protótipos navegáveis, não integrados nesta revisão.

## Alterações aplicadas
- Motor: preserva sublinhados em comandos #acao; bloqueia ação de finalização direta por botão forjado; mantém confirmação quando resposta ambígua; impede confirmação com negação explícita; impede endereço/pagamento sem pedido confirmado; limpa estado ao iniciar pedido depois de finalizar; responde a ID de produto inválido; restringe ações de produto conforme tipo; evita propriedades herdadas na tabela de falas e frases aprendidas.
- Webhooks Meta: assinatura obrigatória, token de verificação não vazio, POST obrigatório e captura de falhas na leitura do corpo. Requer configuração real de APP_SECRET.
- Núcleo servidor: limite de 5000 sessões, expiração e limpeza de opções durante novos atendimentos; limite de corpo em bytes, montagem UTF-8 após recepção. Ainda sem isolamento forte por tenant, persistência de sessão ou limitação por IP.
- Emissor: valida ID, usa sufixo único para pasta, escapa título HTML e neutraliza fechamento de comentário JS no cabeçalho.
- Roteiros: novos modelos de agendamento não prometem reserva efetiva sem integração de agenda.
- CLI: cria JSON a partir de texto e exporta destinos selecionados; permite revisão humana antes de exportar.

## Como usar (Windows/Linux, Python 3 e Node.js 18+)
No terminal dentro de PROGRAMA_V1:
```
python cli.py criar testes/bella_massa.txt bella.json --id bella --tipo atendimento
node testes/regressao.js ./bella.json
python cli.py exportar bella.json saida --destinos site whatsapp instagram windows janela
```
Depois, abra exemplo.html do pacote site. Revise todo JSON antes de exportar. Não implante os servidores publicamente ainda.

## Testes realizados
- 12 assertions de regressão aprovadas após detectar e corrigir o problema de normalização dos comandos.
- compilação Python e node --check dos arquivos JS próprios: aprovadas.
- geração dos 5 destinos com fixture Bella Massa: concluída; JS emitidos passam node --check.
- Não testados: navegador real, WhatsApp/Instagram reais, Windows UI Automation, entrega de pedidos, agendamento real, manual PDF e desempenho em produção.

## Pendências prioritárias
P0: autenticação e isolamento das sessões do servidor site (pessoa informada pelo cliente), CORS restritivo, consentimento/retenção e minimização de logs, evitar reenvio de snapshots completos e duplicidade, verificação de webhooks com bytes brutos e idempotência persistente, proteção contra abuso, validação de links, revisar dados internos exportados. O servidor atual não é seguro para exposição pública.
P1: interface funcional conectada ao núcleo, cadastro/persistência/versionamento por cliente, editor de fluxos e simulação; validação de preços, tamanhos, quantidades, ambiguidades, pagamento e estoque; separar pedido solicitado de pedido aceito e notificação real de atendente; agenda com disponibilidade e confirmação; revisar regras de finalização dos seis tipos.
P2: aprendizado supervisionado com aprovação, origem e isolamento por cliente; grafo de fluxo e grafo de conhecimento distintos; avaliação de intenções, métricas de precisão, testes por cenário; orçamento configurável com fontes e data, exportador seguro de integração com site do cliente, atualização/rollback de bots.
P3: auditoria de licenças e engenharia reversa dos materiais externos, análise de dependências e implantação; validação de todos os destinos reais. Nenhum desses itens foi declarado concluído.
