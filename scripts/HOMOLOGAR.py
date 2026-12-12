"""Executa regressão real do código local. Não inicia runtimes nem instala dependências."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,subprocess,sys,shutil,tempfile
ROOT=Path(__file__).resolve().parents[1]

def main():
 a=argparse.ArgumentParser();a.add_argument('--visual',action='store_true',help='Executa teste da Academia; capturas temporárias salvo CCS_ACADEMY_CAPTURES.');a.add_argument('--saida',type=Path);x=a.parse_args()
 jobs=[('Seleção de navegador e isolamento de capturas',[sys.executable,'desktop/test_academy_browser.py'],60),('Regressão integral local',[sys.executable,'scripts/testar.py'],600)]
 if x.visual:jobs.append(('Academia em navegador',[sys.executable,'desktop/test_academy129.py'],300))
 results=[]
 for name,cmd,limit in jobs:
  if not shutil.which('node') and name.startswith('Regressão'):
   results.append({'name':name,'state':'blocked','detail':'Node.js não encontrado'});continue
  print('Executando:',name,flush=True)
  try:
   r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=limit);results.append({'name':name,'state':'passed' if r.returncode==0 else 'failed','exit':r.returncode,'stdout':r.stdout[-100000:],'stderr':r.stderr[-100000:]});print(results[-1]['state'],flush=True);print((r.stdout+r.stderr)[-12000:],flush=True) if r.returncode else None
  except (OSError,subprocess.TimeoutExpired) as e:results.append({'name':name,'state':'blocked','detail':type(e).__name__})
 report={'version':'12.21','date':datetime.now(timezone.utc).isoformat(),'results':results,'visual_requested':x.visual,'not_tested':['n8n/Node-RED reais','contas Telegram/OpenWeather','WordPress real','PWA offline em hospedagem externa (localhost testado em CI separada)','instaladores nativos'],'note':'Não representa homologação de serviços externos. Revise logs antes de compartilhar.'}
 target=x.saida or ROOT/'documentos'/'evidencias'/('CCS_homologacao_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json');target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('Relatório:',target);return 0 if results and all(r['state']=='passed' for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
