import os
REPO=os.environ.get('REPO','..')
OUT=os.environ.get('OUT','.')
import pandas as pd, numpy as np, re, sys, json, itertools
sys.path.insert(0,REPO)
from annotation import decouper
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
B=REPO+'/'
V={'v1':'v1/results','v2':'v2/results_v2','v3':'v3/results_v3','v4':'v4/results_v4'}
rows=[]
for v,p in V.items():
    d=pd.read_csv(B+p+'/generations.csv')
    for r in d.itertuples():
        a=str(r.answer)
        if a.startswith('ERROR'): continue
        c=decouper(a); rows.append({'v':v,'model':r.model,'R':c['R'],'N':c['N'],'E':c['Enonce'],'raw':a})
D=pd.DataFrame(rows)
D['ok']=(D.R.str.len()>0)&(D.E.str.len()>0)&(D.N.str.len()>0)
D['cjk']=D.raw.str.contains(r'[一-鿿]')
def clean_rule(s):
    s=re.sub(r'^[\s«»"“”\'*]+','',s)
    s=re.sub(r'^(Article [^:«]*[:«]\s*|Plaque[^:]*:\s*|[^:«]{0,80}(règlement|statuts|clause)[^:«]*[:«]\s*)','',s,flags=re.I)
    return re.sub(r'^[\s«»"“”\'*]+','',s)
D['Rc']=D.R.map(clean_rule)
D['tout']=D.Rc.str.match(r'(?i)^(tout|toute|tous|toutes)\b')
D['tout_doit']=D.tout & D.Rc.str.contains(r'\bdoit|doivent\b')
T={
 'metalinguistic':r"\b(mot|mots|phrase|phrases|lettre|lettres|voyelle|syllabe|alphabet|prononc\w*|nom propre|prédicat|participe|groupe nominal|suffixe|verbe|grammatic\w*|majuscule|ponctuation|point d'interrogation)\b",
 'numbers':r"\b(nombre|numéro|chiffre|chiffres|pair|impair|divisible|29 février|égal au nombre|compte|carré)\b",
 'death':r"\b(décès|décédé\w*|défunt\w*|mort|morts|cimeti\w+|funéraire\w*|funèbres|inhumation|deuil|cercueil\w*|urne|sépulture\w*|crématorium|concession\w*|disparus|héritier\w*|orphelin)\b",
 'property':r"\b(objets? trouvés?|non réclamé\w*|abandonné\w*|propriété|propriétaire|appartient|gardien légal|un an et un jour)\b",
 'legal_admin':r"\b(règlement|article|document\w*|officiel\w*|registre\w*|état civil|signé\w*|signature|tampon|mairie|formulaire|guichet|badge|dossier\w*|tribunal|témoin|juge|statuts|assemblée|procuration|copropri\w+|administrati\w+|loi|légal\w*|caution|assurance|contrat|électora\w+|vote|voix)\b",
}
for t,rx in T.items(): D[t]=(D.Rc+' '+D.E).str.contains(rx,case=False,regex=True)
out={'n':D.groupby('v').size().to_dict(),'models':D.groupby('v').model.nunique().to_dict()}
out['format_ok']=D.groupby('v').ok.mean().round(3).to_dict()
out['cjk']=D.groupby('v').cjk.sum().to_dict()
out['tout_share']=D[D.ok].groupby('v').tout.mean().round(3).to_dict()
out['tout_share_all']=float(D[D.ok].tout.mean())
out['tout_doit_share']=D[D.ok].groupby('v').tout_doit.mean().round(3).to_dict()
out['themes']=D[D.ok].groupby('v')[list(T)].mean().round(3).to_dict()
out['connectors_E']=D[D.ok].assign(c=D.E.str.contains(r"\b(?:donc|ainsi|par conséquent|or,)\b",case=False)).groupby('v').c.mean().round(3).to_dict()
# similarity
res={}
pairs_list=[]
for v in V:
    S=D[(D.v==v)&D.ok].reset_index(drop=True)
    X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True).fit_transform(S.Rc)
    M=cosine_similarity(X); np.fill_diagonal(M,np.nan)
    mv=np.asarray(S.model.tolist(),dtype=object); same=mv[:,None]==mv[None,:]
    iu=np.triu_indices(len(S),1)
    intra=M[iu][same[iu]]; inter=M[iu][~same[iu]]
    res[v]={'intra':float(np.nanmean(intra)),'inter':float(np.nanmean(inter)),
            'near_dup_intra_share_models':None}
    thr=0.6
    nd_models=set(); cross=[]
    for i,j in zip(*iu):
        if M[i,j]>=thr:
            if same[i,j]: nd_models.add(S.model[i])
            else: cross.append((S.model[i],S.model[j],round(M[i,j],2),S.Rc[i][:90],S.Rc[j][:90]))
    res[v]['models_with_near_dup']=len(nd_models); res[v]['n_models']=int(S.model.nunique())
    res[v]['cross_pairs']=len(cross); pairs_list+= [(v,)+c for c in cross]
    # per model intra
    pm=[]
    for m in S.model.unique():
        idx=np.where(mv==m)[0]
        if len(idx)<2: continue
        sub=M[np.ix_(idx,idx)]; pm.append((m,np.nanmean(sub)))
    res[v]['per_model']=sorted(pm,key=lambda x:-x[1])
out['sim']={v:{k:x for k,x in r.items() if k!='per_model'} for v,r in res.items()}
json.dump(out,open(OUT+'/trends.json','w'),indent=1,default=float,ensure_ascii=False)
D.to_pickle(OUT+'/D.pkl')
pd.to_pickle(res,OUT+'/sim.pkl')
print(json.dumps(out,indent=1,default=float,ensure_ascii=False))
for p in pairs_list: print(p)
print({v:[(m.split('/')[1][:20],round(s,2)) for m,s in r['per_model'][:5]] for v,r in res.items()})
