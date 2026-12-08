# V4 — Formulários, histórico e auditoria de caminhos
Base: CRIA_CHAT_V3_STUDIO.zip. Mantidos os motores de conversação, análise, exportação e os 15 mockups. Nenhuma mudança na semântica do motor de conversação nesta leva.

| Arquivo | Mudança | Justificativa |
|---|---|---|
| studio/v4.js | Formulários para empresa, contatos, condições, produtos, tamanhos, horários, FAQ, categorias e pendências | Evitar edição obrigatória de JSON e preservar campos não editados. |
| studio_history.py | Histórico limitado a 50 snapshots de configuração, grafo e cenários; comparação e restauração monotônica | Recuperar alterações sem confundir revisões ou manter provas obsoletas. |
| studio_server.py | Integração do histórico com persistência atômica existente, validação de grupos e FAQ, novas operações protegidas por token e revisão | Impedir cadastros estruturalmente inválidos e alterações concorrentes indevidas. |
| studio/audit.js | Exploração limitada de botões reais do motor | Encontrar respostas vazias ou botões indisponíveis sem inventar conexões. |
| studio/runner.js | Contagem de cenários distintos e resultado da auditoria; estado formal explicitamente pendente | Não confundir provas básicas repetidas com homologação de 50 casos. |
| studio/app.js, index.html, style.css | Integração de formulários, mapa de ações, histórico, inspeção filtrável de nós e relações, painel de provas | Expor funções operacionais mantendo a estrutura visual V3. |
| testes/studio_v4.py | Dez novos testes | Verificar histórico, restauração, migração, validação e auditoria. |

## Testes
12 testes de integração V3, 10 testes V4 e 12 regressões JS V2 aprovados; ver TESTES_V4.txt. Sintaxe JS e compilação Python aprovadas. Sem teste de navegação real nesta entrega. Não houve homologação WhatsApp/Instagram/Windows.

## Limites e decisões
- Histórico retém 50 snapshots por cliente; não é backup externo. Restauração recupera configuração, grafo e cenários, incrementa versão, invalida provas e remove referências ativas de pacote/manual; arquivos anteriores e registros de instalação não são apagados.
- Mapa visual somente das ações observadas no menu inicial; editor livre de nós e transições executáveis pendente. Grafo filtrável textual, não canvas de grafo.
- Auditoria até 6 turnos/200 estados com abstração de estado, não prova ausência de ciclos ou becos globalmente. Entradas livres precisam de cenários próprios. Não implementado o portão formal 48/50, aceite de caminhos sem prova e revisão de diferenças. Exportação experimental continua usando o critério básico V3.
- Persistência JSON mantida para evitar migração SQL prematura. Validação de todos os campos, banco robusto, orçamento, promoção de conhecimento, NLP avançada e treinamento autônomo pendentes.
- Referências originais volumosas e backups não duplicados (mesma decisão V2/V3). Preserve o RAR original.
