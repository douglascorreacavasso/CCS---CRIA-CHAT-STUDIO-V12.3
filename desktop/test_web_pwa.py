"""End-to-end export smoke test: actual Chromium and service worker, no customer data."""
import functools
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from academy_browser import launch_options

ROOT = Path(__file__).resolve().parents[1]
EXPORT = """
const fs=require('fs'),D=require('./PROGRAMA_V1/studio/dialogue_core.js'),
X=require('./PROGRAMA_V1/studio/interchange_core.js'),
W=require('./PROGRAMA_V1/studio/webdelivery_core.js');
const p=W.packageWeb(D.sample(),{id:'demo-chat',theme:'dark'},D,X);
fs.writeFileSync(process.argv[1],Buffer.from(W.zip(p.files)));
"""

def main():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        archive = root / 'export.zip'
        site = root / 'site'
        site.mkdir()
        subprocess.run(['node','-e',EXPORT,str(archive)], cwd=ROOT, check=True)
        with ZipFile(archive) as z:
            z.extractall(site)
        server = ThreadingHTTPServer(('127.0.0.1', 0),
            functools.partial(SimpleHTTPRequestHandler, directory=str(site)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pl:
                browser = pl.chromium.launch(**launch_options(pl.chromium))
                try:
                    context = browser.new_context(service_workers='allow')
                    page = context.new_page()
                    page.set_default_timeout(15000)
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    url = f'http://127.0.0.1:{server.server_port}/'
                    page.goto(url)
                    page.get_by_role('button', name='Suporte', exact=True).click()
                    page.get_by_role('button', name='Falar com a equipe', exact=True).click()
                    assert 'Consulte o canal' in page.get_by_role('log').inner_text()
                    page.get_by_role('button', name='Reiniciar conversa').click()
                    assert 'Como posso ajudar?' in page.get_by_role('log').inner_text()
                    page.get_by_role('textbox').fill('inválido')
                    page.get_by_role('button', name='Enviar', exact=True).click()
                    assert 'Escolha uma opção válida.' in page.get_by_role('log').inner_text()
                    page.wait_for_function('navigator.serviceWorker.controller !== null')
                    context.set_offline(True)
                    for route in ('', 'index.html'):
                        page.goto(url + route)
                        page.get_by_role('button', name='Horários', exact=True).click()
                        assert '9h às 18h' in page.get_by_role('log').inner_text()
                        page.get_by_role('button', name='Reiniciar conversa').click()
                        assert 'Como posso ajudar?' in page.get_by_role('log').inner_text()
                    assert not errors, errors
                    print('APROVADO: exportação ZIP, navegação, entrada inválida, reinício e PWA offline nas duas URLs.')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

if __name__ == '__main__':
    main()
