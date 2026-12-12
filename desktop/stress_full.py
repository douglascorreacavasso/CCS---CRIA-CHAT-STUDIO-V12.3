import sys,tempfile,json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'PROGRAMA_V1'))
import studio_server as s, studio_feedback as f
with tempfile.TemporaryDirectory() as tmp:
 s.ROOT=Path(tmp);p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(s.BASE/'testes/bella_massa.txt').read_text(encoding='utf8')})})
 result=f.execute(s,p['chat'],list(range(10000)));bad=collections.Counter(t['reason'] for c in result['results'] for t in c['turns'] if not t['ok'])
 out={k:result[k] for k in ('total','passed','review')};out['failed']=out['total']-out['passed'];out['failure_turns']=dict(bad);out['turns']=sum(len(c['turns']) for c in result['results']);out['examples']=[c for c in result['results'] if not c['ok']][:10];out['scope']='Pizzaria Bella Massa: matriz sintética. Cenários de outros segmentos são estresse, não validação de conteúdo real.'
 (root/'documentos/evidencias/BANCADA_10000_V12_3.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in out.items() if k!='examples'},ensure_ascii=False))
