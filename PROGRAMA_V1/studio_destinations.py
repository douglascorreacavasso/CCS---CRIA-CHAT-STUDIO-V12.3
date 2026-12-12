"""Additional standalone export targets; adapters remain experimental until external validation."""
import json,shutil,os
from pathlib import Path

def extend(em):
 def write(p,n,x):em.escrever(str(Path(p)/n),x if isinstance(x,str) else json.dumps(x,ensure_ascii=False,indent=2))
 def base(p,chat,pub):
  from studio_contract import portable,SCHEMA
  write(p,'fluxo.ccb.json',portable(chat));write(p,'ccb.schema.json',SCHEMA);write(p,'lexico.json',pub['frases_aprendidas']);return ['fluxo.ccb.json','ccb.schema.json','lexico.json']
 def ccb(chat,pub,p):
  a=base(p,chat,pub);write(p,'LEIA-ME.md','# Projeto portátil CCB v1\nImporte no Studio; revise dados e execute novas provas. Não inclui grafo interno.');return a+['LEIA-ME.md']
 def wordpress(chat,pub,p):
  a=em.emitir_site(chat,pub,p);name='criachat-'+chat['id']+'.js';write(p,'criachat.php',"<?php\n/* Plugin Name: Cria Chat Studio - "+chat['id']+" */\nif (!defined('ABSPATH')) exit;\nadd_action('wp_enqueue_scripts', function(){ wp_enqueue_script('criachat-"+chat['id']+"',plugins_url('"+name+"',__FILE__),array(),'"+str(pub['versao'])+"',true); });\n");write(p,'LEIA-ME.md','# WordPress\nInstale o ZIP como plugin em ambiente de teste. O widget usa somente o motor próprio. Não homologado em WordPress real.');return a+['criachat.php']
 def docker(chat,pub,p):
  em._nucleo(p,pub);shutil.copy(Path(em.MOD)/'servidor_site.js',Path(p)/'servidor.js');write(p,'Dockerfile','FROM node:22-bookworm-slim\nWORKDIR /app\nCOPY --chown=node:node . .\nRUN chown node:node /app\nUSER node\nEXPOSE 8080\nCMD ["node","servidor.js"]\n');write(p,'compose.yaml','services:\n  chatbot:\n    build: .\n    ports:\n      - "127.0.0.1:8080:8080"\n    environment:\n      PORTA: "8080"\n');write(p,'LEIA-ME.md','# Docker Compose\nProtótipo de servidor local. Execute docker compose up --build em ambiente de teste. Não exponha publicamente sem autenticação e revisão.');return ['Dockerfile','compose.yaml','servidor.js','motor.js','nucleo_servidor.js','dados_chat.json','package.json','LEIA-ME.md']
 def assembly(kind):
  def fn(chat,pub,p):
   a=base(p,chat,pub);write(p,'LEIA-ME.md',f'# {kind} — pacote de montagem\nUse o fluxo CCB como referência de construção manual. Não é arquivo nativo importável nem integração homologada. Não contém código da plataforma.');return a+['LEIA-ME.md']
  return fn
 def telegram(chat,pub,p):
  em._nucleo(p,pub);shutil.copy(Path(em.MOD)/'telegram_servidor.js',Path(p)/'servidor.js');write(p,'.env.exemplo','TELEGRAM_TOKEN=COLE_AQUI\n');write(p,'LEIA-ME.md','# Telegram experimental\nConfigure TELEGRAM_TOKEN no ambiente e execute node servidor.js (Node 22+). Polling de teste; valide em bot próprio. Não inclua o token no pacote.');return ['servidor.js','motor.js','nucleo_servidor.js','dados_chat.json','package.json','.env.exemplo','LEIA-ME.md']
 for k,name,fn in [('ccb','Formato aberto CCB',ccb),('wordpress','Plugin WordPress',wordpress),('docker','Docker Compose',docker),('telegram','Telegram Bot API',telegram),('botpress','Botpress — montagem',assembly('Botpress')),('typebot','Typebot — referência de montagem',assembly('Typebot')),('chatwoot','Chatwoot — referência de montagem',assembly('Chatwoot'))]:
  em.DESTINOS[k]={'nome':name,'icone':'📦'};em.FUNCOES[k]=fn;em.PASSOS_CURTOS[k]=['Leia LEIA-ME.md e valide em ambiente de teste.']
