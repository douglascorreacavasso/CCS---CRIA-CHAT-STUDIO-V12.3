"""Browser test of actual academy JS/CSS, injected without local HTTP navigation."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]; studio=root/'PROGRAMA_V1/studio'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':1120,'height':860}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content('<html lang="pt-BR"><body><button id="open">Academia</button></body></html>')
    page.add_style_tag(path=str(studio/'style.css'));page.add_script_tag(path=str(studio/'tutorial.js'))
    page.evaluate('''()=>{window.saved={index:0,completed:[]};window.demoOpts={load:async()=>window.saved,save:async p=>{window.saved=JSON.parse(JSON.stringify(p))},go:i=>window.lastTool=i};document.querySelector('#open').onclick=()=>CriaAula.open(demoOpts)}''')
    page.locator('#open').click();page.get_by_role('button',name='Iniciar quiz').click();assert page.locator('.academy-option').count()==4
    assert page.get_by_role('button',name='Responder',exact=True).is_disabled()
    page.locator('.academy-option').nth(1).click();page.get_by_role('button',name='Responder',exact=True).click();assert 'Ainda não' in page.locator('.academy-feedback').inner_text()
    assert page.get_by_role('button',name='Próxima pergunta').is_disabled()
    page.locator('.academy-option').nth(0).click();page.get_by_role('button',name='Responder',exact=True).click();page.get_by_text('✓ Resposta correta!',exact=False).wait_for();assert page.evaluate('saved.completed')==[0]
    page.wait_for_timeout(400);page.locator('.academy').evaluate('(e)=>e.scrollTop=0');page.screenshot(path=str(root/'documentos/capturas/historico/ACADEMIA_QUIZ.png'))
    page.get_by_role('button',name='Próxima pergunta').click();assert 'PERGUNTA 2' in page.locator('.academy-card').inner_text()
    page.get_by_role('button',name='Anterior').click();page.locator('.academy-option').nth(0).click();page.get_by_role('button',name='Responder',exact=True).click();page.get_by_text('✓ Resposta correta!',exact=False).wait_for();assert page.evaluate('saved.completed')==[0]
    page.get_by_role('button',name='Escolher percurso').click();page.get_by_role('button',name='Iniciar tutorial').click();page.get_by_role('button',name='Novo cliente',exact=True).click();page.get_by_role('button',name='Próxima ferramenta').click();assert page.locator('.academy-demo input').count()>0
    page.wait_for_timeout(400);page.locator('.academy').evaluate('(e)=>e.scrollTop=0');page.screenshot(path=str(root/'documentos/capturas/historico/ACADEMIA_GUIA.png'))
    page.get_by_role('button',name='Analisar todos os dados',exact=True).click();page.get_by_text('Dados extraídos:',exact=False).wait_for();page.get_by_role('button',name='Próxima ferramenta').click();assert 'Revisão de informações' in page.locator('.academy-card').inner_text()
    page.get_by_role('button',name='Ver esta ferramenta no programa real').click();assert page.evaluate('lastTool')==2
    page.locator('#open').click();page.get_by_role('button',name='Iniciar tutorial').click();assert 'Revisão de informações' in page.locator('.academy-card').inner_text()
    # Walk every example with its default values, verifying all steps render and award once.
    for i in range(2,21):
        page.locator('.academy-demo button').click();assert page.locator('.academy-feedback.correct').count()==1,(i,page.locator('.academy-feedback').inner_text());page.get_by_role('button',name='Próxima ferramenta' if i<20 else 'Concluir tutorial').click()
    assert '21/21 etapas guiadas' in page.locator('.academy-xp').inner_text()
    page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Iniciar quiz').click();assert page.locator('.academy-option').count()==4;assert page.locator('.academy').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1');page.wait_for_timeout(400);page.locator('.academy').evaluate('(e)=>e.scrollTop=0');page.screenshot(path=str(root/'documentos/capturas/historico/ACADEMIA_CELULAR.png'))
    assert not errors,errors
    print('Chromium: quatro alternativas, seleção e resposta separadas, erro/acerto, avanço, retorno, XP sem duplicação, 21 práticas, retomada, abertura de ferramenta e layout estreito: OK')
    b.close()
