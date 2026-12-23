import os,json,pathlib,socket,subprocess,sys,time,urllib.request
from playwright.sync_api import sync_playwright
if '--allow-create-new-inactive' not in sys.argv:raise SystemExit('Esta prova cria um novo rascunho inativo real. Use --allow-create-new-inactive somente com autorização explícita.')
root=pathlib.Path(__file__).resolve().parent;source=root/'ccs'/'PROGRAMA_V1'
proof=root/'proof';proof.mkdir(exist_ok=True)
with socket.socket() as probe:probe.bind(('127.0.0.1',8766))
env=os.environ.copy();env.update(CRIA_CHAT_DATA=str(root/'isolated-ccs-data'),PYTHONDONTWRITEBYTECODE='1',CCS_ENABLE_WEATHER_DOCKER='1',CCS_NEW_API_SOURCE=str(root/'new_api_server.py'))
ccs=subprocess.Popen([sys.executable,'-B',str(source/'studio_server.py'),'--port','8766'],cwd=str(root),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
checks=[]
try:
 for _ in range(40):
  if ccs.poll() is not None:raise RuntimeError('CCS candidate stopped')
  try:urllib.request.urlopen('http://127.0.0.1:8766/',timeout=.3).close();break
  except Exception:time.sleep(.2)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True,args=['--disable-gpu','--no-first-run'])
  context=browser.new_context(viewport={'width':1440,'height':900})
  context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('http://127.0.0.1:8766/','data:','blob:')) else r.abort())
  page=context.new_page();errors=[];calls=[];dialogs=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('request',lambda r:calls.append(r.url) if 'v21_weather_docker' in r.url else None)
  page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
  page.goto('http://127.0.0.1:8766/');page.get_by_text('Automações',exact=True).first.click()
  button=page.get_by_role('button',name='Gerar e importar Clima pelo New API / Docker')
  button.wait_for();button.scroll_into_view_if_needed()
  page.screenshot(path=str(proof/'03-corredor-antes.png'),full_page=True)
  button.click();assert not calls;checks.append('no API call without checkbox')
  consent=page.get_by_text('Autorizo criar um novo rascunho inativo no n8n Docker dedicado, usando a API local da sessão.',exact=True);consent.click()
  with page.expect_response(lambda r:r.url.endswith('/api/v21_weather_docker'),timeout=150000) as response:button.click()
  r=response.value;receipt=r.json()
  (proof/'docker-ui-response.json').write_text(json.dumps({'http_status':r.status,'receipt':receipt},ensure_ascii=False,indent=2),encoding='utf-8')
  assert r.status==200,receipt
  assert receipt['active'] is False and receipt['same_nodes'] and receipt['same_connections'] and receipt['previous_ids_preserved'] and receipt['credentials']==0,receipt
  checks.append('actual New API and Docker CLI import + verified readback')
  page.get_by_text('Abrir novo rascunho no n8n',exact=True).wait_for(timeout=10000);checks.append('actual receipt and local link rendered')
  assert len(calls)==1 and len(dialogs)==1;checks.append('one explicit import, one confirmation')
  assert not errors;checks.append('no browser exceptions')
  page.screenshot(path=str(proof/'04-corredor-recibo-real.png'),full_page=True)
  report={'checks':checks,'passed':len(checks),'receipt':receipt,'scope':'Actual CCS browser action, New API loopback job, fixed Docker CLI and readback; no Telegram/OpenWeather execution'}
  (proof/'docker-ui-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
  print(json.dumps(report,ensure_ascii=False));browser.close()
finally:ccs.terminate();ccs.wait(timeout=8)

