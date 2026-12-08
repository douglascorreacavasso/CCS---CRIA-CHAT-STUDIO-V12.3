"""V9: curadoria local de conhecimento; importação nunca publica dados automaticamente."""
import base64, binascii, hashlib, io, re, zipfile, csv
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from studio_growth import SECTORS
from analisador import analisar, sem_acento
# 80 especializações adicionais, com perguntas próprias.
EXTRA='''cafeteria|tipos de café;leites alternativos;retirada
padaria|pães disponíveis;encomendas;horários de fornada
confeitaria|bolos;personalização;antecedência
sorveteria|sabores;porções;alérgenos
rotisseria|pratos;pesos;encomendas
marmitaria|cardápio diário;planos;área de entrega
churrascaria|rodízio;reservas;preço infantil
sushi|combinados;peixe cru;entrega
foodtruck|localização diária;cardápio;eventos
buffet|capacidade;menu;contrato
floricultura|arranjos;ocasiões;entrega
livraria|ISBN;edições;encomendas
papelaria|material escolar;listas;estoque
brinquedos|faixa etária;estoque;garantia
calcados|numeração;modelos;trocas
joalheria|materiais;medidas;certificados
otica|armações;lentes;receitas
moveis|dimensões;montagem;frete
decoracao|estilos;medidas;materiais
material_escolar|listas;quantidades;entrega
supermercado|departamentos;ofertas;entrega
hortifruti|sazonalidade;pesos;entrega
acougue|cortes;peso;encomendas
peixaria|espécies;limpeza;conservação
loja_natural|ingredientes;alérgenos;estoque
farmacia|disponibilidade;receita exigida;farmacêutico
perfumaria|fragrâncias;volumes;trocas
cosmeticos|composição;tons;estoque
loja_esporte|modalidades;tamanhos;garantia
bicicletaria|modelos;aro;manutenção
autopecas|compatibilidade;ano;garantia
pneus|medidas;montagem;estoque
lava_rapido|pacotes;tipo de veículo;duração
estacionamento|tarifas;vagas;horários
locadora_carros|categorias;documentos;devolução
transportadora|origem e destino;peso;prazo
mudancas|volume;endereços;seguro
motoboy|região;dimensões;prazo
costura|ajustes;medidas;prazo
lavanderia|tecidos;pesos;retirada
sapateiro|reparos;material;prazo
chaveiro|tipos de chave;atendimento;orçamento
eletricista|serviços;área atendida;visita
encanador|tipo de reparo;urgência;visita
marcenaria|medidas;material;projeto
serralheria|dimensões;acabamento;instalação
vidracaria|medidas;tipo de vidro;instalação
pintura|área;superfície;orçamento
jardinagem|área;frequência;serviços
limpeza|ambientes;frequência;materiais
controle_pragas|tipo de praga;área;vistoria
ar_condicionado|capacidade;modelo;instalação
energia_solar|consumo;local;vistoria
informatica|equipamento;problema;prazo
celulares|modelo;reparo;garantia
grafica|formato;tiragem;acabamento
fotografia|evento;duração;entrega
video|formato;duração;licença
design|escopo;formatos;revisões
marketing|canais;objetivo;orçamento
contabilidade|regime;serviços;documentação
advocacia|área de atuação;triagem;consulta
seguros|tipo de cobertura;perfil;cotação
corretora|tipo de imóvel;região;visita
condominio|unidade;solicitação;horários
coworking|salas;planos;reservas
turismo|destino;datas;participantes
pousada|acomodações;datas;política de reserva
camping|vagas;estrutura;regras
idiomas|níveis;modalidade;turmas
musica|instrumentos;níveis;horários
danca|modalidades;turmas;mensalidade
natacao|níveis;faixas etárias;horários
pilates|modalidades;horários;avaliação
fisioterapia|serviços;agendamento;encaminhamento
veterinaria|espécies;serviços;urgência
creche_pet|porte;vacinas exigidas;vagas
ong|projetos;voluntariado;doações
museu|exposições;ingressos;acessibilidade
teatro|programação;assentos;ingressos'''
CAT={**SECTORS,**{line.split('|')[0]:line.split('|')[1].split(';') for line in EXTRA.splitlines()}}
COMMON=['objetivo do atendimento','pagamentos','encaminhamento humano']
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[]
 def handle_starttag(self,t,a):
  if t in ('script','style','template','noscript'):self.skip+=1
  if t in ('p','div','li','br','tr','h1','h2','h3'):self.parts.append('\n')
 def handle_endtag(self,t):
  if t in ('script','style','template','noscript'):self.skip=max(0,self.skip-1)
  if t in ('p','div','li','tr'):self.parts.append('\n')
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def extract(name,encoded,large=False):
 if not isinstance(encoded,str) or len(encoded)>(35_000_000 if large else 1_800_000):raise ValueError('Arquivo excede limite local')
 try:raw=base64.b64decode(encoded,validate=True)
 except (ValueError,binascii.Error):raise ValueError('Arquivo inválido')
 ext=name.lower().rsplit('.',1)[-1]
 if ext in ('txt','csv','html','htm'):
  txt=raw.decode('utf-8-sig',errors='replace')
  if ext in ('html','htm'):p=Visible();p.feed(txt);txt=''.join(p.parts)
  elif ext=='csv':txt='\n'.join(' | '.join(row) for row in csv.reader(io.StringIO(txt)))
 elif ext in ('docx','xlsx'):
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.infolist())>(3000 if large else 1000) or sum(i.file_size for i in z.infolist())>(150_000_000 if large else 12_000_000):raise ValueError('Documento compactado excede limite')
   names=['word/document.xml'] if ext=='docx' else [n for n in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)]
   if not names:raise ValueError('Documento sem conteúdo')
   def tag(e):return e.tag.rsplit('}',1)[-1]
   def parse(n):
    data=z.read(n)
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():raise ValueError('XML não permitido')
    return ET.fromstring(data)
   if ext=='docx':txt='\n'.join(''.join(t.text or '' for t in p.iter() if tag(t)=='t') for p in parse(names[0]).iter() if tag(p)=='p')
   else:
    strings=[''.join(t.text or '' for t in e.iter() if tag(t)=='t') for e in parse('xl/sharedStrings.xml') if tag(e)=='si'] if 'xl/sharedStrings.xml' in z.namelist() else []
    lines=[]
    for n in names:
     for row in parse(n).iter():
      if tag(row)!='row':continue
      cells=[]
      for c in row:
       v=next((x.text or '' for x in c if tag(x)=='v'),''); typ=c.get('t')
       if typ=='s':v=strings[int(v)]
       if typ=='inlineStr':v=''.join(x.text or '' for x in c.iter() if tag(x)=='t')
       cells.append(v)
      lines.append(' | '.join(cells))
    txt='\n'.join(lines)
 elif ext=='pdf':
  try:from pypdf import PdfReader
  except ImportError:raise ValueError('PDF requer pypdf; instale requirements-build.txt')
  r=PdfReader(io.BytesIO(raw));
  if r.is_encrypted or len(r.pages)>(500 if large else 100):raise ValueError('PDF protegido ou acima de 100 páginas')
  txt='\n'.join(p.extract_text() or '' for p in r.pages)
 else:raise ValueError('Formato não suportado')
 if not txt.strip():raise ValueError('Sem texto extraível; OCR não incluído')
 if len(txt)>(500000 if large else 100000):raise ValueError('Texto acima de 100 mil caracteres')
 return {'nome':name,'sha256':hashlib.sha256(raw).hexdigest(),'texto':txt,'proposta':analisar(txt)}
def review(sector,answers):
 if sector not in CAT:raise ValueError('Segmento inválido')
 keys=COMMON+CAT[sector]
 if not isinstance(answers,dict) or any(k not in keys or not isinstance(v,str) or len(v)>2000 for k,v in answers.items()):raise ValueError('Respostas inválidas')
 pending=[k for k in keys if not answers.get(k,'').strip()]
 return {'segmento':sector,'perguntas':keys,'respostas':answers,'pendentes':pending,'proposta':analisar('\n'.join(v for v in answers.values() if v.strip())), 'fluxo':[{'id':'inicio','tipo':'menu','destinos':['q'+str(i) for i in range(len(keys))]+['humano'] }]+[{'id':'q'+str(i),'tipo':'consulta','assunto':k,'destinos':['inicio','humano']} for i,k in enumerate(keys)]+[{'id':'humano','tipo':'encaminhamento','destinos':[]} ]}
def handle(s,a,b,p=None):
 if a=='v9_meta':return CAT
 if a=='v9_import':
  try:return extract(b['nome'],b['conteudo'])
  except (zipfile.BadZipFile,ET.ParseError,IndexError,KeyError,UnicodeError) as exc:raise ValueError('Documento inválido ou incompleto') from exc
 if a=='v9_preview':return review(b['segmento'],b['respostas'])
 if a=="v9_checks":return segment_checks(p)
 if a=='v9_review':
  p.setdefault('specialization',{})['entrevista']=review(b['segmento'],b['respostas'])
 elif a=='v9_faq':
  q=b['pergunta'];r=b['resposta'];source=b['origem']
  if not all(isinstance(x,str) and 0<len(x.strip())<=2000 for x in (q,r,source)):raise ValueError('FAQ inválida')
  faq=p['chat']['dados']['faq'];existing=[x for x in faq if sem_acento(x['pergunta']).strip()==sem_acento(q).strip()]
  if existing:raise ValueError('Pergunta já cadastrada; revise conflito no editor de dados')
  faq.append({'pergunta':q.strip(),'resposta':r.strip()});s.validate(p['chat']);p.setdefault('specialization',{}).setdefault('fontes',[]).append({'pergunta':q,'origem':source});p['chat']['versao_atual']+=1;p['provas']=None
 else:raise ValueError('Operação desconhecida')
 p['rev']+=1;s.save(p);return p

def segment_checks(p):
 """Checks on confirmed data; no invented commercial policy."""
 d=p['chat']['dados']; interview=p.get('specialization',{}).get('entrevista',{}); issues=[]
 if not interview:issues.append('Entrevista por segmento ausente')
 else:issues.extend('Informação pendente: '+k for k in interview['pendentes'])
 for prod in d.get('produtos',[]):
  if prod.get('preco') is None and not any(t.get('preco') is not None for t in prod.get('tamanhos',[])):issues.append('Preço não informado: '+prod['nome'])
  names=[sem_acento(t.get('nome','')).strip() for t in prod.get('tamanhos',[])]
  if len(names)!=len(set(names)):issues.append('Tamanhos duplicados: '+prod['nome'])
 questions={};
 for f in d.get('faq',[]):
  key=sem_acento(f['pergunta']).strip()
  if key in questions and questions[key]!=f['resposta']:issues.append('Respostas conflitantes: '+f['pergunta'])
  questions[key]=f['resposta']
 return {'segmento':interview.get('segmento'),'alertas':issues,'escopo':'verificação local de campos, preços ausentes, tamanhos duplicados e FAQ; não valida a veracidade das políticas'}
