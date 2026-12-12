"""Local deployment manager. No shell, no external Docker contexts, no automatic publishing."""
import json, os, platform, re, shutil, socket, subprocess, threading

NAME='ccs-nodered-v1218'; VOLUME='ccs_nodered_v1218_data'; PORT=1881
LABEL='io.ccs.managed'; OWNER='nodered-v1218'; IMAGE='nodered/node-red'
LOCK=threading.Lock(); JOB={'state':'idle','message':'Nenhuma operação iniciada.'}

def docker(*args,timeout=15):
    exe=shutil.which('docker')
    if not exe: raise ValueError('Docker não encontrado. Instale e inicie pelo fabricante.')
    try:
        r=subprocess.run([exe,*args],shell=False,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except (OSError,subprocess.TimeoutExpired): raise ValueError('Docker indisponível ou tempo limite atingido.')
    if r.returncode: raise ValueError('Docker recusou a operação; confira serviço, espaço e porta.')
    return r.stdout.strip()

def local():
    host=os.environ.get('DOCKER_HOST','')
    if host and not host.startswith(('unix://','npipe://')): raise ValueError('Docker remoto bloqueado.')
    # Refuse context override to prevent mismatches between inspect and run.
    if os.environ.get('DOCKER_CONTEXT'): raise ValueError('Remova DOCKER_CONTEXT e selecione contexto local explicitamente.')
    endpoint=json.loads(docker('context','inspect','--format','{{json .Endpoints.docker.Host}}'))
    if not isinstance(endpoint,str) or not endpoint.startswith(('unix://','npipe://')): raise ValueError('Contexto Docker não local.')
    return docker('info','--format','{{.ServerVersion}}')

def inspect_container():
    ids=docker('container','ls','-a','--filter','name=^/'+NAME+'$','--format','{{.ID}}')
    if not ids:return None
    obj=json.loads(docker('container','inspect',NAME))[0]
    if (obj.get('Config',{}).get('Labels') or {}).get(LABEL)!=OWNER:raise ValueError('Nome reservado pertence a outro container.')
    if obj.get('Name')!='/'+NAME:raise ValueError('Container inesperado.')
    return obj

def verify_owned(obj,version=None):
    cfg=obj.get('Config',{});host=obj.get('HostConfig',{});ports=host.get('PortBindings') or {}
    if not re.fullmatch(re.escape(IMAGE)+r':[1-9]\d{0,2}\.\d{1,3}\.\d{1,3}',str(cfg.get('Image',''))):raise ValueError('Imagem gerenciada inválida.')
    if version and cfg['Image']!=IMAGE+':'+version:raise ValueError('Versão diferente; migração manual com backup necessária.')
    if ports!={'1880/tcp':[{'HostIp':'127.0.0.1','HostPort':str(PORT)}]}:raise ValueError('Mapeamento de porta divergente.')
    mounts=obj.get('Mounts') or []
    if len(mounts)!=1 or mounts[0].get('Type')!='volume' or mounts[0].get('Name')!=VOLUME or mounts[0].get('Destination')!='/data':raise ValueError('Volume divergente.')
    if host.get('Privileged') or host.get('NetworkMode')=='host' or host.get('Devices') or host.get('Binds') or host.get('CapAdd'):raise ValueError('Configuração de isolamento divergente.')
    return obj

def volume():
    names=docker('volume','ls','--format','{{.Name}}').splitlines()
    if VOLUME not in names:docker('volume','create','--label',LABEL+'='+OWNER,VOLUME)
    if docker('volume','inspect','--format','{{index .Labels "io.ccs.managed"}}',VOLUME)!=OWNER:raise ValueError('Volume pertence a outra instalação.')

def occupied(port):
    with socket.socket() as s:
        try:s.bind(('127.0.0.1',port));return False
        except OSError:return True

def reachable(port):
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=.25):return True
    except OSError:return False

def valid_version(v):
    if not isinstance(v,str) or not re.fullmatch(r'[1-9]\d{0,2}\.\d{1,3}\.\d{1,3}',v):raise ValueError('Informe versão fixa X.Y.Z confirmada no registro oficial.')
    return v

def install(version):
    valid_version(version);local();obj=inspect_container()
    if obj:
        verify_owned(obj,version);volume();docker('start',NAME,timeout=60)
        return 'Instância gerenciada iniciada. Fluxos anteriormente publicados podem executar.'
    if occupied(PORT):raise ValueError('Porta 1881 ocupada; nada foi substituído.')
    volume()
    docker('run','-d','--name',NAME,'--label',LABEL+'='+OWNER,'--publish','127.0.0.1:1881:1880','--mount','type=volume,source='+VOLUME+',target=/data','--security-opt','no-new-privileges=true','--cap-drop','ALL','--memory','1024m','--pids-limit','256',IMAGE+':'+version,timeout=900)
    return 'Container criado. Confira estado e configure autenticação no Node-RED antes de importar qualquer fluxo.'

def stop():
    local();obj=inspect_container()
    if not obj:raise ValueError('Instância CCS não encontrada.')
    verify_owned(obj)
    docker('stop',NAME,timeout=60);return 'Instância gerenciada parada; volume preservado.'

def start_job(action,v=None):
    with LOCK:
        if JOB['state']=='running':raise ValueError('Operação em andamento.')
        JOB.update(state='running',message='Operação solicitada.')
    def work():
        try:r={'state':'done','message':install(v) if action=='install' else stop()}
        except Exception as e:r={'state':'error','message':str(e) if isinstance(e,ValueError) else 'Falha interna; revise o ambiente.'}
        with LOCK:JOB.update(r)
    threading.Thread(target=work,daemon=True).start()
    return {'state':'running','message':'Use Atualizar diagnóstico para acompanhar.'}

def diagnostic():
    data={'os':platform.system(),'architecture':platform.machine(),'tools':{k:bool(shutil.which(k)) for k in ('docker','node','npm','python','git')},'ports':{str(p):reachable(p) for p in (5678,5679,1880,1881)},'note':'Porta acessível não identifica nem homologa um serviço.'}
    try:
        version=local();obj=inspect_container();data['docker']={'available':True,'version':version,'managed':bool(obj),'running':bool(obj and obj.get('State',{}).get('Running'))}
        if obj:verify_owned(obj);data['docker']['image']=obj['Config']['Image']
    except (ValueError,KeyError,IndexError,TypeError):data['docker']={'available':False,'message':'Docker local indisponível ou instalação divergente. Revise manualmente.'}
    with LOCK:data['job']=dict(JOB)
    return data

def handle(action,b):
    if action=='v28_diagnose':return diagnostic()
    if b.get('confirmed') is not True:raise ValueError('Confirmação explícita obrigatória.')
    if action=='v28_install':
        if b.get('licenseReviewed') is not True:raise ValueError('Revise termos e licenças da versão.')
        return start_job('install',valid_version(b.get('version')))
    if action=='v28_stop':return start_job('stop')
    raise ValueError('Operação desconhecida.')
