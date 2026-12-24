# CCS — Seleção por projeto de destino n8n R2 (candidata)
Base CCS 48c3f450d988741fc0f19b472aceb65d5a181547. New API R2 pin blob `28e23765d31e3c06181e5c98a7090bfad7635f41`, [código e regressões](https://github.com/douglascorreacavasso/New-API/tree/7ad924c81cfa8412b2878cfbe505a1f7e0c1095a/programa/candidato).

## Uso no programa
Clientes → Abrir cliente → Mesas do projeto · Chat e integração n8n → 6 · Publicação deste cliente → Destinos n8n · perfis existentes.
1. Salve os conectores da revisão atual. Carregue os perfis autorizados.
2. Selecione o destino; a interface exibe label, runtime e endereço. Nenhum fallback automático. Confirme e informe chave da operação em campo mascarado.
3. Verificar/conectar realiza health, readiness e identidade autenticada pela âncora cadastrada. Mostra estado e digest. Se Podman local rootless já cadastrado e inequivocamente parado, habilita partida existente, com nova confirmação e chave. Outras plataformas não recebem start por este módulo.
4. Para identidade confirmada, confirme e informe novamente a chave para preparar rascunho local. O pacote de download contém a revisão, fluxo inteiro inativo e hashes. Não é enviado/ativado. O botão nativo anterior de compilação, download JSON portátil, exportação com conectores e leitura de volta permanece intacto e separado. Não redirecionar o importador existente a outro host inadvertidamente.
5. Chave e confirmação se limpam a cada requisição, troca de perfil e renderização. Não persistir no projeto, no perfil local, no JavaScript storage ou nos comprovantes. O estado/digest é invalidado na troca de destino ou revisão. 

## Configuração local, não automática
Definir `CCS_NEW_API_SOURCE` para server.py pinado, `CCS_NEW_API_TARGET_SOURCE` para ccs_n8n_target.py R2 e `CCS_N8N_TARGET_PROFILES_FILE` para arquivo local não secreto autorizado por operador. Arquivo `profiles.example.json` é exemplo desativado, com âncora fictícia (não usá-lo como configuração real). Um perfil pertence a um projeto existente, alias identifica a opção dentro do projeto; endpoint/âncora previamente conferidos pelo operador. Não aceitar perfil ou URL avulsa do corpo HTTP. O seletor retorna somente labels, runtime/endereço e alias de perfis do cliente. A assinatura externa vincula o perfil integral, endpoint/âncora, revisão e digest do preflight mesmo quando dois destinos têm estados iguais. O backend revalida antes de agir.
 
## Prova
- New API 13/13 (R1 12 + metadados vazios nativos); ponte 4/4 regredidas.
- Primeira execução real do entrypoint CCS revelou incompatibilidade R1: `pinData: {}`, `tags: []`. R2 aceita apenas estes metadados opcionais vazios, preserva integralmente o workflow original e rejeita pinData/tags não vazios. 
- Servidor CCS real (`studio_server.Handler`), cliente sintético `catalogo-webhook` da fixture do próprio repo, compilador Node real, New API LocalServer real e endpoint HTTP simulado em loopback. Teste passou após ajuste: guards de token local, catálogo isolado por projeto, confirmação, URL/alias não cadastrados rejeitados, revisão, duas seleções com digests distintos, troca de perfil/revisão/âncora invalidada, autenticação inválida, partida não oferecida, pacote inativo, nenhum POST ao destino. A prévia nativa produziu workflow **idêntico**, com 9 nós. Projeto e arquivo de perfis ficaram byte a byte inalterados; nenhuma chave nos recibos; autenticação só na leitura da âncora.
- DOM fixture executou a função real `renderN8nTargetPicker` com chamadas HTTP reais ao entrypoint: seleção, confirmação, limpeza de senha/autorização, invalidação de perfil, readback, download de Blob validado, revisão alterada rejeitada. 4 chamadas UI reais; sem postagem no destino.
- **Navegador real não homologado**: tentativa Chromium no servidor falhou antes da abertura porque o wrapper /usr/bin/chromium apontava para binário ausente (exit 127); o teste opcional Playwright está incluído, não alegar screenshot ou pixels aprovados.
- Não acionou Docker/Podman/npm reais, servidor remoto, credenciais reais ou Clima ativo. Não instalou versão candidata. Node-RED continua estudo de formato/API próprio; não transforma nem publica fluxo n8n nela.

## Reprodução
Em cópia isolada desta branch, na raiz, copie os três scripts `test_targets_http.py`, `test_targets_dom.js`, `test_targets_browser.js` de `experiencias/ccs-n8n-target-r2` para a raiz; copie a fixture existente de `experiencias/projeto-n8n-20261224/catalogo-webhook.json` e `programa/candidato/server.py`, `ccs_n8n_target.py` do New API R2 para a raiz temporária. `PYTHONDONTWRITEBYTECODE=1 python -B test_targets_http.py`. Para Chromium/Playwright instalados, `CCS_REAL_BROWSER_TEST=1` solicita prova real; não instalar automaticamente. 
Hashes SHA256:
- studio_n8n_target_ui.py: 864caa6731256adf38806babe0c74e0277b26e0223d4dbc1f76bfad3627f2599
- studio_project_n8n.py: fcc36d4eb77c4aaf245f8740e6e661b0cae6ccc83e7e57cad0e357a0063b47ac
- studio/automation.js: a93bd0d2ecd89e53ba2812c2791c3ebc4e11df026beb9bd74bdd0a2598340d02
- studio_n8n_targets.py: 85c90f8659c5ab4f41a7f0c45ed3d96e0fc5d9ca4d23e53862767620ffae9da8
- test_targets_http.py: b841bd5ece169c5e057ab72670499234a5c0c72674bbb284f73be67140c453d7
- test_targets_dom.js: c00f06ed725d056686443fe1a8dd8b91d7fc7f8b6bb5c0cdf42bfdead78b48a5
 
## Node-RED (planejamento separado)
A [API oficial de administração](https://nodered.org/docs/api/admin/methods/post/flows/) suporta versões e revisão de fluxos, não aceita diretamente o formato n8n. Antes de habilitar conversão: mapear semântica dos blocos do CCS, credenciais por destino, nós/arestas e erros; testar ida/volta do JSON, comparação de rotas e não sobrescrever o fluxo ativo. Nenhuma execução ou homologação Node-RED nesta rodada.
