# Cria Chat Studio V10 — utilização

1. Faça backup dos dados dos clientes (dados_studio ou diretório indicado por CRIA_CHAT_DATA).
2. Descompacte o projeto. Para execução pelo código-fonte, Python 3.10+ e Node.js 18+ são necessários. Para PDF, instale as dependências de requirements-build.txt adequadas ao ambiente.
3. Execute INICIAR_V10.bat no Windows ou `python PROGRAMA_V1/studio_server.py` e abra o endereço local indicado.
4. Abra um cliente, acesse Construção V10 e crie blocos ou gere um rascunho a partir da entrevista V9. Revise todos os textos: serão publicados no chatbot. Escolha o bloco inicial, IDs únicos e destinos válidos. Use encerramentos; ciclos não são permitidos neste editor.
5. Valide e salve o fluxo. Em Simular, use Guia de atendimento ou o gatilho textual configurado. Salvar invalida provas anteriores. Para desativar, use Desativar fluxo.
6. Configure tom e referências informativas opcionais. O contexto de repetição guarda a última consulta de horário/endereço/contato da sessão, não uma memória universal.
7. Execute provas. A integração de site estático aceita ZIP de até 1,3 MB, com index.html na raiz e HTML UTF-8. Gera outro ZIP em dados_studio/sites_integrados/ID, cujo caminho é apresentado no painel. Não executa o código importado. Confira CSP e funcionamento antes de publicar. Não inclua segredos ou arquivos privados.
8. Os pacotes continuam experimentais. Instalação nativa, integração real com serviços e homologação comercial permanecem pendentes.
