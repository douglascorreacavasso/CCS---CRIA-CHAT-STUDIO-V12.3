"""Exercise the real Studio settings and persisted language via Chromium and HTTP."""
import sys
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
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
            page.get_by_role('button', name='Academy', exact=True).click()
            page.get_by_role('button', name='Start quiz').click()
            for i in range(44):
                expected = page.evaluate('(i)=>CCSQuizEnglish.lesson(CriaAula.lessons[i])', i)
                # Next question is rendered only after the asynchronous progress save.
                expect(page.locator('.academy-card h2')).to_have_text(expected[2], timeout=15000)
                expect(page.locator('.academy-option span:nth-child(2)')).to_have_text(expected[3], timeout=15000)
                page.locator('.academy-option').nth(expected[4]).click()
                page.get_by_role('button', name='Answer', exact=True).click()
                page.get_by_text('✓ Correct answer!',exact=False).wait_for()
                page.get_by_role('button', name='Finish quiz' if i==43 else 'Next question →',exact=True).click()
            assert len(studio.dispatch('aula_ler',{})['completed'])==44
            page.get_by_role('button', name='Close Academy').click()
            print('APROVADO: 44 perguntas EN, alternativas, feedback, pontuação e progresso persistido.')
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
