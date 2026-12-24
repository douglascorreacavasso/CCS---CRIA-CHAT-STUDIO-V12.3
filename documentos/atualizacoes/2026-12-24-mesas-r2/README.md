# CCS — complemento documental R2 | 24/12/2026
 
**Status: candidata de QA, não release.** Complemento aditivo à ficha oficial e ao [registro R1](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/blob/b675fd7ce55c2cefb35faa0ffb780afcc1f688c9/documentos/atualizacoes/2026-12-24-mesas/README.md). Não substitui o Word, o álbum original ou as funcionalidades históricas. Espelho: [documentação complementar no outro repositório](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/tree/candidate/docs-ccs-mesas-20261224/atualizacoes/2026-12-24/17-CCS-mesas-r2). Código exato: [cd74f8a5](https://github.com/douglascorreacavasso/CCS---CRIA-CHAT-STUDIO-V12.3/commit/cd74f8a5ba5716dd613ef28ad0005dbd23bf64b3), branch `candidate/shell-multichat-state-20261224`. QA isolada 8770; a anterior 8769 permaneceu intacta.

## Mudanças e cobertura
| Mesa / área | Comportamento demonstrado | Limite |
| --- | --- | --- |
| 1 Clientes e projetos | Busca de clientes/chats, cadastro original, importação, lista e biblioteca; persistência independente e família de chats | Mineração anterior preservada; dados selecionados apenas na bancada restrita |
| 2 Construção | Janela simultânea de canvas editável e prévia de atendimento, replay do rascunho antes de salvar | Prévia local, não execução de serviço externo |
| 3 Fluxograma | Edição de blocos, conexões, minimapa, organizar, desfazer/refazer e prévia sincronizada | Revisão salva é fonte da compilação; rascunhos não publicados |
| 4 Conectores | Referências não secretas, Telegram/OpenWeather/GET e New API; multi-turn local em bancada | Nenhum provedor real ou credencial real comprovados |
| 5 Simulação | Mensagens e respostas em fixture, prévia sincronizada com edição | Cenários locais, não execução pública |
| 6 Publicação | Compilação verificável, JSON portátil sem segredos, pré-confirmação para destino n8n e rascunho inativo no fixture | Sem ativação; publicação multi-turn explicitamente bloqueada |
| Casca unificada | Seis mesas com cabeçalho, menus e navegação padronizados; 22 ações originais preservadas, recolhíveis; Academy usa mesma casca | Não é auditoria exaustiva de todos os caminhos legados |
| Biblioteca de dados | Seleção explícita por fonte/campo, negação padrão, dados de outro cliente rejeitados | Não é política universal sobre caminhos legados |
| Multi-chat | Filhos independentes em uma família, fluxo/ID/conectores/histórico/projeções selecionadas; sem cópia integral; persistência de projetos e revisão | Cadastro raiz e p.chat legados preservados; mudanças da raiz não atualizam filhos automaticamente |
| Multi-turn | Pré-validação a partir do grafo salvo, condições, variáveis, encerramento e isolamento de sessões por chat/revisão | Prévia efêmera local, TTL 20 min, 128 sessões, 50 turnos; não exporta estado persistente ao n8n |
| Vídeo | OCR de quadros amostrados com timestamp/digest; teste sintético sem áudio | Não interpreta semântica nem transcreve áudio |

## Evidência de execução e segurança
Relatório de navegador headless + backend HTTP CCS real com fixtures fictícias Clima/Catálogo: [79 de 79 checks](report.json). O relatório também registra persistência após restart, 21 nós/25 conexões iniciais, alteração real do grafo para 24/28 e segundo fluxo 9/9. Guardas do estado temporário: 6/6; núcleo nativo anterior: 595/595; conectores: 25/25; compilação New API: 20/20; partida existente em fixture: 14/14; GET: 8/8; OCR de vídeo: 4/4. São suítes distintas informadas pelo responsável técnico, não números a somar nem certificação de produção. O relatório anexo cobre especificamente os 79 checks.

A tentativa real única, autorizada, de iniciar n8n existente ficou sem confirmação: engine Docker tornou-se indisponível, health não confirmado. Não houve credencial real, novo cadastro, novo volume ou ativação; nenhuma nova tentativa nesta rodada. Demonstrar n8n real exige revalidar destino e health, credenciais e leitura controlada, com a autorização correspondente. Para multi-turn persistente, adapter autenticado por tenant/chat/canal/conversa, idempotência, digest/revisão, exclusão após TTL e testes de concorrência/restart/replay permanecem trabalho futuro. [Data Tables n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datatable) são opção de arquitetura, não prova de atomicidade ou compatibilidade da instalação.

## Capturas reais do navegador
Originais PNG capturados durante a suíte real com fixtures fictícias, não mockups gráficos. Conferência de conteúdo por OCR das 9 imagens: nomes de demonstração, e-mail inválido intencional, endpoints públicos e local; não há credencial real visível. A imagem de publicação mostra configuração/compilação, não comprovação de exportação real. A publicação deste complemento é exclusiva de branch candidata; não altera main, Word, álbum anterior ou instalação estável. [Hashes SHA-256](SHA256SUMS.txt).

### Mesa 1 — clientes e busca unificada

![Mesa 1 — clientes e busca unificada](capturas/mesa01-clientes-fixture.png)

### Mesa 1 — biblioteca: permissões por campo

![Mesa 1 — biblioteca: permissões por campo](capturas/mesa01-biblioteca-fixture.png)

### Mesa 1 — família de chats e seleção restrita

![Mesa 1 — família de chats e seleção restrita](capturas/mesa01-multichat-fixture.png)

### Mesa 2 — edição do rascunho + prévia simultânea

![Mesa 2 — edição do rascunho + prévia simultânea](capturas/mesa02-construcao-fixture.png)

### Mesa 3 — canvas e prévia

![Mesa 3 — canvas e prévia](capturas/mesa03-fluxograma-fixture.png)

### Mesa 4 — referências e configuração de conectores

![Mesa 4 — referências e configuração de conectores](capturas/mesa04-conectores-fixture.png)

### Mesa 4 — pré-validação local multi-turn, publicação bloqueada

![Mesa 4 — pré-validação local multi-turn, publicação bloqueada](capturas/mesa04-multiturn-fixture.png)

### Mesa 5 — simulação e treino na casca unificada

![Mesa 5 — simulação e treino na casca unificada](capturas/mesa05-simulacao-fixture.png)

### Mesa 6 — JSON portátil, destino e controles de confirmação

![Mesa 6 — JSON portátil, destino e controles de confirmação](capturas/mesa06-publicacao-fixture.png)

