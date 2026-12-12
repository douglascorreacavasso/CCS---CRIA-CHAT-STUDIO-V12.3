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
            page.set_content(html)
            page.evaluate("()=>{window.fetch=async(path,opts)=>{let r=await realAPI(path,opts);return {ok:r.ok,json:async()=>r.data}}}")
            page.add_style_tag(content=urllib.request.urlopen(origin+'/style.css').read().decode())
            for script in scripts:page.add_script_tag(content=urllib.request.urlopen(origin+script).read().decode())
            page.get_by_role('button',name='Novo cliente',exact=True).click()
            page.locator('#panel input').first.fill('demo');page.locator('#panel select').first.select_option('faq')
            page.locator('#panel textarea').first.fill('Nome: Loja Aurora\nTelefone: 41999999999\nPrazo de garantia: 30 dias')
            img=Image.new('RGB',(1100,350),'white');d=ImageDraw.Draw(img);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',55);d.text((25,35),'Nome: Loja Aurora\nTelefone: 41999999999',fill='black',font=font)
            folder=pathlib.Path(temp)/'folder.png';img.save(folder);page.locator('input[type=file]').set_input_files(str(folder))
            page.get_by_role('button',name='Importar e minerar arquivos').click();page.get_by_text('Importação concluída',exact=False).wait_for(timeout=30000)
            assert 'OCR local' in page.locator('#panel').inner_text()
            page.get_by_role('button',name='Analisar todos os dados').click()
            page.get_by_role('heading',name='Conferir dados minerados').wait_for()
            # Label and adjacent input are rendered by field helper.
            def field(label):return page.locator('label').filter(has_text=label).locator('xpath=following-sibling::*[1]')
            field('Rótulo genérico que o analisador não reconheceu').fill('Prazo de garantia')
            field('Pergunta genérica correspondente').fill('Qual é o prazo de garantia?')
            page.get_by_role('button',name='Ensinar identificação para próximas análises').click()
            page.get_by_text('Regra aprendida',exact=False).wait_for()
            page.get_by_role('button',name='Reanalisar fontes com novas regras').click()
            page.get_by_role('button',name='Recuperar proposta anterior').wait_for()
            assert any('30 dias' in x for x in page.locator('#panel textarea').evaluate_all('(es)=>es.map(e=>e.value)'))
            page.get_by_role('button',name='Confirmar e salvar',exact=True).click()
            page.get_by_role('heading',name='Diagrama executável').wait_for()
            page.get_by_role('button',name='Texto',exact=True).click()
            area=page.locator('label').filter(has_text='Estrutura do fluxo (JSON)').locator('xpath=following-sibling::*[1]')
            flow={'start':'inicio','trigger':'guia de atendimento','auto_start':True,'nodes':[{'id':'inicio','type':'menu','text':'Olá! Sou Aurora.','options':[{'label':'Horários','target':'fim'}]},{'id':'fim','type':'end','text':'Atendemos das 9h às 18h.','options':[]}]}
            area.fill(json.dumps(flow));page.get_by_role('button',name='Visual',exact=True).click()
            page.get_by_role('button',name='Adicionar quadradinho').click();page.locator('svg g[aria-label="inicio"]').click()
            page.get_by_role('button',name='Conectar selecionado ao próximo').click();page.locator('svg g[aria-label="bloco1"]').click()
            page.get_by_role('button',name='Simular diagrama animado').click()
            page.get_by_role('heading',name='Simulação do diagrama').wait_for()
            page.get_by_role('button',name='Horários',exact=True).click()
            page.get_by_text('Atendemos das 9h às 18h.',exact=True).wait_for()
            page.screenshot(path=str(root/'documentos/capturas/historico/DIAGRAMA_V12_3.png'))
            page.get_by_role('button',name='Validar e salvar',exact=True).click()
            page.get_by_text('Fluxo e posições salvos.',exact=True).wait_for()
            page.locator('nav').get_by_role('button',name='Simular',exact=True).click()
            page.get_by_text('Olá! Sou Aurora.',exact=True).wait_for()
            page.get_by_role('button',name='Iniciar gravação').click()
            page.wait_for_timeout(500);page.get_by_role('button',name='Horários',exact=True).click();page.wait_for_timeout(850)
            with page.expect_download(timeout=15000) as dl:page.get_by_role('button',name='Parar e exportar').click()
            dest=root/'docs'/dl.value.suggested_filename;dl.value.save_as(str(dest));assert dest.stat().st_size>1000
            print('Vídeo exportado:',dest.name,dest.stat().st_size,'bytes')
            page.locator('nav').get_by_role('button',name='Provas',exact=True).click()
            page.locator('#panel details summary').first.click();page.get_by_role('button',name='Executar este cenário').first.click()
            page.get_by_role('button',name='Baixar relatório JSON').wait_for(timeout=30000)
            with page.expect_download() as dl:page.get_by_role('button',name='Baixar relatório JSON').click()
            dest=pathlib.Path(temp)/'relatorio.json';dl.value.save_as(str(dest));assert json.loads(dest.read_text())['total']==1
            # V12.4: real UI checks; graph must not be displayed or returned over HTTP.
            assert not page.locator('nav').get_by_role('button',name='Grafo',exact=True).count()
            assert page.locator('nav button').nth(12).is_hidden()
            assert not page.evaluate('()=>Object.prototype.hasOwnProperty.call(p,"grafo")')
            page.locator('nav').get_by_role('button',name='Exportar',exact=True).click()
            with page.expect_download() as dl:page.get_by_role('button',name='Baixar projeto portátil .ccb.json').click()
            doc=pathlib.Path(temp)/'export.ccb.json';dl.value.save_as(str(doc));assert json.loads(doc.read_text())['format']=='criachat.ccb'
            page.locator('nav').get_by_role('button',name='Início',exact=True).click()
            page.get_by_role('button',name='Réplica supervisionada').click()
            page.get_by_role('heading',name='Réplica supervisionada').wait_for()
            assert page.locator('#panel input').count()>=2
            print('V12.4 UI: grafo oculto, CCB real exportado e acesso à réplica supervisionada — OK')
            assert not errors,errors
            browser.close()
            print('Chromium + backend HTTP real: cadastro, OCR, aprendizado de rótulo, reanálise, diagrama visual/textual, conexões, simulação, vídeo e relatório: OK')
    finally:http.shutdown();http.server_close()
