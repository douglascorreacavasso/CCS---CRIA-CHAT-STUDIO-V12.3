# Cria Chat Studio V12 — manual
Autor: Douglas Corrêa Cavasso.

## Executar
**Windows:** use o novo `INICIAR.exe` (x64) ou `INICIAR-ARM64.exe` (ARM64), leia [LEIA_WINDOWS.md](LEIA_WINDOWS.md). O instalador online inclui o código e obtém ambientes automaticamente. O BAT apenas direciona ao executável. Linux/macOS: os instaladores nativos dependem da release; para desenvolvimento, Python 3.10+, Node.js 18+, `python -m pip install -r requirements-runtime.txt`, `sh iniciar.sh`. Não exponha o servidor à rede. Dados da instalação Windows: `%LOCALAPPDATA%\CriaChatStudio\dados_studio`. Faça backup antes de migrar.

## Trabalho normal
1. Início: crie ou abra um cliente. Cliente: informe texto comercial, analise e confira dados. Especializações V9: selecione segmento, preencha perguntas, importe documentos e revise propostas.
2. Fluxo: edite falas e gatilhos. Construção V10: gere ou edite blocos informativos, valide e salve; Operações V11: organize posições. Simular: teste mensagens. Treino/Produção V8: ensine frases, avalie candidatos, revise quarentena. Nenhuma promoção deve ser feita sem conferência.
3. Provas: execute testes e revise resultados. Exportar: confirme nome, gere pacotes experimentais. Manual: gere PDF. Orçamento/Produção: custos e propostas; Operações: financeiro e manutenção local.
4. Central V12: seis exercícios adicionais, com pontuação persistida; um exercício aciona motor real de demonstração. O tutorial original de oito aulas continua disponível. São dois progressos separados, 800 XP teóricos e 600 XP adicionais. Próxima/anterior/pular não bloqueiam o uso normal.
5. Na Central V12, teste os caminhos do fluxo salvo (até 300 trajetórias). Não equivale a treinamento semântico. Gere backup integral; copie o ZIP para local protegido. O backup não é criptografado.

## Recuperar backup integral
Feche o Studio. `python PROGRAMA_V1/restore_backup.py CAMINHO.zip PASTA_NOVA` verifica manifesto e recupera para pasta inexistente. Revise os dados recuperados e selecione o novo diretório via variável CRIA_CHAT_DATA antes de abrir o servidor fonte. Não sobrescreve dados atuais. Os caminhos absolutos registrados em pacotes e manuais podem exigir correção se a pasta mudou. Não há importação de backup integral pela interface desktop congelada.

## Testes e publicação
`python testar.py` executa a regressão fonte. Consulte TESTES_V12.txt para a execução entregue, RELATORIO_V12.md para limitações e PUBLICACAO_GITHUB.md para publicação e instaladores.

## Recursos adicionais
- Central V12: cofre AES-GCM com derivação Scrypt, por cliente; senha mestra não persistida, não há recuperação de senha.
- Importação de URL: HTTPS público, sem redirecionamentos, limite de 1 MB, não executa JavaScript. Conector JSON: GET manual sem credenciais; testes de rede simulados.
- Construção V10: opções podem definir variáveis e depender de igualdade de valor; mantenha opção de saída incondicional. Provas exploram até 300 estados.
- Central V12: biblioteca e candidato FAQ especializado usando resposta de entrevista explicitamente confirmada, testes e promoção manual.
- Central V12: configurações de tema, largura, arredondamento e símbolo para widget de site.
- Tabela-base de orçamento configurável por hora, quantidade de horas, custos e acréscimo; preços públicos são comparativos de software, não de serviço sob medida.
- Pacotes novos incluem VERSAO.json e SHA-256 no registro local. Diagnóstico verifica integridade local, não instalação remota.
- Widget mantém estado em memória por padrão; envio de conversa exige consentimento explícito e servidor configurado. Servidores exportados gravam logs somente com CRIA_CHAT_LOG_CONSENT=1; configure aviso e base legal antes de ativar. Não há hospedagem de bots incluída.
