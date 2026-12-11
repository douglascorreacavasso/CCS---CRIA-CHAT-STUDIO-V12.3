# Homologação e critérios de liberação

Estado em 11/12/2026. Autor: Douglas Corrêa Cavasso. **Distribuição final bloqueada.** Não existe release final homologada; código e documentação são candidatos.

| Portão | Situação |
|---|---|
| Continuidade e regressão integral V12.21 | Não homologado no repositório completo |
| Interface e Academia em navegadores reais | Revisão do seletor Chromium publicada; percurso completo ainda não homologado |
| Web/PWA e offline | Tentativa real bloqueada por ERR_BLOCKED_BY_ADMINISTRATOR no localhost; sem aprovação |
| Integrações externas | Não homologadas em serviços reais |
| Idiomas, ajuda, tooltips e capturas atuais | Cobertura integral não comprovada |
| Licença, atribuições, e-mail público | Licença e contato dependem da decisão do autor |
| Compilação Windows/Linux/macOS e arquiteturas | Binários históricos não equivalem à fonte candidata |
| Instalação limpa, atualização, reparo, desinstalação e preservação | Não homologados nativamente |
| Página e links de distribuição | Revisão da organização; publicação Pages e links externos exigem verificação |
| Evidências e aprovação final | Bloqueado até todos os portões obrigatórios passarem |

A workflow de build prepara somente release em rascunho quando todas as compilações e o bootstrap passarem. Revisão humana dos testes nativos, licença, artefatos e hashes é indispensável antes de publicar. Nunca aprovar a partir de contagem sintética ou teste com mocks. Preserve dados, credenciais e rollback.
