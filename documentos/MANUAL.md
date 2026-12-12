# Cria Chat Studio — manual único V12.21

**Idealização e desenvolvimento: Douglas Corrêa Cavasso.** Candidato integrado, não versão final homologada. A pasta inteira é o programa; não é necessário aplicar V12.17–V12.21 separadamente.

## Começar
1. Extraia o ZIP completo em pasta nova. Preserve a pasta anterior e faça backup dos projetos. Feche o Studio existente.
2. Windows Intel/AMD: clique duas vezes em **INICIAR.exe**. Windows ARM64: **INICIAR-ARM64.exe**. Instaladores gráficos online compilados; a primeira execução precisa de internet para obter runtime e bibliotecas. Não instale Python ou Node manualmente para esse caminho.
3. Leia as condições. Instalação por usuário em `%LOCALAPPDATA%/Programs/CriaChatStudio`; dados e logs em `%LOCALAPPDATA%/CriaChatStudio`, separados da instalação. O instalador ainda exige prova nativa de atualização, reparo e desinstalação. Faça backup antes de usar.
4. Abra o atalho instalado. O `index.html` é apresentação e Academia, não o programa desktop. `iniciar.sh` é modo fonte para desenvolvimento, requer Python/Node e dependências; não é instalador Linux/macOS.
5. Se houver falha, preserve os dados e consulte `logs/install.log`, `launcher.log`, `studio.log` na pasta do usuário. Não desative antivírus; binários não assinados podem gerar avisos.

## Operação e aprendizagem
Cadastre um cliente fictício, confira dados, personalize falas, simule e ensine respostas; execute provas e revise resultados antes de exportar. Inclui catálogo de especializações, documentos, grafo, fluxos, treinamento, orçamento, histórico, backups e conectores. A Academia reúne 36 aulas, 44 perguntas, 21 exercícios guiados originais e 11 slides comerciais, além de missões práticas. Use exercícios fictícios para aprender sem interferir nos clientes reais.

### Automações e integrações
Em Automações: modelos n8n/Node-RED, intercâmbio, laboratório de diálogo, cartões, canais e contratos OpenAPI JSON. Exportações candidatas: não há conversão universal ou homologação de todos os serviços. APIs: subconjunto GET HTTPS fixo e parâmetros simples; credenciais ficam no destino. Web/PWA e plugin WordPress exportam fluxos públicos sem segredos. `exemplos/` contém demonstrações históricas da V12.17, não instaladores. Para implantação, valide versão, licença, Docker local, portas, isolamento e autorização. Não publique bots com dados reais ou tokens. O Ateliê Comercial auxilia orçamento e propostas; valores são estimativas.

## Estrutura
`PROGRAMA_V1/`: fonte operacional Python e web, modelos e testes do motor. Nome mantido para preservar caminhos do runtime. `desktop/`: Electron, bootstrap Windows, build e testes desktop. `assets/`: identidade e página. `scripts/`: ferramentas de desenvolvimento e homologação. `documentos/`: manual, histórico, evidências, capturas, protocolo e termos. `exemplos/`: demonstrações. Manifestos técnicos `package.json`, `requirements-*.txt` e `.github/` são necessários ao build.

## Desenvolvimento
`python scripts/testar.py`; `python scripts/HOMOLOGAR.py --visual` com dependências e Chromium; `node desktop/test_download.cjs`; `python desktop/test_bootstrap.py`. O GitHub Actions executa regressão web e homologação do motor compilado em Windows/Linux/macOS x64; consulte os resultados em [Homologação](HOMOLOGACAO.md). Isso não certifica os instaladores gráficos. Recompile Windows com `python desktop/build_bootstrap.py`. Instruções para manutenção, não para usuário final. Os documentos originais e protótipos estão em `ACERVO_HISTORICO.zip`, apenas para consulta. Não execute inicializadores históricos. Os arquivos de atualização foram incorporados à fonte, não são necessários no pacote. Não publique arquivos privados nem chaves. Licença e e-mail público aguardam decisão do autor. Veja [histórico](HISTORICO.md), [homologação](HOMOLOGACAO.md), [termos](TERMOS_INSTALACAO.txt) e [English overview](README.en.md).

## Idioma e licenciamento

Em Configurações → Idioma da interface, selecione Português (Brasil) ou English e clique em Salvar idioma. O núcleo de navegação e controles centrais passa a usar o idioma escolhido; a preferência fica separada dos cadastros e é reutilizada na próxima abertura. O quiz da Academia oferece as 44 perguntas em inglês, com opções, explicações, feedback e a pontuação compartilhada. As 36 aulas, 21 tutoriais guiados (incluindo práticas demonstrativas) e 11 slides comerciais passam a usar a tradução explícita, com os mesmos identificadores, pontuações e progresso em ambos os idiomas. A calculadora mantém valores em reais; somente a formatação e os rótulos mudam. Os testes reais dessa ampliação estão no CI. Tradução geral ainda parcial: módulos especializados, instalador, mensagens de backend e textos exportados não foram integralmente internacionalizados. Dados e falas dos clientes não são traduzidos automaticamente.

O autor deve definir a licença do CCS: direitos de uso, cópia, modificação e redistribuição do código e dos binários. Um repositório público não equivale a uma licença permissiva. Nenhuma licença nova foi presumida. Dependências e plataformas externas têm termos próprios: consulte [licenciamento GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository), [n8n](https://support.n8n.io/article/can-i-use-your-license-for-my-use-case) e [Node-RED](https://nodered.org/about/license/). A exportação de um fluxo não constitui direito de redistribuir o motor externo. Não confunda licenciamento jurídico com ativação por chave, que não é requisito técnico desta revisão.

Para revisão de terceiros, execute `python scripts/auditar_licencas.py --output build/licencas` no ambiente de build com dependências instaladas. O CI disponibiliza inventário por plataforma, textos encontrados e SHA-256. Revise metadados ausentes, licenças transitivas e demais componentes (Python, Node, Electron/Chromium, bootloader, imagens e conectores) antes da distribuição comercial. O inventário não autoriza publicação.

Para gerar os pacotes completos, após instalar as dependências de build e executar npm install, use `python scripts/auditar_licencas.py --output build/licencas --runtime-notices` antes de `npm run dist`. A pasta de inventário e os avisos encontrados são incorporados ao pacote. O relatório distingue avisos encontrados de componentes que ainda exigem revisão. Não representa parecer de licenciamento. Os termos de instalação passaram a incluir inglês, mas o instalador online Windows ainda tem interface em português.

Os três módulos Importadores avançados, Entrega para sites e aplicativos e Implantação/licenças receberam tradução de controles, avisos e orientações. Os relatórios técnicos, arquivos exportados e outros módulos continuam parcialmente em português. Os instaladores online candidatos recompilados pelo CI ficam nos artefatos da execução desktop, com hashes e commit fonte; não confundir com o download público anterior. Para reinstalar a mesma versão com novo conteúdo, feche o Studio e execute o candidato com `--repair`, após conferir sua origem e hash.

Na revisão 9, os controles dos laboratórios de APIs, canais, editor visual, intercâmbio, Ateliê comercial e Academia prática receberam traduções adicionais. O idioma muda rótulos e formatação, não o conteúdo dos projetos. Títulos e instruções de missões provenientes de catálogos, relatórios técnicos e mensagens de motores ainda podem aparecer em português.

### Idioma do instalador online (revisão 10)

O candidato atualizado seleciona inglês se a interface do Windows estiver em inglês; demais idiomas usam português. Para forçar inglês, execute `INICIAR.exe --lang=en`; para português, `INICIAR.exe --lang=pt-BR`. Use também `--repair` quando precisar reinstalar a mesma versão, depois de fechar o Studio. A opção não modifica a preferência de idioma do aplicativo nem os dados do cliente. Os instaladores da raiz anteriores ainda não contêm essa melhoria; consulte os candidatos e os resultados de homologação.

Na revisão 11, os controles principais de cadastro inicial, construção V10, especialização V9, operações V11, produção, orçamento e Central V12 também receberam textos em inglês. A tradução é explícita e não modifica chaves de persistência, conteúdo do cliente ou contratos de API. Campos dinâmicos e telas legadas podem permanecer em português.

A revisão 12 localiza controles da conferência de dados, cartões de cadastro, editor de fluxo, simulação, gravação de demonstração e treinamento. As opções de idioma não convertem o idioma das falas e informações de um cliente. Os relatórios e mensagens técnicas ainda podem conter português.

As missões práticas em inglês apresentam instruções e critérios localizados. Os valores esperados, exemplos de resposta e chaves JSON originais são preservados para manter a avaliação; copie os valores exatamente. A geração de candidatos completos no CI não publica uma release. O relatório de avisos incorporados compara os arquivos efetivamente presentes nos recursos empacotados com o inventário; a análise jurídica permanece independente. O pacote Linux exige o e-mail público confirmado em AUTHOR_EMAIL.
