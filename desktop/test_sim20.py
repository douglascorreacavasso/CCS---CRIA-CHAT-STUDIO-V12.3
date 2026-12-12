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
            from playwright.sync_api import expect
            page.set_default_timeout(4500)
            page.get_by_role('button',name='Novo cliente',exact=True).click()
            page.locator('#panel select').first.select_option('sac')
            page.locator('#panel textarea').first.fill((root/'PROGRAMA_V1/testes/lumina_tech.md').read_text())
            page.get_by_role('button',name='Analisar todos os dados').click()
            page.get_by_role('heading',name='Conferir dados minerados').wait_for()
            page.get_by_role('button',name='Adicionar Produtos e serviços',exact=True).click()
            page.locator('dialog input').first.fill('Mouse ergonômico');page.locator('dialog input').nth(3).fill('49,90');page.get_by_role('button',name='Aplicar',exact=True).click()
            page.get_by_role('button',name='Confirmar e salvar',exact=True).click();page.get_by_role('heading',name='Diagrama visual').wait_for()
            expect(page.locator('svg g[data-node="produto_4"]')).to_have_count(1)
            page.get_by_role('button',name='▶ Play',exact=True).click()
            expect(page.locator('.log16')).to_contain_text('1. Conhecer produtos')
            expect(page.locator('.phonelog20')).to_contain_text('1. Conhecer produtos')
            page.get_by_role('button',name='● Gravar MP4',exact=True).click()
            expect(page.locator('.recordstatus20')).to_contain_text('REC')
            page.wait_for_timeout(800)
            page.locator('.textview20 input').fill('1');page.get_by_role('button',name='Enviar / enfileirar').click()
            expect(page.locator('.phonelog20')).to_contain_text('Mouse ergonômico')
            expect(page.locator('.log16')).to_contain_text('349,90')
            page.locator('.sim20').evaluate('(el)=>el.scrollIntoView({block:"start"})');page.screenshot(path=str(root/'documentos/capturas/historico/CATALOGO_V12_10.png'),full_page=False)
            page.wait_for_timeout(850)
            page.locator('.phoneopts20 summary').click();page.locator('.phoneopts20').get_by_role('button',name='2. Teclado Mecânico Sem Fio Pro',exact=True).click()
            expect(page.locator('.log16')).to_contain_text('40h')
            page.get_by_role('textbox',name='Mensagem no celular').fill('e a garantia?');page.get_by_role('button',name='Enviar pelo celular').click()
            expect(page.locator('.log16')).to_contain_text('A garantia de Teclado Mecânico Sem Fio Pro é de 24 meses.')
            expect(page.locator('.phonelog20')).to_contain_text('A garantia de Teclado Mecânico Sem Fio Pro é de 24 meses.')
            page.wait_for_timeout(1200)
            with page.expect_download(timeout=12000) as dl:
                page.get_by_role('button',name='■ Parar e exportar').click()
            dl.value.save_as(str(root/'documentos/capturas/historico/DEMONSTRACAO_V12_10.mp4'))
            page.locator('.sim20').evaluate('(el)=>el.scrollIntoView({block:"start"})');page.screenshot(path=str(root/'documentos/capturas/historico/SIMULACAO_V12_10.png'),full_page=False)
            page.get_by_role('button',name='Ⅱ Pause',exact=True).click();page.get_by_role('textbox',name='Mensagem no celular').fill('horario');page.get_by_role('button',name='Enviar pelo celular').click();expect(page.locator('.sim20')).to_contain_text('1 mensagem(ns) na fila');page.get_by_role('button',name='▶ Play',exact=True).click();expect(page.locator('.phonelog20')).to_contain_text('Segunda a sexta')
            page.get_by_role('button',name='Salvar fluxo',exact=True).click();page.get_by_text('Fluxo e posições salvos.',exact=True).wait_for()
            assert not errors,errors
            print('V12.10 Chromium: seleção numérica, texto e celular sincronizados, clique no celular, MP4 real, pausa e retomada, salvar — OK')
            browser.close()
    finally:http.shutdown();http.server_close()
