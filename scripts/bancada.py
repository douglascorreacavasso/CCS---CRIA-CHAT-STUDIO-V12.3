"""Bancadas sintéticas reproduzíveis. Partições são processos, não agentes de IA."""
import sys,tempfile,subprocess,json,concurrent.futures,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];base=root/'PROGRAMA_V1';sys.path.insert(0,str(base));import studio_server as s

def run(f,count,offset):
 r=subprocess.run(['node',str(base/'testes/bancada_final.js'),str(f),str(count),str(offset)],capture_output=True,text=True,encoding='utf8',check=True);return json.loads(r.stdout)

def batch(f,count,offset,parts,label):
 ranges=[];q,r=divmod(count,parts);pos=offset
 for i in range(parts):
  n=q+(i<r);ranges.append((n,pos));pos+=n
 start=time.time();out=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=min(4,parts)) as pool:
  futures=[pool.submit(run,f,n,o) for n,o in ranges]
  for i,fut in enumerate(concurrent.futures.as_completed(futures)):
   out.append(fut.result());print(f'{label}: {i+1}/{parts} partições, {sum(x["conversations"] for x in out)} conversas',flush=True)
 report={k:sum(x[k] for x in out) for k in ['conversations','turns_expected','complete_pass','turn_pass','unexpected_commercial_effects','exceptions']};report.update(label=label,offset=offset,partitions=parts,workers_parallel=min(4,parts),seconds=round(time.time()-start,2),canonical_dimensions=out[0]['canonical_dimensions'],scope=out[0]['scope'],details=sorted(out,key=lambda x:x['offset']));return report
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as d:
  s.ROOT=Path(d);p=s.dispatch('criar',{'id':'bella','tipo':'atendimento','dados':s.dispatch('analisar',{'texto':(base/'testes/bella_massa.txt').read_text(encoding='utf8')})});f=Path(d)/'fixture.json';f.write_text(json.dumps(p['chat']),encoding='utf8')
  results=[];offset=0
  for label,n,parts in [('50 mil',50000,15),('100 mil',100000,30),('1 milhão',1000000,30)]:
   results.append(batch(f,n,offset,parts,label));offset+=n;(root/'documentos/evidencias/BANCADA_V12_FINAL.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
