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
            print('APROVADO: 44 perguntas EN, alternativas, feedback, pontuação e progresso persistido.')
            page.get_by_role('button', name='Start course', exact=True).click()
            for i in range(36):
                expected = page.evaluate('(i)=>CCSCourseEnglish.lesson(CriaAula.course[i],i,CCSQuizEnglish.lesson(CriaAula.lessons[i+8]))', i)
                expect(page.locator('.academy-course-hero h2')).to_have_text(expected['title'])
                expect(page.locator('.academy-course-hero p')).to_have_text(expected['intro'])
                expect(page.locator('.academy-course-step p')).to_have_text(expected['steps'])
                if i==8:
                    expect(page.locator('.academy-metrics')).to_contain_text('40 h')
                    page.locator('.academy-roi-inputs input').nth(4).fill('1500')
                    expect(page.locator('.academy-metrics')).to_contain_text('No positive return')
                    page.locator('.academy-roi-inputs input').nth(4).fill('450')
                if i==9:
                    page.get_by_role('button', name='Before',exact=True).click()
                    expect(page.locator('.academy-lab')).to_contain_text('Wait for information.')
                    page.get_by_role('button', name='After',exact=True).click()
                    expect(page.locator('.academy-lab')).to_contain_text('24-month warranty')
                if i==13:
                    assert page.get_by_label('Editable script').input_value().startswith('Hello!')
                page.get_by_role('button',name='Complete lesson · +50 XP',exact=True).click()
                expect(page.get_by_role('button',name='✓ Lesson completed',exact=True)).to_be_disabled()
                page.get_by_role('button',name='Finish learning path' if i==35 else 'Next →',exact=True).click()
            assert len(studio.dispatch('aula_ler',{})['course']['completed'])==36
            page.get_by_role('button',name='Present to the customer',exact=True).click()
            for i in range(11):
                title=page.evaluate('(i)=>{const n=CriaAula.deck[i];return CCSCourseEnglish.lesson(CriaAula.course[n],n,CCSQuizEnglish.lesson(CriaAula.lessons[n+8])).title}',i)
                expect(page.locator('.academy-course-hero h2')).to_have_text(title)
                page.get_by_role('button',name='Finish learning path' if i==10 else 'Next →',exact=True).click()
            page.get_by_role('button',name='Start tutorial',exact=True).click()
            for i in range(21):
                expected=page.evaluate('(i)=>CCSGuideEnglish.step(CriaAula.guide[i],i)',i)
                expect(page.locator('.academy-card h2')).to_have_text(expected[1])
                expect(page.locator('.academy-instruction')).to_have_text('Your task: '+expected[3])
                page.locator('.academy-demo button').click()
                expect(page.locator('.academy-feedback.correct')).to_be_visible()
                page.get_by_role('button',name='Finish tutorial' if i==20 else 'Next tool →',exact=True).click()
            assert len(studio.dispatch('aula_ler',{})['guide']['completed'])==21
            assert len(studio.dispatch('aula_ler',{})['completed'])==44
            page.get_by_role('button',name='Close Academy').click()
            print('APROVADO: 36 aulas EN, 11 slides, 21 exercícios guiados, calculadora, demonstração e roteiro; progresso preservado.')
            page.get_by_role('button',name='Automations',exact=True).click()
            page.get_by_role('button',name='Generate and validate destinations',exact=True).click()
            expect(page.get_by_role('button',name='Download workflow-ccs-weather.json',exact=True)).to_be_visible()
            expect(page.locator('#status')).to_contain_text('No platform activated.')
            assert page.locator('#panel pre').first.evaluate('(e)=>JSON.parse(e.textContent).active') is False
            page.get_by_role('button',name='Portable flow lab',exact=True).click()
            page.get_by_role('button',name='Validate structure',exact=True).click()
            expect(page.locator('#panel pre').last).to_contain_text('valid nodes:')
            page.get_by_role('button',name='Start / restart simulation',exact=True).click()
            expect(page.locator('#panel pre').last).to_contain_text('State:')
            print('APROVADO: geração de automação meteorológica inativa e diálogo portátil EN.')
            page.get_by_role('button',name='Advanced importers',exact=True).click()
            expect(page.get_by_role('heading',name='Advanced importers and compatibility')).to_be_visible()
            page.get_by_role('button',name='Load fictitious example',exact=True).click()
            page.get_by_role('button',name='Analyze structure without execution',exact=True).click()
            expect(page.locator('#panel pre').first).to_contain_text('activepieces')
            page.get_by_role('button',name='Delivery for websites and apps',exact=True).click()
            expect(page.get_by_role('heading',name='Delivery for websites and apps')).to_be_visible()
            page.get_by_role('button',name='Validate and view files',exact=True).click()
            expect(page.locator('#panel pre').first).to_contain_text('Files: ')
            page.get_by_role('button',name='Deployment and licenses',exact=True).click()
            expect(page.get_by_role('heading',name='Deployment, diagnostics and licensing')).to_be_visible()
            page.get_by_label('Reviewed version/edition').fill('test-version')
            page.get_by_role('button',name='Generate review record',exact=True).click()
            expect(page.locator('#panel pre').last).to_contain_text('"redistributionAuthorizedByCCS": false')
            print('APROVADO: importação, entrega web e revisão de licenças EN (sem instalação externa).')
            page.get_by_role('button',name='API and webhook editor',exact=True).click()
            page.get_by_role('button',name='Inventory contract',exact=True).click()
            page.get_by_label('Operation',exact=True).select_option(label='GET /produtos/{id}')
            page.get_by_role('button',name='Create operation plan',exact=True).click()
            page.get_by_role('button',name='Simulate request and response',exact=True).click()
            expect(page.locator('#panel pre').last).to_contain_text('"request"')
            page.get_by_role('button',name='Multichannel lab',exact=True).click()
            page.get_by_role('button',name='Initialize / reset sessions',exact=True).click()
            expect(page.locator('#panel pre').last).to_have_text('Sessions reset.')
            page.get_by_role('button',name='Process simulated event',exact=True).click()
            expect(page.locator('#panel pre').last).to_contain_text('"stats"')
            page.get_by_role('button',name='Interchange, channels and licenses',exact=True).click()
            page.get_by_label('Paste exported JSON or choose a file').fill('[{"id":"demo","type":"tab","label":"Example"}]')
            page.get_by_role('button',name='Analyze without execution',exact=True).click()
            expect(page.locator('#panel pre').first).to_contain_text('"formato": "nodered"')
            page.get_by_role('button',name='Business workshop',exact=True).click()
            page.get_by_role('button',name='Calculate estimated revenue and balance',exact=True).click()
            expect(page.locator('#panel pre').nth(1)).to_contain_text('Monthly balance:')
            page.get_by_role('button',name='Practical academy',exact=True).click()
            expect(page.get_by_role('heading',name='Store: catalog and returns',exact=True)).to_be_visible()
            expect(page.get_by_text('Use only the fictitious data below.',exact=True)).to_be_visible()
            page.get_by_role('button',name='Evaluate solution',exact=True).click()
            expect(page.locator('#panel')).to_contain_text('Structure and absence of possible secrets')
            expect(page.get_by_text('Progress saved in this browser.',exact=True)).to_be_visible()
            expect(page.locator('#panel')).to_contain_text('criteria ·')
            page.get_by_role('button',name='Home',exact=True).click()
            expect(page.get_by_role('heading',name='Creation methods',exact=True)).to_be_visible()
            page.get_by_role('button',name='From scratch — registration and extraction',exact=True).click()
            expect(page.get_by_label('Customer text (paste or type)',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Analyze all data',exact=True)).to_be_visible()
            page.get_by_role('button',name='Construction V10',exact=True).click()
            expect(page.locator('#panel')).to_contain_text('Open or create a customer on the Home page.')
            page.get_by_role('button',name='V12 Center',exact=True).click()
            expect(page.get_by_role('heading',name='Full local backup',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Save baseline and calculate',exact=True)).to_be_visible()
            page.get_by_role('button',name='Settings',exact=True).click()
            print('APROVADO: APIs, canais, intercâmbio, estimativa comercial e avaliação prática EN, sem rede externa.')
            page.get_by_label('Interface language').select_option('pt-BR')
            page.get_by_role('button', name='Save language').click()
            page.get_by_role('heading', name='Configurações', exact=True).wait_for()
            assert page.locator('html').get_attribute('lang')=='pt-BR'
            assert not errors, errors
            assert studio.dispatch('meta',{})['clientes']==[]
            # Isolated fictitious project: verify translated review and flow controls
            # without applying any edit or translating the customer's actual data.
            fixture=(ROOT/'PROGRAMA_V1/testes/bella_massa.txt').read_text(encoding='utf-8')
            client=studio.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':studio.dispatch('analisar',{'texto':fixture})})
            studio.dispatch('ui_language_save',{'language':'en'})
            page.reload()
            page.get_by_role('button',name='Open',exact=True).click()
            page.get_by_role('button',name='Review current registration',exact=True).click()
            expect(page.get_by_role('heading',name='Review extracted data',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Add Products and services',exact=True)).to_be_visible()
            page.get_by_role('button',name='Add Products and services',exact=True).click()
            expect(page.get_by_role('dialog').get_by_label('Price (BRL)',exact=True)).to_be_visible()
            page.get_by_role('dialog').get_by_role('button',name='Close',exact=True).click()
            page.get_by_role('button',name='Flow',exact=True).click()
            expect(page.get_by_role('heading',name='Visual diagram',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Save flow',exact=True)).to_be_visible()
            page.get_by_role('button',name='Simulate',exact=True).click()
            expect(page.get_by_role('heading',name='Record chat demonstration',exact=True)).to_be_visible()
            page.get_by_role('button',name='Training',exact=True).click()
            expect(page.get_by_role('heading',name='Batch training and business knowledge',exact=True)).to_be_visible()
            page.get_by_role('button',name='History',exact=True).click()
            expect(page.locator('#panel')).to_contain_text('Up to 50 configuration revisions per customer.')
            page.get_by_role('button',name='Production V8',exact=True).click()
            expect(page.get_by_role('heading',name='V8 · Test suite and evolution',exact=True)).to_be_visible()
            assert studio.dispatch('abrir',{'id':'bella'})['chat']==client['chat']
            assert not errors, errors
            print('APROVADO: conferência detalhada, diagrama, simulação e treino EN; dados originais do cliente fictício preservados.')
            browser.close()
            print('APROVADO: idioma da interface, seleção, persistência após reload e retorno PT-BR.')
    finally:
        server.shutdown()
        server.server_close()
