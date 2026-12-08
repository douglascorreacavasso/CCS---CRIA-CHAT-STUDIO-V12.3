# V11 — Operações locais
Base: ZIP V10. Mudanças agrupadas:
- Backup por cliente, snapshot JSON com SHA-256 para detectar corrupção acidental, restauração com revisão monotônica, cópia preventiva e invalidação de provas. Motivo: recuperar configuração sem perder o estado atual. Não é assinatura autenticada nem criptografia; não inclui arquivos de exportação ou SQLite.
- Livro financeiro SQLite separado, consultas parametrizadas por cliente, centavos inteiros e validação de moeda. Motivo: acompanhar receitas e despesas sem contaminar configuração exportada. Não é contabilidade fiscal, não inclui edição, estorno ou sincronização.
- Mapa de blocos arrastáveis com linhas e teclado, posições persistidas fora do chat. Motivo: visualizar fluxos existentes sem alterar semântica ou invalidar provas apenas por mover blocos. Conexões e texto ainda editados na V10.
- Diagnóstico local de provas, existência de pacotes e quantidade de instalações registradas. Motivo: encontrar arquivos ausentes e provas desatualizadas. Não verifica estado remoto.
- Cabeçalhos HTTP anti-frame e referrer, erro interno genérico. Motivo: reduzir exposição de dados internos. Isolamento lógico por cliente testado, não multiusuário; não é auditoria completa.
- Suítes Python: 96 casos; JS: 19 casos; total 115, conforme TESTES_V11.txt. Sem teste visual, compilação nativa ou homologação externa.
Pendentes: blocos condicionais, variáveis, conectores/API, importação URL, contradições em diálogo, biblioteca/treinamento por segmento, cofre de credenciais, personalização avançada, monitoramento remoto, backups integrais, instaladores e academia prática. Nenhum desses itens foi declarado concluído.
