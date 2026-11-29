import os
REPO=os.environ.get('REPO','..')
OUT=os.environ.get('OUT','.')
import pandas as pd, numpy as np, sys, json
sys.path.insert(0,REPO)
import constantes as K
from sklearn.metrics import cohen_kappa_score as ck
R=os.path.join(REPO,'v1/results/')
C=['1a Cadre nommable','1b Non résolu','2a Règle formulable','2b Monde consistant','3a Rigueur valide','3b Sans intérêt local','3c Productif']
a=pd.read_excel(R+'annotation_Charles.xlsx',sheet_name='Annotation')
b=pd.read_excel(R+'annotation_Casanove_mieux.xlsx',sheet_name='Annotation')
k=pd.read_excel(R+'annotation_Casanove_mieux.xlsx',sheet_name='Clés')
cat={m:g for g,ms in K.MODELES.items() for m in ms}
both=a[C].notna().all(axis=1)&b[C].notna().all(axis=1)
A=a[both].copy(); B=b[both].copy(); M=k[both].model.values
A['green']=(A[C].sum(axis=1)==7).astype(int); B['green']=(B[C].sum(axis=1)==7).astype(int)
B['abs']=b.loc[both,b.columns[-1]].values
out={}
out['n_items']=int(both.sum()); out['n_models']=int(len(set(M)))
out['green_rate']={'Charles':A.green.mean(),'Casanove':B.green.mean()}
out['green_both']=int((A.green&B.green).sum()); out['green_either']=int((A.green|B.green).sum())
out['kappa']={c:ck(A[c],B[c]) for c in C}; out['kappa']['all green']=ck(A.green,B.green)
out['raw_agree']={c:float((A[c]==B[c]).mean()) for c in C+['green']}
out['crit_mean']={c:{'Charles':A[c].mean(),'Casanove':B[c].mean()} for c in C}
# perceived absurdity (Casanove only, 0/1/2)
out['abs_dist']=B['abs'].value_counts().sort_index().to_dict()
def absrate(mask): x=B.loc[mask,'abs']; return {'n':int(mask.sum()),'mean':float(x.mean()),'share_ge1':float((x>=1).mean()),'share2':float((x==2).mean())}
out['abs_by_charles_green']={'green':absrate(A.green.values==1),'not':absrate(A.green.values==0)}
out['abs_by_cas_green']={'green':absrate(B.green.values==1),'not':absrate(B.green.values==0)}
# per-model benchmark (mean of the two annotators)
rows=[]
for m in sorted(set(M)):
    i=M==m
    d={'model':m,'group':cat[m],'n':int(i.sum())}
    for c in C+['green']: d[c]=(A.loc[i,c].mean()+B.loc[i,c].mean())/2
    d['green_Ch']=A.loc[i,'green'].mean(); d['green_Ca']=B.loc[i,'green'].mean(); d['abs_Ca']=B.loc[i,'abs'].mean()
    rows.append(d)
P=pd.DataFrame(rows).sort_values('green',ascending=False)
P.to_csv(OUT+'/benchmark_v1.csv',index=False)
out['model_r_green_annotators']=float(P.green_Ch.corr(P.green_Ca))
out['model_spearman_green_annotators']=float(P.green_Ch.corr(P.green_Ca,method='spearman'))
out['model_r_green_abs']=float(P.green.corr(P.abs_Ca))
reason={'ThinkingSansCode','ThinkingAvecCode','ReferencesHistoriques'}
P['reasoning']=P.group.isin(reason)
out['green_by_reasoning']=P.groupby('reasoning').green.mean().to_dict()
out['green_by_group']=P.groupby('group').green.mean().round(3).to_dict()
out['zero_green_models']=P[P.green==0].model.tolist()
out['top_models']=P.head(6)[['model','green','green_Ch','green_Ca']].round(2).values.tolist()
json.dump(out,open(OUT+'/bench.json','w'),indent=1,default=float,ensure_ascii=False)
print(json.dumps(out,indent=1,default=float,ensure_ascii=False))
print(P[['model','group','green','green_Ch','green_Ca','abs_Ca']].round(2).to_string())
