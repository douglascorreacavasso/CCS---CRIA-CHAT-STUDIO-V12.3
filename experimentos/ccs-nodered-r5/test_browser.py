"""R5: actual Windows Edge UI to real CCS/New API and Node-RED.
All projects, profiles, token and GET destination are local temporary fixtures.
Never invoke a production connector or publish an active flow.
"""
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / 'PROGRAMA_V1'))
OUT = Path(os.environ.get('CCS_PROOF_DIR', str(H / 'proof'))).resolve()
OUT.mkdir(parents=True, exist_ok=True)

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

def checked(name, condition):
    assert condition, name
    checks.append(name)
    print('UI PASS:', name, flush=True)

checks = []

def run():
    with tempfile.TemporaryDirectory(prefix='ccs-r5-synthetic-') as directory:
        data = Path(directory)
        fixture = json.loads((ROOT / 'experimentos/ccs-nodered-r2/catalogo-webhook.json').read_text('utf-8'))
        p = copy.deepcopy(fixture)
        c = p['chat']
        c['id'] = 'get-r3'; c['nome'] = 'GET synthetic lab'
        c['flow_v10'] = {'start':'menu','nodes':[{'id':'menu','type':'menu','text':'Menu','options':[{'label':'status','target':'api'},{'label':'pedido hoje','target':'api'},{'label':'ajuda','target':'help'}]},{'id':'api','type':'end','text':'Resultado: {value}','options':[]},{'id':'help','type':'end','text':'Digite status ou pedido hoje.','options':[]}]}
        source = 'https://example.com/api/status'
        c['n8n_v32'] = {'version':1,'channel':'webhook','fallback':'help','actions':{'api':{'kind':'get_json','method':'GET','url':source,'param':'q','field':'item.status','error':'Sem disponibilidade.'}}}
        project = data / 'get-r3.json'; write_json(project, p)
        original = project.read_bytes()
        other = copy.deepcopy(fixture)
        other['chat']['id'] = 'aaa-reply'; other['chat']['nome'] = 'FAQ sintético'
        other['chat']['flow_v10'] = {'start':'menu','nodes':[{'id':'menu','type':'menu','text':'Menu','options':[{'label':'Olá','target':'hello'},{'label':'sair','target':'bye'}]},{'id':'hello','type':'end','text':'Oi!','options':[]},{'id':'bye','type':'end','text':'Até logo!','options':[]}]}
        other['chat']['n8n_v32'] = {'version':1,'channel':'webhook','fallback':'hello','actions':{}}
        second = data / 'aaa-reply.json'; write_json(second, other); second_original = second.read_bytes()
        rows = [{'alias':'alpha','project_id':'get-r3','source':source}, {'alias':'beta','project_id':'get-r3','source':source}, {'alias':'other','project_id':'different','source':source}, {'alias':'wrongsource','project_id':'get-r3','source':'https://example.com/other'}]
        registry = data / 'profiles.cfg'; write_json(registry, {'version':1,'profiles':rows}); registry_original = registry.read_bytes()
        os.environ.update(CRIA_CHAT_DATA=str(data), CCS_NODERED_API_PROFILES_FILE=str(registry))
        import studio_server as S
        srv = ThreadingHTTPServer(('127.0.0.1', 0), S.Handler)
        thread = threading.Thread(target=srv.serve_forever, daemon=True); thread.start()
        base = 'http://127.0.0.1:' + str(srv.server_port)
        prefix = '/api/v32_project_nodered_get_'
        seen = []; outside = []; errors = []; tamper = [False]
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='msedge', headless=True, args=['--disable-background-networking','--no-proxy-server'])
                version = browser.version
                ctx = browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True, service_workers='block')
                def access(route):
                    q = route.request
                    if not q.url.startswith(base + '/'):
                        outside.append(q.url.split('?',1)[0])
                        route.abort(); return
                    if '/api/' in q.url:
                        action = q.url.split('/api/',1)[1]
                        seen.append(action)
                        if not (action in ('meta','ui_language_get','abrir','v32_project_nodered_get_list','v32_project_nodered_get_preview','v32_project_nodered_get_export','v32_project_nodered_preview','v32_project_nodered_export') or action.startswith(('v14_','v13_','v17_','v12_'))):
                            route.abort(); return
                        # Only allow passive screen intake reads; no data mutation or deployment.
                        if action.startswith(('v14_','v13_','v17_','v12_')):
                            route.abort(); return
                        if tamper[0] and action == 'v32_project_nodered_get_export':
                            tamper[0] = False
                            body = dict(q.post_data_json); body['selection_digest'] = '0'*64
                            route.continue_(post_data=json.dumps(body)); return
                    route.continue_()
                ctx.route('**/*', access)
                page = ctx.new_page(); page.set_default_timeout(30000)
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(base+'/')
                def desk(name):
                    page.locator('article').filter(has=page.get_by_text(name, exact=True)).get_by_role('button',name='Abrir',exact=True).click()
                    page.get_by_role('button',name='Mesas do projeto · Chat e integração n8n',exact=True).click()
                    box = page.locator('#nodeRedGetR4'); expect(box).to_be_visible()
                    return box
                box = desk('GET synthetic lab')
                load = box.get_by_role('button', name='Carregar aliases GET autorizados', exact=True)
                review = box.get_by_role('button', name='Validar prévia GET', exact=True)
                prepare = box.get_by_role('button', name='Preparar GET Node-RED desativado', exact=True)
                dl = box.get_by_role('button', name='Baixar fluxo GET importável', exact=True)
                sel = box.get_by_label('Alias da API GET', exact=True)
                consent = box.get_by_role('checkbox')
                info = box.locator('pre')
                def click_response(button, endpoint):
                    with page.expect_response(lambda r: r.url == base + prefix + endpoint) as response:
                        button.click()
                    response = response.value; body = response.json()
                    return response.status, body
                def preview(alias):
                    sel.select_option(alias)
                    status, body = click_response(review, 'preview')
                    assert status == 200, body
                    expect(info).to_contain_text(body['selection_digest'])
                    return body
                def load_ok():
                    status, body = click_response(load, 'list')
                    assert status == 200, body
                    expect(info).to_contain_text('Escolha um alias autorizado.')
                    return body
                checked('initial controls disabled', review.is_disabled() and prepare.is_disabled() and dl.is_disabled())
                loaded = load_ok()
                checked('project/source exact filtering', [r['alias'] for r in loaded['profiles']] == ['alpha','beta'] and sel.locator('option').count()==3 and sel.input_value()=='')
                b = preview('beta')
                checked('preview metadata, no flow', b['operation']=='ccs.nodered.prepare_get_draft' and not 'flow' in b and len(b['selection_digest'])==64 and prepare.is_disabled())
                consent.check()
                checked('explicit confirmation enables prepare', prepare.is_enabled())
                sel.select_option('alpha')
                checked('alias change clears preview and confirmation', prepare.is_disabled() and dl.is_disabled() and not consent.is_checked())
                a = preview('alpha')
                checked('new alias distinct digest', a['selection_digest'] != b['selection_digest'])
                box.screenshot(path=str(OUT/'01-preview.png'))
                consent.check(); tamper[0] = True
                status, body = click_response(prepare,'export')
                expect(info).to_contain_text('recusou')
                checked('server rejects altered digest through real browser', status==400 and dl.is_disabled() and not consent.is_checked())
                a = preview('alpha'); consent.check()
                write_json(registry, {'version':1,'profiles':rows[1:]})
                status, body = click_response(prepare,'export')
                expect(info).to_contain_text('Alias autorizado')
                checked('registry removal after preview rejects export', status==400 and dl.is_disabled())
                registry.write_bytes(registry_original)
                write_json(registry, {'version':1,'profiles':rows+[rows[0]]})
                status, body = click_response(load,'list')
                expect(info).to_contain_text('Cadastro local de aliases inválido')
                checked('duplicate alias registry rejects list', status==400 and review.is_disabled())
                registry.write_bytes(registry_original); load_ok()
                a = preview('alpha'); consent.check()
                newer = copy.deepcopy(p); newer['rev'] += 1; write_json(project,newer)
                status, body = click_response(prepare,'export')
                expect(info).to_contain_text('Revisão desatualizada')
                checked('server revision change after preview rejects export', status==400 and dl.is_disabled())
                project.write_bytes(original)
                a = preview('alpha'); consent.check()
                status, pack = click_response(prepare,'export')
                expect(info).to_contain_text('Pacote GET local, desativado.')
                expect(dl).to_be_enabled()
                checked('correct receipt confirms local inactive package', status==200 and pack['disabled'] is True and pack['deployment']=='not_sent' and pack['selection_digest']==a['selection_digest'])
                box.screenshot(path=str(OUT/'02-export.png'))
                with page.expect_download() as event:
                    dl.click()
                artifact = OUT / 'download-browser.json'
                event.value.save_as(str(artifact))
                flow = json.loads(artifact.read_text('utf-8'))
                canonical = json.dumps(flow, sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
                exact = json.loads((ROOT/'experimentos/ccs-nodered-r4/generated-flow.json').read_text('utf-8'))
                checked('actual downloaded JSON matches receipt and frozen candidate', flow==pack['flow']==exact and hashlib.sha256(canonical).hexdigest()==pack['flow_digest'] and len(flow)==11 and flow[0]['disabled'] is True and sum(n['type']=='http request' for n in flow)==1)
                sel.select_option('beta')
                checked('download revoked on alias change', dl.is_disabled() and not consent.is_checked())
                # Open another real project via normal home entry. R4 must deny reply-only.
                page.reload()
                box2 = desk('FAQ sintético')
                with page.expect_response(lambda r: r.url==base+prefix+'list') as event:
                    box2.get_by_role('button',name='Carregar aliases GET autorizados',exact=True).click()
                expect(box2.locator('pre')).to_contain_text('exatamente uma consulta')
                checked('reply-only project rejects GET selector', event.value.status==400)
                r2 = page.locator('#nodeRedTargetR2'); expect(r2).to_be_visible()
                checked('separate R2 and native n8n controls preserved', r2.is_visible() and page.locator('#n8nTargetPickerR2').is_visible())
                checked('no external browser requests, no connector action, no page errors', not outside and not errors and all(x in ('meta','ui_language_get','abrir','v32_project_nodered_get_list','v32_project_nodered_get_preview','v32_project_nodered_get_export') for x in seen))
                checked('synthetic projects, registry byte-identical', project.read_bytes()==original and second.read_bytes()==second_original and registry.read_bytes()==registry_original)
                ctx.close(); browser.close()
                report = {'result':'PASS','browser':'Microsoft Edge Chromium','version':version,'checks':checks,'count':len(checks),'browser_api_calls':seen,'outside':outside,'page_errors':errors,'node_count':len(flow),'download_sha256':hashlib.sha256(artifact.read_bytes()).hexdigest(),'flow_digest':pack['flow_digest']}
                write_json(OUT/'browser-report.json', report)
                print('BROWSER_REPORT '+json.dumps(report,ensure_ascii=True),flush=True)
        finally:
            srv.shutdown(); srv.server_close(); thread.join()
if __name__ == '__main__': run()
