package main

// The Windows UI language is used by default; command-line overrides are explicit.
// Other languages fall back to the original Brazilian Portuguese.
var setupUseEnglish bool

func setupOptions(lang uint16, args []string) (english, repair bool) {
    english = lang & 0x03ff == 9
    for _, arg := range args {
        switch arg {
        case "--lang=en":
            english = true
        case "--lang=pt-BR":
            english = false
        case "--repair":
            repair = true
        }
    }
    return
}

var setupTranslations = map[string]string{
	"Cria Chat Studio • Assistente de instalação": "Cria Chat Studio • Setup wizard",
	"Bem-vindo ao Cria Chat Studio": "Welcome to Cria Chat Studio",
	"Leia as condições. Instalação ou atualização no seu usuário.": "Read the terms. Install or update for your user account.",
	"Li e aceito as condições de instalação.": "I have read and accept the installation terms.",
	"Aguardando sua autorização.": "Waiting for your authorization.",
	"Instalar / atualizar": "Install / update",
	"Cancelar": "Cancel",
	"Não foi possível criar a janela de instalação": "Could not create the setup window",
	"Falha ao abrir a janela de instalação": "Failed to open the setup window",
	"Não foi possível criar a barra de progresso": "Could not create the progress bar",
	"1/7 — Copiando o programa...": "1/7 — Copying the program...",
	"Ambiente instalado validado; atualizando somente o programa...": "Installed environment validated; updating only the program...",
	"2/7 — Baixando Python privado...": "2/7 — Downloading private Python...",
	"Extraindo Python...": "Extracting Python...",
	"3/7 — Instalando as bibliotecas Python...": "3/7 — Installing Python libraries...",
	"Gerenciador de bibliotecas": "Library manager",
	"Instalando bibliotecas (o tempo varia com a conexão)...": "Installing libraries (duration depends on connection)...",
	"4/7 — Baixando Node.js...": "4/7 — Downloading Node.js...",
	"5/7 — Baixando a janela desktop Electron...": "5/7 — Downloading the Electron desktop window...",
	"Extraindo a janela desktop...": "Extracting the desktop window...",
	"6/7 — Verificando as dependências e o motor...": "6/7 — Checking dependencies and engine...",
	"7/7 — Criando o executável instalado e atalhos...": "7/7 — Creating installed executable and shortcuts...",
	"Instalação concluída. Abrindo o Studio...": "Installation completed. Opening Studio...",
	"%s — %.1f MB recebidos": "%s — %.1f MB received",
	"%s — %.1f / %.1f MB (%d%% do arquivo)": "%s — %.1f / %.1f MB (%d%% of file)",
	"Pasta de usuário do Windows não disponível.": "Windows user folder unavailable.",
	"Não foi possível abrir o Studio: ": "Could not open Studio: ",
	"\nRegistro: ": "\nLog: ",
	"\nPara reparar, feche o Studio e execute o instalador com --repair.": "\nTo repair, close Studio and run setup with --repair.",
	"Não foi possível iniciar a instalação.": "Could not start installation.",
	"Já existe uma instalação em andamento.": "An installation is already in progress.",
	"Instalação interrompida: ": "Installation interrupted: ",
	"\n\nRegistro: ": "\n\nLog: ",
	"\nExecute novamente para tentar outra vez.": "\nRun setup again to retry.",
	"Instalado, mas a janela não abriu: ": "Installed, but the window could not open: ",
	"CONDIÇÕES DE INSTALAÇÃO\r\n\r\n• O aplicativo executa localmente. A primeira instalação usa internet para obter Python, Node.js, Electron e bibliotecas de seus fornecedores.\r\n• Os dados dos seus clientes permanecem no computador por padrão. Integrações externas são opcionais e exigem configuração própria.\r\n• Os pacotes exportados são experimentais; valide antes de usar comercialmente.\r\n• As dependências mantêm suas próprias licenças. Esta confirmação autoriza a instalação; não substitui uma licença de distribuição do projeto.\r\n\r\nDestino: ": "INSTALLATION TERMS\r\n\r\n• The application runs locally. Initial setup uses the Internet to obtain Python, Node.js, Electron and libraries from their providers.\r\n• Customer data remains on your computer by default. External integrations are optional and require separate configuration.\r\n• Exported packages are experimental; validate before commercial use.\r\n• Dependencies retain their own licenses. This acceptance authorizes installation; it does not replace a project distribution license.\r\n\r\nDestination: ",
}

func setupText(s string) string {
    if setupUseEnglish {
        if v, ok := setupTranslations[s]; ok {
            return v
        }
    }
    return s
}
