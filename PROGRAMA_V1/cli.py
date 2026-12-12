"""Entrada funcional local: analisar, revisar JSON e emitir pacotes."""
import argparse,json,re
from pathlib import Path
from analisador import analisar
from roteiros import padrao, apresentacoes_padrao, TIPOS
from emissor import emitir, DESTINOS

def main():
 p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
 a=sub.add_parser('criar');a.add_argument('texto',type=Path);a.add_argument('saida',type=Path);a.add_argument('--id',required=True);a.add_argument('--tipo',choices=TIPOS,default='atendimento')
 e=sub.add_parser('exportar');e.add_argument('chat',type=Path);e.add_argument('saida',type=Path);e.add_argument('--destinos',nargs='+',choices=DESTINOS,default=['site'])
 x=p.parse_args()
 if x.cmd=='criar':
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',x.id):p.error('ID inválido')
  d=analisar(x.texto.read_text(encoding='utf-8'));chat=dict(id=x.id,nome=d['empresa']['nome'],tipo=x.tipo,dados=d,falas=padrao(x.tipo),apresentacoes=apresentacoes_padrao(d),versao_atual=1);x.saida.parent.mkdir(parents=True,exist_ok=True);x.saida.write_text(json.dumps(chat,ensure_ascii=False,indent=2),encoding='utf-8');print('Revise os dados em',x.saida)
 else: print(json.dumps(emitir(json.loads(x.chat.read_text(encoding='utf-8')),x.destinos,str(x.saida),{}),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
