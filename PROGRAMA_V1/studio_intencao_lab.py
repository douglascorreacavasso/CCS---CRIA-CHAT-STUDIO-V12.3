"""Experimental intent routing using an isolated, explicitly reviewed CCS graph."""
from collections import defaultdict,Counter
from difflib import SequenceMatcher
import math,re
import grafo
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z")

def _id(x):return isinstance(x,str) and ID.fullmatch(x) is not None

def rota(espaco,b):
    if b.get("laboratorio_sintetico") is not True or not _id(espaco):
        raise ValueError("Somente o laboratório sintético é permitido")
    question=b.get("pergunta"); rows=b.get("revisoes",[])
    if not isinstance(question,str) or not 1<=len(question.strip())<=240 or not isinstance(rows,list) or len(rows)>240:
        raise ValueError("Pergunta ou revisões inválidas")
    q=grafo.norm(question);qt=set(grafo.termos(question));graph=grafo.vazio();approved=[];seen=set()
    for r in rows:
        if not isinstance(r,dict) or r.get("espaco")!=espaco:continue
        if r.get("consentido") is not True or r.get("revisado") is not True:continue
        ids=[r.get(k) for k in ("intencao","resposta_id","conversa")]
        msg=r.get("frase")
        if not all(map(_id,ids)) or not isinstance(msg,str) or not 1<=len(msg.strip())<=240:raise ValueError("Registro revisado inválido")
        intent,answer,conversation=ids;key=(conversation,grafo.norm(msg),intent,answer)
        if key in seen:continue
        seen.add(key);grafo.ensinar(graph,msg,intent);approved.append((msg,intent,answer,conversation))
    answer_ids=defaultdict(set);convs=defaultdict(set)
    for _,i,a,c in approved: answer_ids[i].add(a);convs[i].add(c)
    def result(i,score,reason):
        return {"schema":"ccs-rota-lab/1","intencao":i,"resposta_id":next(iter(answer_ids[i])) if i else None,
                "escore":round(score,4),"abster":i is None,"criterio":reason,"sem_envio":True}
    # Exact conflicting verified evidence cannot be overridden by the model.
    exact={i for msg,i,a,c in approved if grafo.norm(msg)==q}
    if len(exact)>1:return result(None,0,"revisoes_conflitantes")
    if exact:
        i=next(iter(exact))
        return result(i,1,"frase_revisada") if len(answer_ids[i])==1 else result(None,0,"respostas_conflitantes")
    if not qt or len(convs)<2:return result(None,0,"contexto_insuficiente")
    weights=defaultdict(Counter);df=Counter()
    for e in graph["arestas"].values():
        if e["rel"]!="fala_por" or not e["de"].startswith("termo:"):continue
        term=e["de"][6:];intent=e["para"][9:]
        weights[intent][term]=min(4,e["peso"]);df[term]+=1
    tips=[]
    for i in convs:
        common=set(weights[i])&qt
        overlap=sum((math.log((len(convs)+1)/(df[t]+1))+1)*min(1,weights[i][t]/2) for t in common)
        total=sum(math.log((len(convs)+1)/(df[t]+1))+1 for t in qt)
        lexical=overlap/total if total else 0
        phrase=max((SequenceMatcher(None,q,grafo.norm(msg)).ratio() for msg,j,_,_ in approved if j==i),default=0)
        tips.append((.75*lexical+.25*phrase,i,len(common)))
    tips.sort(reverse=True)
    score,i,m=tips[0];margin=score-tips[1][0]
    # Mixed exclusive cues are ambiguous even when one class wins a raw score.
    if any(any(df[t]==1 for t in set(weights[j])&qt) for j in convs if j!=i):
        return result(None,0,"intencoes_misturadas")
    if score<.43 or margin<.17 or m<2 or len(convs[i])<2:return result(None,0,"evidencia_ou_margem_insuficiente")
    if len(answer_ids[i])!=1:return result(None,0,"respostas_conflitantes")
    return result(i,score,"arestas_de_termos_revisados")
