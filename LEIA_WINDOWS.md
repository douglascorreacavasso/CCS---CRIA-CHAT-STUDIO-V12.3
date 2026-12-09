# Cria Chat Studio V12.4 — Windows: comece aqui

1. Extraia o ZIP completo (não execute de dentro do visualizador ZIP). Dê dois cliques em **INICIAR.exe** no Windows 10/11 x64. Se o Windows for ARM64, use **INICIAR-ARM64.exe** (Windows 11, com emulação x64 para o Python). `INICIAR.bat` é somente um redirecionador de compatibilidade; não abre servidor em prompt.
2. Leia as condições, marque **Li e aceito as condições de instalação** e clique em **Instalar**. O executável contém o código do programa e baixa os ambientes privados e bibliotecas automaticamente. É necessária internet e espaço em disco na primeira instalação. Não é instalador offline. Os downloads Python, Node e Electron são verificados contra SHA-256 publicados. A instalação de bibliotecas Python usa PyPI por HTTPS e versões principais fixadas; dependências transitivas são resolvidas pelo pip.
3. O instalador apresenta uma barra de progresso global ponderada por etapa, porcentagem do arquivo e MB recebidos quando o servidor informa o tamanho. Nas etapas de extração, pip e teste, o avanço ocorre por conclusão real de etapa, não por cronômetro fictício. O instalador apresenta etapas e executa um teste HTTP do motor, Node, criptografia e tutorial antes de marcar a instalação concluída. Ao concluir, abre a janela Electron do Studio, sem precisar abrir o index ou digitar o endereço do servidor.
4. A instalação é por usuário em `%LOCALAPPDATA%\Programs\CriaChatStudio`. O executável instalado é `Cria Chat Studio.exe`. Os atalhos da área de trabalho e do Menu Iniciar usam o ícone original. Nas próximas execuções, basta clicar no atalho, sem baixar novamente os ambientes.
5. Dados pessoais e logs ficam em `%LOCALAPPDATA%\CriaChatStudio` (separados da instalação). Se você já usou a V12 fonte, faça backup de `PROGRAMA_V1\dados_studio`; antes de migrar, feche o Studio e revise o conteúdo. A instalação não copia automaticamente dados antigos, nem os apaga.
6. Se a instalação falhar, a mensagem mostra o caminho do log `%LOCALAPPDATA%\CriaChatStudio\logs\install.log`. Execute novamente para reaproveitar downloads íntegros. Para reparar uma instalação marcada como concluída, feche a janela e execute `INICIAR.bat --repair` pelo terminal. O log de abertura fica em `launcher.log` e `studio.log` na mesma pasta.
7. O executável é compilado para Windows, mas ainda não foi testado em uma máquina Windows nesta entrega e não tem certificado de assinatura. O Windows ou antivírus pode bloqueá-lo. Não desative proteções para executá-lo; confira a procedência e o SHA-256. A homologação de instalação limpa permanece obrigatória.

## GitHub Pages
O `index.html` é a página de apresentação, não o programa local. No GitHub, os links para INICIAR.exe e INICIAR-ARM64.exe funcionam independentemente de uma release existente, pois os arquivos estão no repositório e na publicação Pages. Caso haja uma release v0.12.4 com instalador completo para a plataforma, ela tem preferência. Mac e Linux continuam dependentes de builds publicados.


## V12.4
Consulte [LEIA_V12_3.md](LEIA_V12_3.md) para mineração, OCR, diagrama, simulação em vídeo, ensino e provas. O instalador recompilado incorpora o código desta versão. OCR nativo Windows requer recurso de idioma instalado; instalação nativa não homologada.

### Atualizar sem reinstalar
Feche a janela do Studio. Execute o INICIAR.exe da nova versão. Se a instalação anterior compatível estiver disponível, o instalador testa o Python, Node e as bibliotecas já existentes e reutiliza o runtime; somente o aplicativo e o atalho são atualizados. Se estiver na mesma versão, abre diretamente sem tela de instalação. Se algum ambiente falhar, instala um runtime novo. Seus dados permanecem na mesma pasta do usuário. O teste nativo de atualização ainda precisa ser realizado no Windows.

V12.5: executáveis reconhecem o marcador da V12.4 mesmo quando o runtime foi reaproveitado de versão anterior. Feche o Studio antes de atualizar; a validação do runtime existente ocorre antes de baixar dependências. Veja LEIA_V12_5.md. Sem teste nativo Windows.


## V12.6
A versão atual é 0.12.6. Consulte [LEIA_V12_6.md](LEIA_V12_6.md). O index público e os EXE da raiz são os arquivos de publicação/atualização; não publique dados privados.

## V12.7
A versão atual é 0.12.7. Consulte [LEIA_V12_7.md](LEIA_V12_7.md). A página pública e os EXE da raiz permanecem destinados à distribuição e atualização.

## V12.8
A versão atual é 0.12.8. Consulte [LEIA_V12_8.md](LEIA_V12_8.md). Os instaladores da raiz incluem o motor e a interface atualizados. Preserve os dados e revise os fluxos antigos antes de publicar.

## V12.9 — Academia e apresentação comercial
Versão atual: 0.12.10. Consulte [LEIA_V12_9.md](LEIA_V12_9.md). A página pública inclui acesso à formação, tutorial, quiz e apresentação de empresas; o Windows continua com download direto dos executáveis e atualização da instalação existente.

## V12.10 — seleção numérica e simulação sincronizada
Consulte `LEIA_V12_10.md`. Versão Windows 0.12.10; os EXE estão na raiz e o index disponibiliza downloads diretos.
