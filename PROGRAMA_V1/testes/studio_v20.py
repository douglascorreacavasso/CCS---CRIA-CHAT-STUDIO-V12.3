"""Numbered menus, latest-response scope, and equivalence across selection modes."""
import unittest,sys,json,subprocess,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s,studio_workspace as w
from roteiros import padrao,apresentacoes_padrao
class V20(unittest.TestCase):
 def setUp(self):
  d=w.structured((s.BASE/'testes/lumina_tech.md').read_text());self.c=dict(id='lumina',nome=d['empresa']['nome'],tipo='sac',dados=d,falas=padrao('sac'),apresentacoes=apresentacoes_padrao(d),versao_atual=1)
 def js(self,code,c=None):
  pre="const M=require('./web/motor.js'),a=require('node:assert/strict'),c=JSON.parse(process.argv[1]);const m=M.criar(c),f=m.defaultFlow18(),bot=M.criar({...c,flow_v10:f});let r=bot.inicio(),e=r.estado;const say=t=>bot.responder(e,t).respostas[0];"
  q=subprocess.run(['node','-e',pre+code,json.dumps(c or self.c)],cwd=s.BASE,capture_output=True,text=True,timeout=8);self.assertEqual(q.returncode,0,q.stderr)
 def test_numbered_greeting(self):self.js("a(r.respostas[0].texto.includes('1. Conhecer produtos'));a(r.respostas[0].texto.includes('Digite o número'));a(r.respostas[0].opcoes.every((x,i)=>x.numero===i+1));")
 def test_catalog_numeric(self):self.js("let cat=say('1');a(cat.texto.includes('2. Teclado Mecânico'));a(say('2').texto.includes('40h'));a(say('e a garantia?').texto.includes('24 meses'));a.equal(e.pedido.length,0)")
 def test_number_variant(self):self.js("say('opção 1');a(say('número 2').texto.includes('Teclado Mecânico'));a.equal(e.log.filter(t=>t.de==='cliente').at(-1).texto,'número 2')")
 def test_invalid_choice(self):self.js("say('1');let k=e.flow10;let inv=say('99');a(inv.texto.includes('não está na lista atual'));a.equal(e.flow10,k);a.equal(inv.opcoes.length,4);a(say('2').texto.includes('Teclado Mecânico'));a(!e.finalizado)")
 def test_session_isolation(self):self.js("say('1');let b=bot.inicio().estado;let x=bot.responder(b,'1').respostas[0];a(x.texto.includes('Lâmpada'));a.equal(e.flow10,'catalogo');a.equal(b.flow10,'catalogo');say('2');a.notEqual(e.produto18,b.produto18)")
 def test_pagination_numbering(self):
  c=copy.deepcopy(self.c);c['dados']['produtos']=[dict(id='p'+str(i),nome='Item '+str(i),preco=i) for i in range(60)];self.js("let cat=say('catalogo');let next=cat.opcoes.find(o=>o.valor==='#catalog18:1');let second=say(String(next.numero));a(second.texto.includes('1. Item 8'));a(!second.texto.includes('9. Item 8'));a(say('1').texto.includes('Item 8'));",c)
 def test_persisted_state(self):self.js("say('1');let loaded=JSON.parse(JSON.stringify(e));a(bot.responder(loaded,'2').respostas[0].texto.includes('Teclado Mecânico'));a(!e.produto18)")
 def test_conditional_menu(self):self.js("let cf={trigger:'menu test',auto_start:true,start:'a',nodes:[{id:'a',type:'menu',text:'Escolha',options:[{label:'Oculto',target:'b',when:{var:'vip',equals:'sim'}},{label:'Visível',target:'c'}]},{id:'b',type:'end',text:'Oculto',options:[]},{id:'c',type:'end',text:'Visível',options:[]}]};let mm=M.criar({...c,flow_v10:cf}),x=mm.inicio();a.equal(x.respostas[0].opcoes.length,1);a(x.respostas[0].texto.includes('1. Visível'));a(!x.respostas[0].texto.includes('Oculto'));a.equal(mm.responder(x.estado,'1').respostas[0].fala,'v10_c');")
 def test_click_equivalence(self):self.js("let a1=bot.inicio().estado,a2=bot.inicio().estado;let x=bot.responder(a1,'1').respostas[0],y=bot.responder(a2,'#v10:0').respostas[0];a.deepEqual(x,y);a.deepEqual(bot.responder(a1,'2').respostas,bot.responder(a2,'#v10:1').respostas)")
 def test_contextual_shortcuts(self):self.js("say('1');let prod=say('2');let g=prod.opcoes.find(o=>o.rotulo==='Consultar garantia');a(g);a(say(String(g.numero)).texto.includes('24 meses'));a.equal(e.pedido.length,0)")
 def test_no_menu_stale_number(self):self.js("say('1');say('2');say('falar com atendente');let t=say('1');a(!e.finalizado);a.equal(e.pedido.length,0);a(!t.texto.includes('R$ 69,90'))")
 def test_protected_order(self):
  c=copy.deepcopy(self.c);c['tipo']='atendimento';c['falas']=padrao('atendimento');self.js("say('1');say('2');a.equal(e.pedido.length,0);say('#add:'+c.dados.produtos[0].id);say('#acao:confirmar_pedido');a.equal(e.etapa,'confirmar');say('99');a.equal(e.etapa,'confirmar');a(!e.finalizado);say('1');a.equal(e.etapa,'endereco');a(!e.finalizado);a.equal(e.pedido.length,1)",c)
if __name__=='__main__':unittest.main(verbosity=2)
