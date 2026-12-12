"""Teste real em Chromium. Requer Playwright e Chromium local."""
import os,sys,tempfile,subprocess,time,urllib.request,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
 env=dict(os.environ,CRIA_CHAT_DATA=td);port=18765;url=f'http://127.0.0.1:{port}'
 server=subprocess.Popen([sys.executable,str(base/'studio_server.py'),'--port',str(port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(50):
   try:urllib.request.urlopen(url,timeout=.2);break
   except OSError:time.sleep(.1)
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox']);p=browser.new_page(viewport={'width':1440,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);p.get_by_role('button',name='Novo cliente',exact=True).click();p.locator('#panel input').first.fill('bella');p.locator('#panel textarea').fill((base/'testes/bella_massa.txt').read_text());p.get_by_role('button',name='Analisar texto').click();p.get_by_role('button',name='Confirmar e salvar').click();p.get_by_role('heading',name='Fluxo',exact=True).wait_for();p.get_by_role('button',name='Simular',exact=True).click();p.locator('#panel input').fill('horario');p.get_by_role('button',name='Enviar',exact=True).click();assert p.locator('.msg').count()>=3;p.get_by_role('button',name='Provas',exact=True).click();p.get_by_role('button',name='Executar provas reais').click();p.get_by_text('Salvo. Revisão 2',exact=True).wait_for();p.get_by_role('button',name='Exportar',exact=True).click();p.locator('#panel input').last.fill('Pizzaria Bella Massa');p.get_by_role('button',name='Gerar pacotes de teste').click();p.get_by_role('heading',name='Pacote pronto').wait_for();assert 'site' in p.locator('#panel pre').inner_text();assert not errors,errors;p.get_by_role('button',name='Simular',exact=True).click();p.screenshot(path=str(base.parent/'PREVIA_V3.png'));browser.close();print('Chromium: cadastro, conferência, simulação, provas, exportação site; sem exceções JS observadas.')
 finally:server.terminate();server.wait(timeout=10)
