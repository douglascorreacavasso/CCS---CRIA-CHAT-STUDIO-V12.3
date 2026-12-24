# CCS R38 — acabamento desktop e homologação Windows

Base congelada R37 98b2fc9201e54b54fa49c3bb30a99cc52d98cf5d.
Acabamento: ícones SVG lineares nas seis estações, navegação ativa, chips no cabeçalho, bordas e sombras de vidro coerentes, barras verde-esmeralda em toda a janela/mesa/preview, trilho escuro, thumb #639d7a, largura utilizável, fallback WebKit/Firefox e foco/reduced-motion preservados. Paleta verde e logotipo original intactos. Sem remover as 22 ferramentas, fluxograma ou simulador.

## Testes reais no Windows
- V13 OCR: fonte de fixture portátil (DejaVu/Arial/Pillow). Tesseract real leu PNG e PDF escaneado; 13/13, nenhuma asserção afrouxada.
- Suíte integral scripts/testar.py com Python de desenvolvimento, UTF-8: EXIT 0, incluindo as suítes Python e JavaScript, I18N 22 menus, centenas/milhares de verificações já existentes. Nenhuma chamada n8n/Telegram real.
- Executável Windows R38, runtime CCS pré-existente Electron 45.6.1/Python 3.13, janela real oculta: seis mesas, 22 menus, seis ícones aria-hidden, logo 256px, glass/sombra, scroll raiz e navegação rgb(99,157,122) rgb(16,44,32), scrollbar largura auto, backend loopback. Fluxograma SVG e prévia Telegram coexistem (539.188px / 359.453px). Capturas anexas são sintéticas, não dados reais.

## Distribuição
Artefato ZIP candidato contém executável Windows, fontes da aplicação, ícones/logo originais, instruções, licenças/termos disponíveis, e New API R3 pinada (server.py blob 4177b2dec6f8b81cebee858126e3810c359b3be5 e ccs_n8n.py blob ff09e51b76f89328fa293342508c0cd8151cb90a, fonte New-API commit c23ce1a51b69853a8c5c3bd618d2968f6c72e4bb). Ao extrair, execute Cria Chat Studio - R38.exe. O runtime CCS 0.12.21 AMD64 precisa estar previamente instalado, ou ser indicado por CCS_CANDIDATE_RUNTIME / pasta runtime ao lado. Não se trata de instalador autônomo; o antigo INICIAR.exe não está no pacote para evitar instalação acidental da versão anterior.
Perfil candidato próprio desktop-profile-r38; smoke desktop-smoke-r38. Nunca toca o perfil oficial. A migração de dados reais requer backup e autorização explícita. A R36 conserva perfil de aprendizado/estado, sem reset; n8n ao vivo está bloqueado pelo estado anterior do engine, não foi iniciado Docker, não houve publicação nem webhook.
