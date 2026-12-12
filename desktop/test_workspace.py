"""Real local backend through Chromium; HTTP routing fallback preserves the actual API."""
import json, os, tempfile, threading, urllib.request, urllib.error, sys, pathlib, base64
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'PROGRAMA_V1'))
import studio_server as server
with tempfile.TemporaryDirectory() as temp:
    server.ROOT=pathlib.Path(temp)/'dados'; http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    th=threading.Thread(target=http.serve_forever,daemon=True);th.start()
    origin=f'http://127.0.0.1:{http.server_port}'
    try:
        with sync_playwright() as pl:
            browser=pl.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(viewport={'width':1260,'height':900},accept_downloads=True)
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
            # Browser policy blocks localhost navigation; inject the exact served HTML and scripts.
            # All API calls go through the actual HTTP server via a Playwright binding.
            import re
            html=urllib.request.urlopen(origin).read().decode()
            scripts=re.findall(r'<script[^>]+src="([^"]+)"[^>]*></script>',html)
            html=re.sub(r'<script[^>]+src="[^"]+"[^>]*></script>','',html)
            html=re.sub(r'<link[^>]+(?:stylesheet|icon)[^>]*>','',html)
            def bridge(path,opts):
                try:
                    req=urllib.request.Request(origin+path,data=opts.get('body','').encode(),headers=opts.get('headers',{}),method='POST')
                    with urllib.request.urlopen(req,timeout=140) as r:return {'ok':True,'data':json.load(r)}
                except urllib.error.HTTPError as e:return {'ok':False,'data':json.load(e)}
            page.expose_function('realAPI',bridge)
            page.set_content(html.replace('src="/logo.png"','src="data:image/png;base64,'+base64.b64encode((root/'PROGRAMA_V1/studio/logo.png').read_bytes()).decode()+'"'))
            page.evaluate("()=>{window.fetch=async(path,opts)=>{let r=await realAPI(path,opts);return {ok:r.ok,json:async()=>r.data}}}")
            page.add_style_tag(content=urllib.request.urlopen(origin+'/style.css').read().decode())
            for script in scripts:page.add_script_tag(content=urllib.request.urlopen(origin+script).read().decode())
            page.get_by_role('button',name='Novo cliente',exact=True).click()
            page.locator('#panel input').first.fill('lumina');page.locator('#panel select').first.select_option('sac')
            page.locator('#panel textarea').first.fill((root/'PROGRAMA_V1/testes/lumina_tech.md').read_text())
            assert page.get_by_role('button',name='Confirmar e salvar').count()==0
            page.get_by_role('button',name='Analisar todos os dados').click()
            page.get_by_role('heading',name='Conferir dados minerados').wait_for()
            assert page.locator('nav button.selected').inner_text()=='Conferir dados'
            assert not server.path('lumina').exists()
            assert page.locator('.summarycard16').filter(has_text='Produtos e serviços').locator('.number16').inner_text()=='4'
            assert page.locator('.summarycard16').filter(has_text='Políticas da empresa').locator('.number16').inner_text()=='9'
            page.get_by_role('button',name='Lâmpada Smart Wi-Fi RGB',exact=True).click()
            page.locator('dialog').wait_for();assert '69.9' in page.locator('dialog input').evaluate_all('(els)=>els.map(x=>x.value)')
            page.get_by_role('button',name='Fechar',exact=True).click()
            page.get_by_role('button',name='Adicionar Produtos e serviços',exact=True).click()
            page.locator('dialog input').first.fill('Mouse ergonômico');page.locator('dialog input').nth(3).fill('49,90');page.get_by_role('button',name='Aplicar',exact=True).click()
            assert page.locator('.summarycard16').filter(has_text='Produtos e serviços').locator('.number16').inner_text()=='5'
            page.locator('#panel textarea').first.fill('**Nome da empresa:** Lumina Tech Brasil Comércio e Tecnologia Ltda.\n- **Site:** https://example.com\n- **Cargos:** Técnico; Gerente')
            page.get_by_role('button',name='Atualizar com dados faltantes').click();page.get_by_text('Dados complementados.',exact=False).wait_for()
            assert page.locator('.summarycard16').filter(has_text='Cargos').locator('.number16').inner_text()=='2'
            page.screenshot(path=str(root/'documentos/capturas/historico/CONFERENCIA_V12_6.png'),full_page=True)
            page.get_by_role('button',name='Confirmar e salvar',exact=True).click();page.get_by_role('heading',name='Diagrama visual').wait_for()
            assert len(server.load('lumina')['chat']['dados']['produtos'])==5
            page.screenshot(path=str(root/'documentos/capturas/historico/FLUXO_V12_6.png'),full_page=True)
            page.locator('.workspacecard16').nth(1).get_by_role('button',name='Expandir').click()
            page.get_by_role('button',name='+ Novo bloco',exact=True).click()
            # Link to new block with the keyboard-accessible connector as well as actual pointer drag.
            page.locator('svg g[data-node="inicio"]').click()
            source=page.locator('svg [data-port="inicio"]');target=page.locator('svg g[data-node="bloco1"] rect');source.scroll_into_view_if_needed();a=source.bounding_box();b=target.bounding_box()
            page.mouse.move(a['x']+a['width']/2,a['y']+a['height']/2);page.mouse.down();page.mouse.move(b['x']+b['width']/2,b['y']+b['height']/2,steps=12);page.mouse.up()
            assert page.locator('.inspector16 label').filter(has_text='Opção → bloco1').count()==1
            page.get_by_role('button',name='Salvar fluxo',exact=True).click();page.get_by_text('Fluxo e posições salvos.',exact=True).wait_for()
            page.get_by_role('button',name='▶ Play',exact=True).click();page.get_by_role('button',name='Ⅱ Pause',exact=True).click()
            page.locator('.sim16').get_by_role('button',name='Opção 6',exact=True).count()
            # Select the real generated option for the new edge, not a guessed index.
            option=next(x['label'] for x in server.load('lumina')['chat']['flow_v10']['nodes'][0]['options'] if x['target']=='bloco1')
            page.locator('.sim16').get_by_role('button',name=option,exact=True).click();page.wait_for_timeout(850);assert 'Nova resposta' not in page.locator('.log16').inner_text()
            page.get_by_role('button',name='▶ Play',exact=True).click();page.locator('.log16').get_by_text('Nova resposta',exact=True).wait_for(timeout=4000)
            page.screenshot(path=str(root/'documentos/capturas/historico/DIAGRAMA_V12_6.png'),full_page=True)
            assert not errors,errors
            print('V12.6: navegação, proposta sem gravação, contagens, modal, complemento, confirmação atômica, diagrama, arraste de conexão, Play/Pause — OK')
            browser.close()
    finally:http.shutdown();http.server_close()
