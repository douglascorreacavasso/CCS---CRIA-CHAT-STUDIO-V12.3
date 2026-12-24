# CCS — Climex, R12 (24/12/2026)

Candidata experimental: fonte exata de quatro arquivos do CCS local verificado, reproduzida em `overlay/PROGRAMA_V1`. **Não é retrofit completo, merge, instalador nem promoção da instalação.** A composição local partiu de R38, OpenWeather Env R1 + Município R2 e Docker Lifecycle R1. Para reproduzir, primeiro compor as bases fixadas em manifest.json (lifecycle no CCS e no New API), aplicar o overlay preservando os demais componentes e executar os testes em cópia isolada, sem sobrescrever dados de cliente. O código de atualização/panels exige os módulos das respectivas bases. A branch original permanece intocada.

## Evidências
- Fluxograma de 36 nós: fluxo existente Climex atualizado por CCS; sem criar outro workflow ou credencial. A inspeção compara nome e identidade, vínculo Telegram ativo, quantidade de nós, gatilho e digest; atualização PUT seguida de GET. Preserva IDs por nome, webhookId e credencial já cadastrada; exige os escopos workflow:read, workflow:update, credentials:list. No ensaio local real, persistiu o workflow ativo e sua versão correspondente.
- A API OpenWeather usa a referência de ambiente fixa, não o valor da chave no JSON. Catálogo IBGE e ranking opcional preservam a resolução por município. 
- 1.000/1.000 simulações R12, oito grupos, 12 verificações de roteador compilado e 20 de parser compilado indicados no resumo local. A resposta de despedida “Não . Obrigado” foi corrigida e exercitada na GUI com fixture. A imagem da simulação é explicitamente fictícia.
- O teste real Curitiba sobre limiares R11 verificou 10 cenários e o usuário confirmou recepção de temperatura 33°C com dica. São evidências do ensaio local, não chamadas novas do processo de publicação.
- Trabalho acadêmico publicado separadamente: https://github.com/douglascorreacavasso/chatbot-telegram/commit/fbdf81d6ba37c6c37c61ed72255cf7ba869c4a0c
- Não há homologação universal de outros clientes, promoção para main ou instalador, nem reteste independente integral em todos os ambientes. Um estado remoto alterado exige nova inspeção. Não exportar segredos, históricos, execução real, IDs remotos ou recibos privados.

## Telas do CCS
![Fluxograma](prints/climex-ccs-flow-fit-r12-20261224.png)
![Simulação R12 com dados fictícios](prints/climex-ccs-real-sim-r12-20261224.png)
![Atualizar workflow existente, campos vazios](prints/climex-ccs-update-button-r12-20261224.png)
