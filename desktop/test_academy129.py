"""Actual academy UI and real HTTP API through a local test bridge."""
import json,os,tempfile,sys,threading,urllib.request,re
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from academy_browser import launch_options, capture_directory
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'PROGRAMA_V1'));import studio_server as s
with tempfile.TemporaryDirectory() as temp:
 captures=capture_directory(temp)
 s.ROOT=Path(temp);http=ThreadingHTTPServer(('127.0.0.1',0),s.Handler);threading.Thread(target=http.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{http.server_port}'
 try:
  with sync_playwright() as pl:
   b=pl.chromium.launch(**launch_options(pl.chromium));page=b.new_page(viewport={'width':1280,'height':900});page.set_default_timeout(7000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   token=re.search('name="studio-token" content="([^"]+)"',urllib.request.urlopen(url).read().decode()).group(1)
   def call(a,v):return json.load(urllib.request.urlopen(urllib.request.Request(url+'/api/'+a,data=json.dumps(v).encode(),headers={'Content-Type':'application/json','X-Studio-Token':token}),timeout=10))
   page.expose_function('realAcademy',call);page.set_content('<html lang="pt-BR"><body><button id="open">Academia</button></body></html>');page.add_style_tag(path=str(r/'PROGRAMA_V1/studio/style.css'));page.add_script_tag(path=str(r/'PROGRAMA_V1/studio/tutorial.js'))
   page.evaluate("()=>{window.opts={load:()=>realAcademy('aula_ler',{}),save:p=>realAcademy('aula_salvar',p),go:i=>window.tool=i};document.querySelector('#open').onclick=()=>CriaAula.open(opts)}")
   assert page.evaluate('CriaAula.lessons.length')==44 and page.evaluate('CriaAula.course.length')==36 and page.evaluate('CriaAula.guide.length')==21 and page.evaluate('CriaAula.deck.length')==11
   page.locator('#open').click();page.get_by_role('button',name='Começar formação').wait_for();page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_HOME_V12_9.png'));page.get_by_role('button',name='Começar formação').click()
   for i in range(36):
    assert page.locator('.academy-course-step').count()==4
    if i==8:
     assert '40 h' in page.locator('.academy-metrics').inner_text();assert '950,00' in page.locator('.academy-metrics').inner_text();page.locator('.academy-roi-inputs input').nth(4).fill('1500');assert 'Sem retorno positivo' in page.locator('.academy-metrics').inner_text();page.locator('.academy-roi-inputs input').nth(4).fill('450');page.locator('.academy').evaluate('(e)=>e.scrollTop=0');page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_RETORNO_V12_9.png'))
    if i==9:
     page.get_by_role('button',name='Antes',exact=True).click();assert 'Aguarde informações' in page.locator('.academy-lab').inner_text();page.get_by_role('button',name='Depois',exact=True).click();assert '24 meses' in page.locator('.academy-lab').inner_text()
    if i==13:assert page.get_by_label('Roteiro editável').input_value().startswith('Olá!')
    page.get_by_role('button',name='Concluir aula · +50 XP',exact=True).click();page.get_by_role('button',name='✓ Aula concluída',exact=True).wait_for();page.get_by_role('button',name='Finalizar percurso' if i==35 else 'Próximo →',exact=True).click()
   assert len(call('aula_ler',{})['course']['completed'])==36
   page.get_by_role('button',name='Começar formação').click();assert 'AULA 36' in page.locator('.academy-course-hero').inner_text();assert page.get_by_role('button',name='✓ Aula concluída').is_disabled();page.get_by_role('button',name='Escolher percurso').click()
   page.get_by_role('button',name='Apresentar ao cliente').click();page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_APRESENTACAO_V12_9.png'))
   for i in range(10):page.get_by_role('button',name='Próximo →',exact=True).click()
   assert 'Acompanhe resultados' in page.locator('.academy-course-hero').inner_text();page.get_by_role('button',name='Finalizar percurso').click();assert len(call('aula_ler',{})['course']['completed'])==36
   page.get_by_role('button',name='Iniciar quiz').click()
   for i in range(44):
    correct=page.evaluate('(i)=>CriaAula.lessons[i][4]',i);assert page.locator('.academy-option').count()==4
    if i==8:
     page.locator('.academy-option').nth((correct+1)%4).click();page.get_by_role('button',name='Responder',exact=True).click();assert 'Ainda não' in page.locator('.academy-feedback').inner_text()
    page.locator('.academy-option').nth(correct).click();page.get_by_role('button',name='Responder',exact=True).click();page.get_by_text('✓ Resposta correta!',exact=False).wait_for()
    if i==8:page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_QUIZ_V12_9.png'))
    page.get_by_role('button',name='Concluir quiz' if i==43 else 'Próxima pergunta').click()
   assert len(call('aula_ler',{})['completed'])==44
   page.get_by_role('button',name='Iniciar tutorial').click()
   for i in range(21):
    page.locator('.academy-demo button').click();page.locator('.academy-feedback.correct').wait_for()
    if i==1:page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_GUIA_V12_9.png'))
    page.get_by_role('button',name='Concluir tutorial' if i==20 else 'Próxima ferramenta').click()
   assert len(call('aula_ler',{})['guide']['completed'])==21 and call('meta',{})['clientes']==[]
   page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Começar formação').click();assert page.locator('.academy').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1');page.wait_for_timeout(330);page.screenshot(path=str(captures/'ACADEMIA_MOBILE_V12_9.png'));page.get_by_role('button',name='Fechar academia').click();page.locator('#open').click();page.get_by_role('button',name='Começar formação').click();assert 'AULA 36' in page.locator('.academy-course-hero').inner_text();assert not errors,errors
   print('Chromium + servidor real via ponte: 36 aulas, 11 slides, 44 quizzes, 21 práticas, cálculo, comparação de chat, roteiro, retorno após fechar, XP sem duplicação, largura 390px e zero clientes reais criados: OK');b.close()
 finally:http.shutdown();http.server_close()
