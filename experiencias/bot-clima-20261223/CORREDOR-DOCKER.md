# Corredor real CCS → New API → n8n Docker, 23/12/2026

Prova real pela interface CCS em Edge: botão **Gerar e importar Clima pelo New API / Docker**. O modelo demonstração Clima é gerado pelo próprio CCS; o servidor New API pinado recebe uma operação HTTP local de escopo único e token efêmero, executa o mesmo motor CCS e confere JSON exatamente igual ao fornecido pela UI. Apenas então importa o rascunho via CLI oficial n8n no container dedicado n8n-pos-clima, Docker Desktop local via named pipe fixa. Não requer chave REST n8n neste corredor, mas exige Docker já acessível e autorização explícita na interface. Nenhuma permissão Docker alterada.

## Resultado real
- 5/5 verificações reais de navegador + integração.
- 13/13 verificações fixture contra IDs duplicados, exposição pública, alteração de grafo, active true, credenciais, ausência de autorização, limpeza.
- 595/595 testes nativos CCS executados no motor.
- Instância n8n 2.27.5, novo ID **ccsWeatherUi1b6a9b7f6839**, inativo, sem credenciais, 16 nós, 19 conexões. Comparação de nós/conexões exata na reexportação oficial; IDs anteriores preservados. Ambos temporários remotos removidos e verificados por comandos test; ID novo listado oficialmente entre inativos.
- SHA256 do workflow canônico: 4a2fdb098258e25b4cde5759182c47544fd9cf6083401bce8cbe76e3868bb908
- SHA256 do grafo, chaves ordenadas e UTF-8: 053951371f8f217bdf5d62cb7dec8e6aa68a909f4cff6832d0c04a29482f9230
- [Acesso ao rascunho local](http://localhost:5679/workflow/ccsWeatherUi1b6a9b7f6839) exige sessão autorizada no computador.
- Não houve execução externa, publicação ou instalação/substituição do CCS.

## Acesso à bancada candidata
Executar somente da cópia isolada em E:, em PowerShell:
```powershell
$base = 'E:\CCS_QA_TEMP\Bot-Clima-Candidato-20261223'
$env:CRIA_CHAT_DATA = "$base\isolated-ccs-data"
$env:CCS_ENABLE_WEATHER_DOCKER = '1'
$env:CCS_NEW_API_SOURCE = "$base\new_api_server.py"
py -3.14 -B "$base\ccs\PROGRAMA_V1\studio_server.py" --port 8766
```
Abrir **http://127.0.0.1:8766**, aba **Automações**, seção **Corredor Clima — CCS → New API → n8n Docker local**. Marcar autorização e confirmar um novo rascunho somente se realmente necessário. O botão gera novo ID a cada ação autorizada; não repetir a prova sem necessidade. Para encerrar servidor candidato, Ctrl+C. Restam homologação de instalador e possibilidade de ativação real somente após credenciais e autorização próprias.

Para reconstruir em outro ambiente, a fonte New API deve ser o blob pinado 4177b2dec6f8b81cebee858126e3810c359b3be5 de `experimento/new-api-operacional-v01/programa/candidato/server.py`. A source CCS automation_core.js é pinada e os comandos Docker são fixos; o programa refusa versão/porta diferentes, não instala Docker, não usa shell, não aceita comandos ou modelos arbitrários. O transporte REST oficial permanece disponível e requer chave local do n8n. Sem acesso Docker, o candidato explica a falha sem conceder permissões.

A prova foi realizada uma única vez. O teste reproduzível `docker-ui-live.py` só permite criar novo rascunho mediante flag `--allow-create-new-inactive` e autorização. O teste `docker-fixture.py` não acessa Docker real.

A captura real mostra também o aviso vermelho do teste negativo (clique sem checkbox) seguido do recibo bem-sucedido. O recibo é real, não um mock.
