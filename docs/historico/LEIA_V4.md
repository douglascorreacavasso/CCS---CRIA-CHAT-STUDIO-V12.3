# Cria Chat Studio V4
Extraia o ZIP completo em nova pasta. Instale Python 3.10+ e Node.js 18+; ReportLab é opcional para PDF (`python -m pip install reportlab`). Execute INICIAR_V4.bat e abra http://127.0.0.1:8765. Não exponha o servidor à rede.

Para migrar clientes, com ambos os servidores desligados, faça backup e copie a pasta PROGRAMA_V1/dados_studio da instalação anterior para a nova. A primeira alteração registra a configuração V3 como revisão de origem. Não misture dados de instalações sem backup.

Fluxo: Início → Cliente → Analisar texto → Conferir dados (formulários) → Fluxo (mapa de ações e edição de falas) → Simular → Treino → Provas → Exportar. Histórico permite comparar e restaurar configurações. Grafo permite filtrar e abrir relações.

A exportação continua experimental; o portão formal 48/50 e a homologação externa estão pendentes. O mapa não permite desenhar transições executáveis arbitrárias. A auditoria é limitada a botões até seis turnos e 200 estados, sem garantia de cobertura integral. A interface não foi testada em navegador nesta entrega. Os dados são arquivos JSON locais, não um banco SQL.
