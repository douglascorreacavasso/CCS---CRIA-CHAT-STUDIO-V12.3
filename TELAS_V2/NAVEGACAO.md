# Cria Chatbot — mapa de navegação (TELAS_V2)

*Telas propostas pelo Claude em 16/11/2026. São um protótipo de programa do Windows: moldura comum `_MOLDURA_WINDOWS`, visual próprio em `criachat.css` (verde #16a34a), 1440×900. Um script conferiu os links das 15 telas: nenhum aponta para tela que não existe. O programa ainda não existe: isto é só o desenho.*

Cliente de exemplo em todas as telas: **Pizzaria Forno da Vila** (Campinas/SP). O nome do cliente aberto aparece sempre em verde na barra de título.

## Barra de abas (igual em todas as telas)

| Aba | Vai para |
|---|---|
| Início | tela_01_inicio.html |
| Cliente | tela_02_formulario.html (a tela 03, de conferir os dados colados, abre a partir da 02) |
| Fluxo | tela_04_fluxo.html |
| Simular | tela_05_simular.html |
| Treino | tela_06_treino.html |
| Provas | tela_07_provas.html |
| Exportar | tela_08_exportar.html (a tela 09, do pacote pronto, abre depois de "Gerar pacotes") |
| Orçamento | tela_10_orcamento.html |
| Instalados | tela_11_instalados.html |
| Manual | tela_12_manual.html |
| Grafo | tela_13_grafo.html |
| Config. | tela_14_configuracoes.html |
| Ajuda F1 | tela_15_ajuda.html |

## Caminho principal

`01 Início → 02 Formulário → 03 Conferir dados → 02 (passo 3 conferido) → 04 Fluxo → 05 Simular → 06 Treino → 07 Provas → 08 Exportar → 09 Pacote pronto → 11 Instalados`

O orçamento (10) pode ser feito logo depois do formulário, porque os pré-requisitos e os prazos já estão no passo 7 do formulário. O manual (12) é gerado junto com o pacote.

**Portões (o botão fica desligado até a condição valer):**
- 02 → 04: "Gerar fluxo" só liga com todos os campos obrigatórios preenchidos.
- 07 → 08 → 09: "Gerar pacotes" exige provas ≥ 48/50 com as diferenças vistas, 0 becos sem saída, 0 laços sem limite, os caminhos sem prova aceitos e o nome do cliente confirmado.
- 10: o PDF trava se a tabela da Meta passou da validade.

## Tela por tela

### tela_01_inicio.html — Início
| Botão | Destino |
|---|---|
| Novo cliente / barra "Novo" / cartões Pizzaria, Loja, Serviço | 02 |
| Bots no ar / barra "No ar" | 11 |
| Abrir (Forno da Vila) | 04 |
| Abrir (Sorriso Pleno, Doces da Lu) | 02 |
| Ver (Patas & Cia) | 10 |
| Ver (Ótica, Studio Move) | 11 |
| Aviso "Studio Move não responde" / "Correção v1.1" | 11 |
| Aviso "Sorriso Pleno: prazo de guarda" | 02 |
| Aviso "Tabela da Meta em dia" | 14 |
| Barra: Modelos | 06 · Preços → 10 · Grafo → 13 · Config. → 14 · Ajuda → 15 |

### tela_02_formulario.html — Formulário do cliente
| Botão | Destino ou ação |
|---|---|
| Colar texto ou PDF do cliente / barra "Ler texto" | 03 |
| Gerar formulário para o cliente | ação: cria um formulário HTML offline com os exemplos do modelo, que o cliente preenche e devolve |
| Gerar fluxo | 04 (desligado enquanto faltar obrigatório; o link "Fluxo" no texto mostra para onde vai) |
| Barra: Orçar | 10 · Ajuda → 15 · LGPD → ação: abre o quadro "Humano, dados e contrato" |

### tela_03_conferir_dados.html — Conferir dados colados
| Botão | Destino ou ação |
|---|---|
| Confirmar e usar como cardápio | 02 (passo 3 marcado como conferido, com a data) |
| Mandar a tabela ao Renato conferir | 02 (ação: gera a lista item/preço em PDF; o cardápio fica "aguardando cliente") |
| Barra: Formulário | 02 · Ajuda → 15 · Abrir PDF / Foto do cardápio → ação: lê outro arquivo na mesma tela |

### tela_04_fluxo.html — Fluxo
| Botão | Destino ou ação |
|---|---|
| Simular / barra "Simular" (F5) | 05 |
| Provas | 07 |
| Regenerar do formulário | ação: mostra as diferenças lado a lado e junta; o que foi editado à mão (lilás) nunca é apagado |
| Dividir em 2 listas / Só no WhatsApp | ação: corrige o aviso do verificador |
| Barra: Mensagem, Botões/lista, Condição, Pergunta, Humano, Webhook | ação: ferramentas de desenho na lona |

### tela_05_simular.html — Simular conversa
| Botão | Destino ou ação |
|---|---|
| Aprovar esta conversa | ação: episódio `douglas_feedback` no grafo (peso pode passar de 0,60) |
| Corrigir a resposta selecionada | ação: edita a resposta; o escopo padrão é "só este cliente" |
| Guardar como cenário deste cliente / barra "Guardar cenário" | 06 |
| Rodar a bateria de provas | 07 |
| Barra: Ver no fluxo | 04 · Cliente simulado, Aparelho, Hora → ações de ajuste na mesma tela |

### tela_06_treino.html — Treino e cenários
| Botão | Destino ou ação |
|---|---|
| Promover (você aprova) | ação: grava só a estrutura limpa na biblioteca geral do ramo, como receita |
| Ajustar a limpeza | ação: marca à mão um campo que a limpeza deixou passar |
| Abrir o grafo / barra "Grafo" | 13 |
| Barra: Provas | 07 · Ajuda → 15 |

### tela_07_provas.html — Provas
| Botão | Destino ou ação |
|---|---|
| Rodar de novo | ação: nova rodada (o Typebot local só liga nesta hora) |
| Ir para exportar / barra "Exportar" | 08 |
| Corrigir no fluxo | 04 |
| Barra: Simular | 05 |

### tela_08_exportar.html — Exportar
| Botão | Destino ou ação |
|---|---|
| Gerar 6 pacotes | 09 |
| Barra: Manual | 12 · Versões → 14 |
| Marcar/desmarcar destino | ação: o verificador roda de novo para aquele destino |

### tela_09_pacote_pronto.html — Pacote pronto (resultado)
| Botão | Destino |
|---|---|
| Registrar instalação / barra "Instalar" | 11 |
| Abrir o manual / barra "Manual" | 12 |
| Voltar ao fluxo | 04 |
| Barra: Formatos | 08 |

### tela_10_orcamento.html — Orçamento
| Botão | Destino ou ação |
|---|---|
| Ver prévia e gerar PDF | ação: PDF com a assinatura do Douglas (trava se a tabela da Meta venceu) |
| Exportar bot | 08 |
| Barra: Base | 14 · Pré-requisitos → 02 |

### tela_11_instalados.html — Bots instalados
| Botão | Destino ou ação |
|---|---|
| Rodar provas do Studio Move | 07 |
| Instalar v1.3 na Forno da Vila | 09 |
| Avisar a dona / Ver registro | ação: mensagem pronta / registro do sinal de vida |
| Barra: Clientes | 01 |

### tela_12_manual.html — Manual do cliente
| Botão | Destino ou ação |
|---|---|
| Gerar PDF / HTML / DOCX | ação: salva o manual no pacote |
| Voltar à exportação | 08 |
| Barra: Pacote | 09 |

### tela_13_grafo.html — Grafo de aprendizado
| Botão | Destino |
|---|---|
| Barra: Treino | 06 |
| Buscar, Episódios, Regras, Nerael | ações de filtro na mesma tela |

### tela_14_configuracoes.html — Configurações
| Botão | Destino ou ação |
|---|---|
| Ver no orçamento | 10 |
| Importar CSV da Meta | ação: nova tabela com data; orçamentos antigos não mudam |
| Ver histórico | ação: lista das tabelas anteriores |

### tela_15_ajuda.html — Ajuda e modo instrução
| Botão | Destino |
|---|---|
| Cartões 1 a 8 do caminho | 02, 03, 04, 05, 06, 07, 08, 11 |
| Ver um manual de cliente | 12 |
| Voltar ao início | 01 |
| F1 (em qualquer tela) | liga e desliga os balões amarelos sobre as ferramentas |
