# Pré-verificação offline da entrega acadêmica (R2)

Este complemento não altera o workflow publicado nem inicia o Docker. Ele apenas examina a estrutura de um JSON de workflow; não executa código dos nós, não lê .env, não acessa Telegram/OpenWeather e não consulta credenciais. Identifica sinais conhecidos de segredos literais, mas **não substitui uma revisão privada completa**. Nunca compartilhe exportações locais com dados ou identificadores reais.

## No terminal, a partir de exemplos/bot-clima-telegram

Com Python 3 instalado:

    python preflight-offline/preflight.py workflow-chatbot-telegram.json --mode delivery

O modo entrega exige JSON inativo, sem referências de credenciais nem dados fixados, com 17 nós e rotas previstas. Resultado real observado no blob público deba2b7bd3ea12acebfcb367abe13c1d44cf4f24: **16/16 verificações**, sem execução online.

## Antes de testar localmente (quando o serviço autorizado voltar a rodar)

1. No Telegram, abra a conta oficial [@BotFather](https://t.me/BotFather), use /newbot se ainda não tiver o bot, e guarde o token em local privado.
2. No n8n, abra **Telegram Trigger**, escolha **Telegram API** em Credentials, insira o token no campo Access Token e salve. Não coloque o token no JSON.
3. Nos nós **Telegram - Temperatura** e **Telegram - Mensagem de erro**, selecione a **mesma credencial**. Isso corrige as referências faltantes no fluxo.
4. Confirme a variável OPENWEATHER_API_KEY no ambiente privado da instância dedicada e a política que permite acesso à expressão da variável. Não mude o serviço compartilhado e não envie a chave.
5. Se for receber eventos via webhook do Telegram, confirme uma URL HTTPS pública aprovada, TLS válido, encaminhamento apenas de webhook (editor administrativo protegido) e WEBHOOK_URL configurado. Não abra túnel/porta sem autorização. Polling e webhook do mesmo bot não devem concorrer.
6. Com o workflow inativo, exporte uma cópia local e **não publique essa cópia**. Execute o modo local somente depois das verificações manuais:

       python preflight-offline/preflight.py caminho-do-workflow-local.json --mode local --confirm-dedicated --confirm-openweather --confirm-env-access --confirm-https-webhook

Essas quatro flags são **declarações manuais**, não provas da configuração. O verificador não confirma token, ativação da chave, TLS, endpoint ou mensagens entregues. Ele não exige o valor dos segredos nem os imprime.

Sem essas confirmações, o JSON público obteve **13/21** verificações em modo local: três referências Telegram ausentes, pareamento da credencial não verificado e quatro declarações manuais pendentes. Isso é esperado num arquivo distribuído sem segredos, não é erro no código de clima.

7. Só então execute o teste real autorizado no n8n e no próprio Telegram, seguindo o guia original. Verifique resposta de sucesso e erro e não mostre token em capturas. Só ative/publique o workflow após prova real.

O New API também dispõe de conector oficial e opt-in, pin 37da9d3a19ddb030a1fd24359d58b3ae32eb786c. Ele não foi executado nesta rodada. O modo webhook do n8n não precisa que outro cliente faça polling simultaneamente.

## Testes novos

    cd preflight-offline
    python -m unittest -v test_preflight

22 testes com fixture sintético inerte, sem código de negócio executado, incluindo credencial ausente/divergente, segredo literal fictício, conexão incorreta, destinatário fixo, endpoint alterado, HTTP inesperado e confirmação manual faltando. Este complemento só verifica o gate offline; não repete os 29 testes anteriores, as cidades nem a homologação Telegram. Código de saída 0 = gate offline aprovado; 2 = bloqueado. O resultado sempre diz live_verified:false.

Referências: [credenciais Telegram do n8n](https://docs.n8n.io/integrations/builtin/credentials/telegram/), [webhook Telegram](https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.telegramtrigger/common-issues/), [OpenWeather](https://openweathermap.org/api/current), [Telegram Bot API](https://core.telegram.org/bots/api).

