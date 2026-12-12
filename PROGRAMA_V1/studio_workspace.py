"""Structured intake, additive review and atomic workspace saves. No model or network."""
import copy, re, json, hashlib, unicodedata
from analisador import analisar as legacy, sem_acento, para_numero, RE_HORA, RE_TEL
from studio_construction import check_flow
from studio_operations import layout
from roteiros import padrao, apresentacoes_padrao
import grafo

def clean(x):return re.sub(r'\*\*|__|`','',x).strip()
def norm(x):return re.sub(r'\s+',' ',sem_acento(clean(str(x)))).strip()
WINDOWS_RESERVED={'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))}

def explicit_name(text):
    """Only labelled company identity, never a section title or a policy."""
    for raw in text.splitlines():
        line=re.sub(r'^\s*[-•*#]+\s*','',clean(raw))
        k,sep,v=line.partition(':')
        if sep and norm(k) in ('nome da empresa','razao social','nome fantasia','empresa','nome comercial') and v.strip():
            return v.strip()
    return ''

def make_id(name):
    name=unicodedata.normalize('NFKD',name)
    slug=re.sub(r'[^a-z0-9]+','-',name.encode('ascii','ignore').decode().lower()).strip('-')[:80].rstrip('-')
    if not slug:slug='cliente-'+hashlib.sha256(name.encode()).hexdigest()[:12]
    if slug in WINDOWS_RESERVED:slug='cliente-'+slug
    return slug

def prepare_identity(s,b):
    name=b.get('nome','');ref=b.get('referencia','')
    if not isinstance(name,str) or not isinstance(ref,str):raise ValueError('Nome ou referência do cliente inválido')
    name=name.strip();ref=ref.strip()
    if not (name or ref):raise ValueError('Informe o nome da empresa ou uma referência do cliente.')
    if len(name)>300 or len(ref)>300:raise ValueError('Nome ou referência: máximo de 300 caracteres.')
    if any(ord(c)<32 for c in name+ref):raise ValueError('Nome ou referência contém caracteres de controle.')
    base=make_id(ref or name);used={x.stem.casefold() for x in s.ROOT.glob('*.json')};candidate=base;i=2
    while candidate.casefold() in used:
        suffix='-'+str(i);candidate=base[:80-len(suffix)].rstrip('-')+suffix;i+=1
    return {'id':candidate,'nome':name or ref,'colisao':candidate!=base}

def structured(text):
    # Keep unstructured menus on the original analyzer; recognize explicit Markdown tables and labelled fields.
    lines=[('|'+'|'.join(l.strip().split('\t'))+'|') if l.count('\t')>=2 else l for l in text.splitlines()]; is_struct=any(re.search(r'\|.*\b(produto|servi[cç]o)\b.*\|',clean(l),re.I) for l in lines) or any(re.match(r'^\s*[-•*]\s+\*\*[^*]+:\*\*',l) for l in lines) or (bool(explicit_name(text)) and any(re.search(r'^\s*(?:[-•]\s*)?(?:CNPJ|Ramo de atua[cç][aã]o|Prazo de despacho|Direito de arrependimento)\s*:',clean(l),re.I) for l in lines))
    if not is_struct:
        d=legacy(text);name=explicit_name(text)
        if name:d['empresa']['nome']=name
        return d
    d=legacy('');emp=d['empresa'];ct=d['contatos'];extra=d['extras'];details=d.setdefault('cadastro_detalhes',{'empresa':{},'pessoas':[],'cargos':[],'politicas':[]});rest=[];headers=None;section='';payment=[]
    def faq(q,v):
        if not any(norm(x['pergunta'])==norm(q) for x in d['faq']):d['faq'].append({'pergunta':q,'resposta':v})
    for raw in lines:
        line=clean(raw).strip();line=re.sub(r'^\s*[-•]\s+','',line).strip()
        if not line or re.fullmatch(r'[-=_\s]+',line):continue
        if '|' in line and line.count('|')>=2:
            cells=[clean(x) for x in line.strip('|').split('|')];keys=[norm(x) for x in cells]
            if all(re.fullmatch(r'[:\-\s]+',x) for x in cells):continue
            if any(x in ('produto','servico','nome do produto') for x in keys) and any('preco' in x for x in keys):headers=keys;continue
            if headers and len(cells)==len(headers):
                row=dict(zip(headers,cells));name=next((row[x] for x in ('produto','servico','nome do produto') if x in row),'');price=next((v for k,v in row.items() if 'preco' in k),'');value=para_numero(price) if re.fullmatch(r'(?:R\$\s*)?\d[\d.,]*',price) else None
                if name:
                    spec=next((v for k,v in row.items() if 'especifica' in k or 'descric' in k),'');gar=row.get('garantia','');sku=row.get('sku','');desc=' · '.join(x for x in [spec,('Garantia: '+gar) if gar else '',('SKU: '+sku) if sku else ''] if x)
                    d['produtos'].append(dict(id='p'+str(len(d['produtos'])+1),nome=name,categoria=row.get('categoria','Geral'),preco=value,descricao=desc,sku=sku,garantia=gar));continue
            rest.append(raw);continue
        headers=None
        if re.match(r'^\d+\.\s+',line) or (':' not in line and (raw.strip().startswith('**') and raw.strip().endswith('**') or norm(line) in ('pagamento','entrega e frete','trocas, devolucoes e garantia','politicas da empresa','canais de atendimento'))):
            section=norm(re.sub(r'^\d+\.\s+','',line));continue
        k,sep,v=line.partition(':');key=norm(k);v=v.strip()
        if not sep or not v:
            if key not in ('canais de atendimento','contatos','contato','pagamento','entrega e frete'):rest.append(raw)
            continue
        if key in ('nome','nome da empresa','empresa','razao social','nome fantasia','nome comercial'):emp['nome']=v
        elif key in ('cnpj','ramo de atuacao','sede','cidade','fundacao','descricao','endereco'):
            details['empresa'][k]=v
            if key=='ramo de atuacao':emp['descricao']=v
            if key in ('sede','endereco'):emp['endereco']=ct['endereco']=v
            if key in ('cidade','fundacao','descricao'):emp[key]=v
            if key=='sede':
                city=re.search(r'[–—,]\s*([^–—,]+?)\s*[–—/-]\s*([A-Z]{2})(?:,|\s|$)',v)
                if city:emp['cidade']=city.group(1).strip()+'/'+city.group(2)
        elif key in ('email','e-mail'):ct['email']=v
        elif key in ('telefone','whatsapp','whatsapp / telefone','telefone / whatsapp'):
            if 'whatsapp' in key:ct['whatsapp']=v
            if 'telefone' in key:ct['telefone']=v
        elif key in ('site','instagram'):ct[key]=v
        elif key in ('horario','horarios','funcionamento','horario de atendimento'):
            hs=RE_HORA.findall(v);fmt=lambda h:f'{int(h[0]):02d}:{h[1] or "00"}'
            d['horarios'].append({'dias':v.split(',')[0],'abre':fmt(hs[0]) if hs else '', 'fecha':fmt(hs[1]) if len(hs)>1 else '', 'texto':v})
        elif key in ('pessoa','pessoas','responsavel','responsaveis','funcionario','funcionarios','cargo','cargos'):
            dest='cargos' if key.startswith('cargo') else 'pessoas';details[dest].extend(x.strip() for x in re.split(r'[;\n]',v) if x.strip())
        elif any(t in section for t in ('politica','pagamento','entrega','frete','troca','devolu','garantia')) or key in ('pix','cartao de credito','boleto bancario','prazo de despacho','frete gratis','retirada no local','direito de arrependimento','defeito de fabricacao','prazo de reembolso'):
            details['politicas'].append({'rotulo':k,'texto':v,'grupo':section or 'Políticas'});faq('Como funciona '+k+'?',v)
            if key in ('pix','cartao de credito','boleto bancario'):payment.append(k+': '+v)
        else:rest.append(raw)
    if payment:extra['pagamento']='\n'.join(payment)
    # Do not turn unrecognized policy paragraphs into invented products or shipping charges.
    d['categorias']=list(dict.fromkeys(x['categoria'] for x in d['produtos']))
    d['nao_entendido']=[clean(x) for x in rest if clean(x)]
    return d

def merge(old,new):
    d=copy.deepcopy(old);counts={};conflicts=[]
    def inc(k):counts[k]=counts.get(k,0)+1
    for group in ('empresa','contatos','extras'):
        for k,v in new[group].items():
            if v in ('',None):continue
            if not d[group].get(k):d[group][k]=v;inc(group)
            elif d[group][k]!=v:conflicts.append(f'{group} / {k}: atual = {d[group][k]} | novo = {v}')
    for group, key in [('produtos',lambda x:norm(x.get('sku') or x['nome'])),('faq',lambda x:norm(x['pergunta'])),('horarios',lambda x:norm(x['dias']))]:
        existing={key(x):x for x in d[group]};used={x['id'] for x in d['produtos']}
        for x in new[group]:
            x=copy.deepcopy(x);k=key(x);match=existing.get(k)
            if group=='produtos' and match is None:match=next((y for y in d[group] if norm(y['nome'])==norm(x['nome'])),None)
            if match is not None:
                for f,v in x.items():
                    if f=='id' or v in ('',None,[]):continue
                    if match.get(f) in ('',None,[]):match[f]=v;inc(group)
                    elif match[f]!=v:conflicts.append(f'{group} / {k} / {f}: atual = {match[f]} | novo = {v}')
                continue
            if group=='produtos':
                i=1
                while 'p'+str(i) in used:i+=1
                x['id']='p'+str(i);used.add(x['id'])
            d[group].append(x);existing[k]=x;inc(group)
    for x in new['categorias']:
        if x not in d['categorias']:d['categorias'].append(x);inc('categorias')
    a=d.setdefault('cadastro_detalhes',{'empresa':{},'pessoas':[],'cargos':[],'politicas':[]});b=new.get('cadastro_detalhes',{})
    for k,v in b.get('empresa',{}).items():
        if k not in a['empresa']:a['empresa'][k]=v;inc('empresa')
        elif a['empresa'][k]!=v:conflicts.append(f'Empresa / {k}: atual = {a["empresa"][k]} | novo = {v}')
    for k in ('pessoas','cargos','politicas'):
        for v in b.get(k,[]):
            if v not in a[k]:a[k].append(v);inc(k)
    d['nao_entendido']=list(dict.fromkeys(d['nao_entendido']+new['nao_entendido']+conflicts));counts['pendencias']=len(d['nao_entendido'])-len(old['nao_entendido'])
    return {'dados':d,'adicionados':counts,'conflitos':conflicts}

def commit(s,b):
    i=s.ident(b['id']);d=b['dados'];t=b['tipo'];src=b.get('fontes',[])
    if not isinstance(src,list) or len(src)>40 or len(json.dumps(src,ensure_ascii=False))>5_000_000 or any(not isinstance(x,dict) or not all(isinstance(x.get(k),str) for k in ('nome','texto','metodo','sha256')) for x in src):raise ValueError('Fontes inválidas')
    if s.path(i).exists():
        p=s.load(i);c=p['chat'];
        if b.get('rev')!=p['rev'] or t!=c['tipo']:raise ValueError('Cadastro já existente ou revisão desatualizada')
        c.update(dados=d,nome=d['empresa']['nome'],apresentacoes=apresentacoes_padrao(d));c['versao_atual']+=1;p['rev']+=1;p['provas']=None;p['_motivo']='Conferência de dados V12.6'
    else:
        if b.get('rev') is not None:raise ValueError('Cadastro não encontrado')
        if i.lower() in WINDOWS_RESERVED or any(x.stem.casefold()==i.casefold() for x in s.ROOT.glob('*.json')):raise ValueError('Identificação interna já utilizada. Volte ao cadastro e analise novamente.')
        c=dict(id=i,nome=d['empresa']['nome'],tipo=t,dados=d,falas=padrao(t),apresentacoes=apresentacoes_padrao(d),versao_atual=1);p=dict(chat=c,rev=1,grafo=grafo.vazio(),cenarios=[],instalacoes=[],provas=None)
    s.validate(c);p['mineracao_v13']={'fontes':src,'pendentes':d['nao_entendido']};s.save(p);return p

def save_flow(s,p,b):
    f=check_flow(b['flow']);c=p['chat'];changed=c.get('flow_v10')!=f;c['flow_v10']=f;p['layout_v11']=layout(p,b['layout']);p['rev']+=1
    if changed:c['versao_atual']+=1;p['provas']=None;p['_motivo']='Fluxo visual V12.6'
    s.save(p);return p
