import json,os,re,sys,tempfile,threading,unittest,urllib.error,urllib.request
from difflib import SequenceMatcher
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import grafo

FORMS={
 "horario":["horario abertura segunda loja","funcionamento abertura domingo horario","quando abertura atendimento loja"],
 "manual":["manual instalação versão guia","documentação instalar programa manual","guia configuração instalação programa"],
 "suporte":["estado incidente suporte técnico","consultar andamento protocolo suporte","atendimento status chamado suporte"]
}
HELD={
 "horario":["horario funcionamento loja sabado","abertura horario funcionamento feriado"],
 "manual":["guia instalação versão nova","documentação configuração manual aplicativo"],
 "suporte":["andamento chamado protocolo técnico","estado protocolo chamado incidente"]
}

def reviews(space):
    return [dict(espaco=space,conversa=f"treino_{i}_{k}",frase=msg,intencao=i,resposta_id=f"{space}_{i}",
                 revisado=True,consentido=True) for i,qs in FORMS.items() for k,msg in enumerate(qs)]

def baseline(text, rows):
    scores=sorted(((SequenceMatcher(None,grafo.norm(text),grafo.norm(r["frase"])).ratio(),r["intencao"]) for r in rows),reverse=True)
    top,i=scores[0]; runner=max((p for p,k in scores if k!=i),default=0)
    return i if top>=.43 and top-runner>=.07 else None

def run(tmp):
    with patch.dict(os.environ,{"CRIA_CHAT_DATA":str(tmp)}):
        import studio_server as studio
    with patch.object(studio,"ROOT",tmp):
        for sp in ("mesaA","mesaB"): (tmp/f"{sp}.json").write_text(json.dumps({"chat":{"id":sp}}))
        (tmp/"grafo_geral.json").write_text('{"canario":"não ler esta memória"}')
        orig={f.name:f.read_bytes() for f in tmp.iterdir()}
        srv=studio.ThreadingHTTPServer(("127.0.0.1",0),studio.Handler)
        worker=threading.Thread(target=srv.serve_forever,daemon=True);worker.start()
        rows=reviews("mesaA"); other=[dict(r,resposta_id="RESPOSTA_PRIVADA_B") for r in reviews("mesaB")]
        def api(q,examples=None,chat="mesaA",consent=True,token=True,route="intencao_lab"):
            url=f"http://127.0.0.1:{srv.server_port}/api/{route}"
            body=dict(chat=chat,pergunta=q,laboratorio_sintetico=consent,revisoes=examples if examples is not None else rows+other)
            hdr={"Content-Type":"application/json"}
            if token:hdr["X-Studio-Token"]=studio.TOKEN
            req=urllib.request.Request(url,data=json.dumps(body).encode(),headers=hdr)
            try:
                with urllib.request.urlopen(req,timeout=4) as response:return response.status,json.load(response)
            except urllib.error.HTTPError as exc:return exc.code,json.load(exc)
        hold=[]
        try:
            for expected,phrases in HELD.items():
                for q in phrases:
                    status,r=api(q);assert status==200,r
                    assert r["resposta_id"] in (None,"mesaA_"+expected),r
                    assert "RESPOSTA_PRIVADA" not in str(r) and r["sem_envio"]
                    hold.append(dict(esperado=expected,baseline=baseline(q,rows)==expected,candidato=r["intencao"]==expected))
            same_query="guia instalação versão nova"
            assert api(same_query,other)[1]["abster"]
            assert api("horario abertura manual protocolo")[1]["abster"]
            disabled=[dict(r,consentido=False) for r in rows]
            assert api(same_query,disabled)[1]["abster"]
            conflicting=rows+[dict(rows[0],conversa="nova",intencao="manual",resposta_id="mesaA_manual")]
            assert api(rows[0]["frase"],conflicting)[1]["abster"]
            assert api(same_query,chat="nao_existe")[0] in (400,404)
            assert api(same_query,consent=False)[0] in (400,403)
            assert api(same_query,token=False)[0]==403
            assert api(same_query,route="v8_graph")[0]==403
            assert orig=={f.name:f.read_bytes() for f in tmp.iterdir()}
        finally:srv.shutdown();srv.server_close();worker.join()
    return dict(treino_conversas=9,holdout_conversas=len(hold),baseline_fuzzy=sum(r["baseline"] for r in hold),
       candidato=sum(r["candidato"] for r in hold),linhas=hold,abstencao=True,isolamento=True,sem_envio=True,
       http_autenticado=True,arquivos_inalterados=True,dados="conversas sintéticas rotuladas")

class Lab(unittest.TestCase):
    def test_native_route(self):
        with tempfile.TemporaryDirectory() as tmp:self.assertGreaterEqual(run(Path(tmp))["candidato"],4)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:print(json.dumps(run(Path(tmp)),ensure_ascii=False,indent=2))
