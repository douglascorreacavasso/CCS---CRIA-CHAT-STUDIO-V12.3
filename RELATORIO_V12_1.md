# V12.1 — Correção de instalação e inicialização Windows

## Falhas verificadas na V12
- `INICIAR.bat` executava apenas o servidor Python em primeiro plano e informava um URL; não abria o Studio automaticamente.
- `index.html` dependia da API de uma release publicada e mantinha o botão desativado sem asset correspondente. O ZIP não continha executável Windows.
- A publicação de instaladores dependia da aprovação de todos os jobs e de configuração de e-mail (inclusive Windows), impedindo distribuição em certos casos.

## Correções reais
- Dois executáveis PE32+ GUI compilados: INICIAR.exe (x64), INICIAR-ARM64.exe (ARM64). Incluem o código operacional do Studio em ZIP interno, os recursos de ícone originais (seis tamanhos) e a lógica de instalação. Não são scripts renomeados.
- Instalação online por usuário, sem necessidade de instalar Python ou Node manualmente. Python 3.13.14 embeddable x64, Node 22.23.5 por arquitetura, Electron 45.6.1 por arquitetura. Windows ARM64 usa emulação x64 para Python e bibliotecas, exigindo Windows 11. O Python embeddable da série 3.13 é uma versão de manutenção disponível para Windows, não a última correção de segurança da série. Os binários de ambiente são verificados com SHA-256 publicados nos fornecedores; bibliotecas Python são obtidas de PyPI por HTTPS com dependências principais fixadas. Não há lock de todas as dependências transitivas.
- Instalação em `%LOCALAPPDATA%\Programs\CriaChatStudio`, dados separados, atalhos Windows, ícone original, etapa de teste de motor antes de gravar marcador de instalação, logs e reexecução com cache verificado. Depois de instalado, o executável abre a janela Electron, que inicia backend privado em porta dinâmica e encerra o motor ao fechar. O BAT só chama o EXE correto.
- Página pública disponibiliza arquivos estáticos Windows reais, não depende de API ou release. Os links são copiados por Pages. Se houver asset nativo da release v0.12.1 ele é preferido; caso contrário permanece o instalador online. Outros sistemas dependem de release publicada. Arquivos de publicação e README atualizados.
- Workflow independente para builds de instaladores online; releases podem publicar artefatos disponíveis mesmo quando uma plataforma falha. O e-mail confirmado continua necessário para DEB. Não foi publicada nenhuma release real nesta sessão.
- Preservação do programa V12 e suas funções, incluindo aula, comercial, inteligência, exportações e backups. Nenhum dado de cliente foi incluído ou migrado automaticamente.

## Testes efetivos
- 111 testes Python + 19 verificações JS anteriores passaram novamente.
- Novo smoke do motor e dependências em Linux: HTTP, Node, PDF, criptografia, tutorial, persistência do progresso.
- 14 verificações da página: sistema, arquitetura, download direto, fallback sem release, rede indisponível, escolha de asset.
- Inspeção binária dos dois EXE: cabeçalho PE32+, GUI, arquitetura correta, seis imagens originais do ícone, código operacional interno.
- Download HTTP local dos dois arquivos confirmado byte por byte, sem release.
- Processo do backend de fato iniciado em porta dinâmica e caminho contendo espaços; HTML operacional e JavaScript acessíveis.
- Sintaxe e YAML conferidos.

## Limitações que não podem ser omitidas
Este ambiente é Linux e não tem Windows/Wine. Não foi possível executar os EXE, observar o instalador, validar dependências baixadas pelo Windows, atalhos ou a janela Electron real. Também não há conexão de rede direta no ambiente de compilação para baixar os runtimes Windows. Os EXE são instaladores **online**, não pacotes offline completos. Não têm assinatura Authenticode. Não foram realizados instalação limpa, testes de antivírus, desinstalação, publicação GitHub ou homologação dos instaladores macOS/Linux. A validação comercial das exportações continua conforme V12.

Referências dos hashes de download: https://www.python.org/downloads/release/python-31314/ ; https://nodejs.org/en/blog/release/v22.23.5 ; https://github.com/electron/electron/releases/expanded_assets/v45.6.1 .
