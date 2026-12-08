# Publicação do Cria Chat Studio — v0.12.3
Autor: Douglas Corrêa Cavasso. Contato: e-mail a confirmar. Não publique informações de clientes, tokens ou arquivos de dados. A licença deve ser definida pelo autor antes da distribuição pública; nenhuma licença foi presumida.

## Repositório
1. Descompacte o ZIP em uma pasta nova. A raiz contém index.html, README.md, .github e package.json. Não envie a pasta dados_studio, backups, dist, build, node_modules ou chaves. Inspecione o que será publicado com `git status` e `git diff --cached`.
2. Crie um repositório no GitHub. Configure sua origem e autenticação com o método oficial do GitHub; não inclua token no código.
3. Execute `git init`, `git add .`, revise os arquivos, `git commit -m "Cria Chat Studio V12"`, `git branch -M main`, `git remote add origin URL_DO_REPOSITORIO`, `git push -u origin main`.
4. Em Settings > Pages, escolha GitHub Actions como fonte. A workflow pages.yml publica uma cópia estática selecionada, não dados de execução. A cópia pública inclui INICIAR.exe e INICIAR-ARM64.exe: o download Windows funciona sem release. Ao abrir o index local, use o executável já incluído na pasta.
5. Em Settings > Secrets and variables > Actions > Variables, configure `AUTHOR_EMAIL` com o e-mail público confirmado do autor (necessário para o mantenedor DEB). A compilação verifica também a correspondência entre tag e versão. Em Actions, rode a workflow Instaladores multiplataforma manualmente. Examine todos os logs e artefatos. A matriz contém Windows, macOS e Linux, x64/ARM64. A disponibilidade dos runners, dependências e ferramentas de empacotamento pode variar; ajuste a matriz se necessário e documente cada plataforma não suportada.
6. Somente depois de aprovar os testes, crie `git tag v0.12.3` e `git push origin v0.12.3`. A workflow tem um job independente de instaladores Windows online e tenta construir os instaladores completos. Publica os artefatos efetivamente produzidos; confira quais plataformas passaram. O ZIP inclui dois executáveis Windows online compilados, não os pacotes offline.
7. Confira os nomes CriaChat-win-x64.exe, CriaChat-win-arm64.exe, CriaChat-mac-x64.dmg, CriaChat-mac-arm64.dmg e os DEB/AppImage Linux. Confira SHA256SUMS.txt. A página consulta a API da release v0.12.3; em caso de arquitetura desconhecida exige escolha manual. Domínio personalizado ou página de usuário requer configurar o endpoint no assets/download.js.

## Homologação obrigatória antes de anunciar como produto pronto
- Em máquinas limpas de cada plataforma suportada, sem Python/Node instalados: instalar, abrir pelo ícone, criar cliente fictício, simular, executar provas, gerar PDF, importar PDF, exportar, gerar backup, fechar e reabrir, desinstalar e verificar preservação dos dados.
- Windows: NSIS; verificar atalhos e assinatura de código. macOS: DMG, assinatura e notarização pendentes. Linux: DEB depende de bibliotecas do sistema; AppImage é portátil e pode exigir FUSE. Não há garantia de suporte a todas as distribuições.
- Confira hashes, downloads, comportamento em rede indisponível, responsividade, navegabilidade e textos da página pública.
- Integrações Meta e conectores requerem credenciais, infraestrutura e testes próprios. Não publique bots experimentais como homologados.
- Atualize README e página com o e-mail confirmado, licença autorizada e capturas reais. As imagens atuais são protótipos históricos explicitamente identificados.

## Mapa do repositório
`PROGRAMA_V1/` contém o núcleo operacional cumulativo; o nome foi preservado para evitar quebrar os caminhos do empacotador. `desktop/` contém a camada Electron e compilação. `assets/` contém os ícones e detecção de plataforma. `TELAS_V2/` contém protótipos e imagens. `.github/workflows/` contém publicação e build. `docs/INDICE.md` organiza a documentação; relatórios, manuais e inicializadores anteriores são arquivados em docs/historico. `testar.py` executa as suítes. `INICIAR.exe` e `INICIAR-ARM64.exe` instalam e iniciam o modo desktop Windows; `INICIAR.bat` encaminha para o executável correto. `iniciar.sh` inicia o modo fonte. O acervo externo MATERIAL_BASE e backups antigos do RAR original não são dependências da aplicação e não foram republicados por tamanho e licenças não auditadas.

## Instalador Windows online
Os dois EXE de raiz são compilados a partir de `desktop/bootstrap/` com Go. Execute `python desktop/build_bootstrap.py` para reconstruí-los. A publicação Pages copia ambos, independentemente da API GitHub. Não exclua os EXE ao publicar. Consulte [LEIA_WINDOWS.md](LEIA_WINDOWS.md). O e-mail confirmado permanece necessário para o pacote DEB, mas não bloqueia o job Windows online.

## V12.3

A página e os instaladores Windows online incluem a academia redesenhada e o símbolo original isolado. Os instaladores de release Windows NSIS usam `TERMOS_INSTALACAO.txt`. Verifique visualmente a janela nativa e a instalação em Windows antes da publicação comercial.


## V12.3
Consulte [LEIA_V12_3.md](LEIA_V12_3.md) para mineração, OCR, diagrama, simulação em vídeo, ensino e provas. O instalador recompilado incorpora o código desta versão. OCR nativo Windows requer recurso de idioma instalado; instalação nativa não homologada.
