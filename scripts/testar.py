"""Run source regression suite; no real customer data or external calls."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];base=root/'PROGRAMA_V1';os.chdir(base)
sys.path.insert(0,str(base));import studio_server as s
with tempfile.TemporaryDirectory() as d:
 s.ROOT=Path(d);p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(base/'testes/bella_massa.txt').read_text(encoding='utf8')})});f=Path(d)/'fixture.json';f.write_text(json.dumps(p['chat']),encoding='utf8')
 for n in ['studio_v3','studio_v4','studio_v6','studio_v7','studio_v8','studio_v9','studio_v10','studio_v11','studio_v12','studio_v13','studio_v14','studio_v15','studio_v16','studio_v17','studio_v18','studio_v19','studio_v20','test_automacoes_v1211','test_imports_v1215','test_deployment_v1218','test_homologacao_v1221','test_language','test_cain24']:
  print('\n--- '+n+' ---',flush=True);subprocess.run([sys.executable,'testes/'+n+'.py'],check=True)
 for n,args in [('regressao',[str(f)]),('intelligence_v7',[]),('automacoes_v1211',[]),('intercambio_v1212',[]),('dialogue_v1213',[]),('channels_v1214',[]),('imports_v1215',[]),('api_v1216',[]),('webdelivery_v1217',[]),('deployment_v1218',[]),('business_v1219',[]),('practice_v1220',[]),('homologacao_v1221',[]),('language',[]),('quiz_en',[]),('course_en',[]),('guide_en',[])]:subprocess.run(['node','testes/'+n+'.js',*args],check=True)
 for p in sorted(base.rglob('*.js')):subprocess.run(['node','--check',str(p)],check=True)
print('Suítes e sintaxe JavaScript concluídas.')
