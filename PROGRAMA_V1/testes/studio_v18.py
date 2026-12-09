import unittest,sys,tempfile,json,subprocess,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio_server as s,studio_workspace as w
from roteiros import padrao,apresentacoes_padrao
from studio_construction import check_flow
from emissor import dados_publicos
class V18(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=s.ROOT;s.ROOT=Path(self.tmp.name);d=w.structured((s.BASE/'testes/lumina_tech.md').read_text());self.c=dict(id='lumina',nome=d['empresa']['nome'],tipo='sac',dados=d,falas=padrao('sac'),apresentacoes=apresentacoes_padrao(d),versao_atual=1)
 def tearDown(self):s.ROOT=self.old;self.tmp.cleanup()
 def js(self,code,c=None):
  pre="const M=require('./web/motor.js'),a=require('node:assert/strict'),c=JSON.parse(process.argv[1]);const m=M.criar(c),f=m.defaultFlow18();const bot=M.criar({...c,flow_v10:f});let r=bot.inicio(),e=r.estado;const say=t=>bot.responder(e,t).respostas[0];"
  q=subprocess.run(['node','-e',pre+code,json.dumps(c or self.c)],cwd=s.BASE,capture_output=True,text=True,timeout=5);self.assertEqual(q.returncode,0,q.stderr);return q.stdout
 def test_library(self):self.js("a(M.biblioteca18.length>=70);a(M.biblioteca18.reduce((n,x)=>n+x.frases.length,0)>=470);a.equal(new Set(M.biblioteca18.map(x=>x.id)).size,M.biblioteca18.length);")
 def test_catalog_click_and_context(self):self.js("a(r.respostas[0].opcoes.some(o=>o.rotulo==='Conhecer produtos'));let cat=say('#v10:0');a.equal(cat.opcoes.length,4);a(cat.texto.includes('349,90'));let p=say('#v10:1');a(p.texto.includes('Teclado Mecânico'));a(say('e a garantia?').texto.includes('24 meses'));a(say('e a bateria?').texto.includes('40h'));a.equal(e.pedido.length,0);a.equal(e.etapa,null);")
 def test_natural_catalog(self):self.js("let cat=say('quero ver produtos');a(cat.texto.includes('Lâmpada'));a.equal(cat.opcoes.length,4);let q=say(cat.opcoes[3].valor);a(q.texto.includes('Hub USB-C'));a.equal(e.pedido.length,0);")
 def test_policy_queries(self):self.js("a(say('frete gratis').texto.includes('299,00'));a(say('parcela em quantas vezes').texto.includes('10x')||say('em quantas vezes').texto.includes('10x'));a(say('prazo de reembolso').texto.includes('5 dias'));a(say('retirada no local').texto.includes('Não disponível'));a(say('tem estacionamento').texto.includes('Não tenho'));a.equal(e.pedido.length,0);")
 def test_dynamic_facts(self):self.js("const changed=JSON.parse(JSON.stringify(c));changed.dados.produtos[1].preco=499;changed.dados.produtos[1].garantia='36 meses';let mm=M.criar({...changed,flow_v10:f});let ee=mm.inicio().estado,cat=mm.responder(ee,'#v10:0').respostas[0];a(cat.texto.includes('499,00'));let x=mm.responder(ee,'#v10:1').respostas[0];a(x.texto.includes('499,00'));a(mm.responder(ee,'e a garantia?').respostas[0].texto.includes('36 meses'));")
 def test_pagination(self):
  c=copy.deepcopy(self.c);c['dados']['produtos']=[dict(id='p'+str(i),nome='Item '+str(i),preco=i) for i in range(60)];self.js("a(f.nodes.length<=50);let cat=say('catalogo');a(cat.texto.includes('60'));a(cat.opcoes.some(x=>x.valor==='#catalog18:1'));let next=say('#catalog18:1');a(next.texto.includes('Item 8'));a(say('#catalog18:7').texto.includes('Item 59'));a(say('#produto18:59').texto.includes('Item 59'));",c)
 def test_contract_and_export(self):
  flow=json.loads(self.js('console.log(JSON.stringify(f))'));self.assertEqual(check_flow(flow),flow);c=copy.deepcopy(self.c);c['flow_v10']=flow;pub=dados_publicos(c,{});self.assertEqual(pub['flow_v10'],flow);res=s.run_node({'chat':c,'cenarios':[]});self.assertEqual(res['aprovados'],res['total'],res['resultados']);self.assertGreaterEqual(res['total'],20)
 def test_ref_validation(self):
  f=json.loads(self.js('console.log(JSON.stringify(f))'));f['nodes'][1]['ref18']={'kind':'executar_api'}
  with self.assertRaises(ValueError):check_flow(f)
 def test_no_context_leak(self):self.js("say('#v10:0');say('#v10:1');let other=bot.inicio().estado;let x=bot.responder(other,'e a garantia?').respostas[0];a(!x.texto.includes('24 meses'));a(x.texto.includes('qual produto'));a(say('garantia do drone').texto.includes('qual produto'));")
 def test_unknown_price(self):
  c=copy.deepcopy(self.c);c['dados']['produtos'][0]['preco']=None;self.js("let cat=say('#v10:0');a(cat.texto.includes('Preço a confirmar'));let p=say('#v10:0');a(p.texto.includes('Preço a confirmar'));a(!p.texto.includes('R$ 0,00'));",c)
 def test_safe_purchase(self):
  c=copy.deepcopy(self.c);c['tipo']='atendimento';c['falas']=padrao('atendimento');self.js("say('#v10:0');say('#v10:0');a.equal(e.pedido.length,0);say('#add:'+c.dados.produtos[0].id);a.equal(e.pedido.length,1);say('#acao:confirmar_pedido');a.equal(e.etapa,'confirmar');say('frete gratis');a.equal(e.etapa,'confirmar');a(!e.finalizado);",c)
 def test_product_title_update(self):self.js("const changed=JSON.parse(JSON.stringify(c));changed.dados.produtos[0].nome='Lâmpada Revisada';let mm=M.criar({...changed,flow_v10:f});let ee=mm.inicio().estado,cat=mm.responder(ee,'#v10:0').respostas[0];a(cat.opcoes[0].rotulo==='Lâmpada Revisada');a(mm.responder(ee,'Lâmpada Revisada').respostas[0].texto.includes('Lâmpada Revisada'));")
if __name__=='__main__':unittest.main(verbosity=2)
