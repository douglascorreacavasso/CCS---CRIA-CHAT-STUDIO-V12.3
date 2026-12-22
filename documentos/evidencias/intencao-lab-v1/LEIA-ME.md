# CCS: classificação de intenção com grafo isolado

Candidato local opt-in; não altera tabela de diálogos, grafo global, operação
de chat, interface ou instalador. O servidor existente verifica host, origem
e token antes de despachar `POST /api/intencao_lab`. A ação exige
`laboratorio_sintetico:true`, um chat local existente, pergunta revisável
e as revisões explícitas no corpo da solicitação. O protótipo não importa
históricos de chats, não aciona provedores e não envia mensagens.

Cada elemento de `revisoes` deve incluir `espaco` igual a `chat`,
`conversa`, `frase`, `intencao`, `resposta_id`, `consentido:true`
e `revisado:true`. O identificador de resposta é opaco, não é o texto
de uma resposta nem autoriza sua entrega. Espaços estrangeiros são ignorados;
ambiguidade de intenção ou de resposta, ausência de consentimento ou suporte
insuficiente fazem o sistema se abster. A função usa `grafo.ensinar` para criar
um grafo novo só nesta consulta, aprende frequências pela estrutura nativa de
palavras e intenções e combina isso com similaridade de frases. Não usa
pesos neurais ou dados reais de usuários.

## Evidência

9 conversas sintéticas revisadas, 6 conversas diferentes reservadas.
Resultado: refinamento por grafo 6/6 contra 5/6 de vizinho fuzzy.
O teste HTTP exercitou token, abstenção, conflito, ausência de consentimento,
isolamento, bloqueio de acesso ao grafo geral e preservação byte a byte dos
arquivos de teste. Regressão relevante: 14/14. Amostra pequena, nenhum ganho
de produção demonstrado, nenhuma implantação de atendimento.

```
PYTHONPATH=PROGRAMA_V1 python -B PROGRAMA_V1/testes/test_intencao_lab.py
PYTHONPATH=PROGRAMA_V1:PROGRAMA_V1/testes python -B -m unittest test_intencao_lab test_language test_imports_v1215 test_deployment_v1218
```
