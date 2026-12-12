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
            page.get_by_role('button',name='Novo cliente',exact=True).click()
            name=page.get_by_label('Nome ou referência do cliente (opcional se constar nas fontes)',exact=True)
            text=page.get_by_label('Texto do cliente (cole ou digite)',exact=True)
            page.get_by_role('button',name='Analisar todos os dados').click()
            expect(text).to_have_attribute('aria-invalid','true');expect(text).to_be_focused()
            text.fill('**Pagamento**\n- **PIX:** imediato')
            expect(text).not_to_have_attribute('aria-invalid','true')
            page.get_by_role('button',name='Analisar todos os dados').click()
            expect(name).to_have_attribute('aria-invalid','true');expect(name).to_be_focused()
            text.fill((root/'PROGRAMA_V1/testes/lumina_tech.md').read_text())
            full='Lumina Tech Brasil Comércio e Tecnologia Ltda.';slug='lumina-tech-brasil-comercio-e-tecnologia-ltda'
            expect(name).to_have_value(full);expect(name).not_to_have_attribute('aria-invalid','true')
            page.locator('#panel select').first.select_option('sac')
            page.get_by_role('button',name='Analisar todos os dados').click()
            page.get_by_role('heading',name='Conferir dados minerados').wait_for()
            assert not server.path(slug).exists()
            expect(page.get_by_label('Nome da empresa (confirme antes de salvar)')).to_have_value(full)
            page.get_by_role('button',name='Adicionar Produtos e serviços',exact=True).click()
            page.get_by_role('button',name='Aplicar',exact=True).click()
            expect(page.locator('dialog input').first).to_have_attribute('aria-invalid','true')
            page.locator('dialog input').first.fill('Mouse');page.locator('dialog input').nth(3).fill('-50')
            page.get_by_role('button',name='Aplicar',exact=True).click();expect(page.locator('dialog input').nth(3)).to_have_attribute('aria-invalid','true')
            page.locator('dialog input').nth(3).fill('50,00');page.get_by_role('button',name='Aplicar',exact=True).click()
            expect(page.locator('dialog')).to_have_count(0)
            company=page.get_by_label('Nome da empresa (confirme antes de salvar)');company.fill('');page.get_by_role('button',name='Confirmar e salvar').click();expect(company).to_have_attribute('aria-invalid','true');company.fill(full)
            page.screenshot(path=str(root/'documentos/capturas/historico/CONFERENCIA_V12_7.png'),full_page=True)
            page.get_by_role('button',name='Confirmar e salvar').click();page.get_by_role('heading',name='Diagrama visual').wait_for()
            assert server.load(slug)['chat']['nome']==full
            page.locator('nav button').filter(has_text='Início').click();page.get_by_role('button',name='Novo cliente',exact=True).click()
            page.get_by_label('Nome ou referência do cliente (opcional se constar nas fontes)').fill(full);page.get_by_label('Texto do cliente (cole ou digite)').fill((root/'PROGRAMA_V1/testes/lumina_tech.md').read_text());page.locator('#panel select').first.select_option('sac');page.get_by_role('button',name='Analisar todos os dados').click();page.get_by_text('Já existe um cadastro com identificação semelhante.',exact=False).wait_for();assert not server.path(slug+'-2').exists();page.get_by_role('button',name='Confirmar e salvar').click();page.get_by_role('heading',name='Diagrama visual').wait_for();assert server.load(slug+'-2')['chat']['nome']==full;assert server.load(slug)['rev']==1
            assert not errors,errors
            print('V12.7: campo vazio destacado, foco, remoção do alerta ao corrigir, nome automático, nome completo manual, colisão sem sobrescrita, preço inválido, modal, confirmação — OK')
            browser.close()
    finally:http.shutdown();http.server_close()
