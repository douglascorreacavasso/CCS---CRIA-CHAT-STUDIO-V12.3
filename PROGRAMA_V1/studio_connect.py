"""Local encrypted vault and explicitly requested public HTTPS reads.
No automatic bot actions, no redirects, no private/loopback targets, no implicit credential use.
"""
import base64, hashlib, http.client, ipaddress, json, os, re, secrets, socket, ssl
from pathlib import Path
from urllib.parse import urlsplit

def public_target(url):
 if not isinstance(url,str) or len(url)>2048 or any(ord(c)<33 for c in url):raise ValueError('URL inválida')
 u=urlsplit(url)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.fragment or u.port not in (None,443):raise ValueError('Use HTTPS público na porta 443, sem credenciais ou fragmento')
 host=u.hostname.encode('idna').decode('ascii')
 if not re.fullmatch(r'[A-Za-z0-9.-]+',host) or host.endswith('.') or '.' not in host:raise ValueError('Domínio inválido')
 try:addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
 except OSError:raise ValueError('Não foi possível resolver domínio')
 ips=list(dict.fromkeys(row[4][0] for row in addresses))
 if not ips or any(not ipaddress.ip_address(ip).is_global or ipaddress.ip_address(ip).is_multicast for ip in ips):raise ValueError('Endereço não público bloqueado')
 return host,ips[0],(u.path or '/')+('?' + u.query if u.query else '')

class PinnedHTTPS(http.client.HTTPSConnection):
 def __init__(self,host,ip):super().__init__(host,443,timeout=8,context=ssl.create_default_context());self.ip=ip
 def connect(self):
  raw=socket.create_connection((self.ip,443),timeout=self.timeout)
  try:self.sock=self._context.wrap_socket(raw,server_hostname=self.host)
  except BaseException:raw.close();raise

def fetch_public(url,kind='html'):
 host,ip,target=public_target(url);conn=PinnedHTTPS(host,ip)
 try:
  conn.request('GET',target,headers={'User-Agent':'CriaChatStudio/0.12','Accept':'text/html, text/plain' if kind=='html' else 'application/json','Accept-Encoding':'identity'})
  r=conn.getresponse();typ=r.getheader('Content-Type','').split(';')[0].lower().strip()
  if r.status!=200:raise ValueError('Resposta HTTP '+str(r.status)+'; redirecionamentos não são seguidos')
  if typ not in (('text/html','text/plain','application/xhtml+xml') if kind=='html' else ('application/json',)):raise ValueError('Tipo de resposta incompatível')
  data=r.read(1_000_001)
  if len(data)>1_000_000:raise ValueError('Resposta excede 1 MB')
  return data
 except (OSError,http.client.HTTPException):raise ValueError('Falha na consulta HTTPS')
 finally:conn.close()

def vault_path(s,i):return s.ROOT/'cofre_v12'/(s.ident(i)+'.json')
def b64(v):return base64.b64encode(v).decode('ascii')
def unb64(v):return base64.b64decode(v,validate=True)
def key(password,salt):
 if not isinstance(password,str) or not 12<=len(password)<=256:raise ValueError('Senha mestra deve ter 12 a 256 caracteres')
 from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
 return Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())
def read_vault(s,i,password):
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 from cryptography.exceptions import InvalidTag
 p=vault_path(s,i)
 if not p.exists():key(password,b'\0'*16);return {}
 try:
  env=json.loads(p.read_text());salt=unb64(env['salt']);nonce=unb64(env['nonce']);data=unb64(env['data']);return json.loads(AESGCM(key(password,salt)).decrypt(nonce,data,i.encode()))
 except (InvalidTag,KeyError,ValueError,TypeError):raise ValueError('Senha incorreta ou cofre inválido')
def save_vault(s,i,password,values):
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 salt=secrets.token_bytes(16);nonce=secrets.token_bytes(12);data=AESGCM(key(password,salt)).encrypt(nonce,json.dumps(values).encode(),i.encode());p=vault_path(s,i);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix('.tmp')
 fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w') as f:json.dump({'version':1,'salt':b64(salt),'nonce':b64(nonce),'data':b64(data)},f)
 tmp.replace(p)
def handle(s,a,b):
 if a=='v12_url_import':
  from studio_specialization import extract
  data=fetch_public(b['url']);return extract('pagina.html',b64(data))
 if a=='v12_connector_test':
  data=fetch_public(b['url'],'json');v=json.loads(data);return {'preview':v,'aviso':'GET manual sem credenciais; não executa ações no chatbot.'}
 i=s.ident(b['id']);s.load(i);password=b.get('password');values=read_vault(s,i,password)
 if a=='v12_vault_list':return {'names':sorted(values)}
 name=b.get('name','')
 if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',name):raise ValueError('Nome de credencial inválido')
 if a=='v12_vault_save':
  value=b.get('value')
  if not isinstance(value,str) or not 1<=len(value)<=4096:raise ValueError('Credencial inválida')
  values[name]=value
 elif a=='v12_vault_delete':values.pop(name,None)
 else:raise ValueError('Operação desconhecida')
 save_vault(s,i,password,values);return {'names':sorted(values)}
