"""Exercise the real Studio settings and persisted language via Chromium and HTTP."""
import sys
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from academy_browser import launch_options

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'PROGRAMA_V1'))
import studio_server as studio

with tempfile.TemporaryDirectory() as tmp:
    studio.ROOT = Path(tmp)
    server = ThreadingHTTPServer(('127.0.0.1', 0), studio.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**launch_options(p.chromium))
            page = browser.new_page(viewport={'width':1280,'height':900})
            page.set_default_timeout(15000)
            errors=[]
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.get_by_role('button', name='Configurações', exact=True).click()
            page.get_by_label('Idioma da interface').select_option('en')
            page.get_by_role('button', name='Salvar idioma').click()
            page.get_by_role('heading', name='Settings', exact=True).wait_for()
            assert page.locator('html').get_attribute('lang')=='en'
            page.reload()
            page.get_by_role('button', name='Settings', exact=True).click()
            assert page.get_by_label('Interface language').input_value()=='en'
            page.get_by_label('Interface language').select_option('pt-BR')
            page.get_by_role('button', name='Save language').click()
            page.get_by_role('heading', name='Configurações', exact=True).wait_for()
            assert page.locator('html').get_attribute('lang')=='pt-BR'
            assert not errors, errors
            assert studio.dispatch('meta',{})['clientes']==[]
            browser.close()
            print('APROVADO: idioma da interface, seleção, persistência após reload e retorno PT-BR.')
    finally:
        server.shutdown()
        server.server_close()
