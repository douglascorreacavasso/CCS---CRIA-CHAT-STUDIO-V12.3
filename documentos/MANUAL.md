# Cria Chat Studio — manual consolidado

**Idealização e desenvolvimento:** Douglas Corrêa Cavasso. Contato público: ainda não confirmado.  
**Estado:** fonte publicada V12.16 + revisão de homologação visual; V12.17–V12.21 em pacote local cumulativo. Binários históricos V12.10, não equivalentes à fonte atual. Licença de distribuição não definida pelo autor.

## Objetivo e arquitetura
Ferramenta desktop local para criar, ensinar, simular, avaliar e exportar chatbots especializados. Núcleo Python em `PROGRAMA_V1/`, interface HTML/CSS/JavaScript em `PROGRAMA_V1/studio/`, Electron e compilação em `desktop/`, recursos em `assets/`. A página pública na raiz é apresentação e Academia, não hospedagem do Studio. O processamento principal é local por CPU; integrações podem exigir internet e contas externas.

## Instalação e uso
Os executáveis de raiz INICIAR.exe e INICIAR-ARM64.exe são instaladores online históricos V12.10. Não os confunda com a fonte V12.21. Consulte [instruções Windows](../LEIA_WINDOWS.md) e [publicação histórica](../PUBLICACAO_GITHUB.md). Não existe release final homologada. Alvos de compilação: Windows, Linux e macOS, x64/ARM64; suporte efetivo depende de prova nativa. Requisitos mínimos de memória e armazenamento ainda não medidos.

1. Na aplicação local, cadastre cliente fictício e revise dados.
2. Personalize as respostas, simule, ensine e execute provas.
3. Abra Automações para fluxos, importadores e contratos de API.
4. Revise a compatibilidade e os dados antes de exportar um candidato.
5. Use Academia para formação, tutorial guiado, quiz e apresentação comercial.
6. Faça backup antes de atualizar. Nunca envie dados, chaves ou backups ao GitHub.

## Módulos e referências preservadas
- [Manual V12](../LEIA_V12.md)
- [Automações](../docs/LEIA_AUTOMACOES_V12_11.md)
- [Intercâmbio](../docs/INTERCAMBIO_V12_12.md)
- [Diálogo](../docs/DIALOGUE_V12_13.md)
- [Canais](../docs/CANAIS_V12_14.md)
- [Importadores](../docs/IMPORTADORES_V12_15.md)
- [Editor de APIs](../docs/API_V12_16.md)
- [Segurança](../SECURITY.md)
- [Histórico consolidado](HISTORICO.md)
- [Homologação e bloqueios](HOMOLOGACAO.md)
- [English overview](README.en.md)

## Solução de problemas
Use os logs locais e registre versão, plataforma, passos e mensagem de erro, sem dados pessoais. Não repita instalação destrutiva. Preserve backup, execute regressão e reverta somente alterações verificadas. Falhas externas requerem credenciais autorizadas, ambientes isolados e diagnóstico separado. O teste fonte é `python testar.py`; o teste Academia requer Playwright e Chromium. Nenhum teste sintético substitui execução real.
