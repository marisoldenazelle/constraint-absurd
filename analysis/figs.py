import os
REPO=os.environ.get('REPO','..')
OUT=os.environ.get('OUT','.')
import pandas as pd, numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.edgecolor':'#9a9a9a','axes.linewidth':0.6})
BLUE=['#cce3fd','#9dc8f7','#6aabf1','#338ced','#2370cd','#1757ac','#0e3d7e']
cmap=LinearSegmentedColormap.from_list('b',['#f4f8fd']+BLUE)
P=pd.read_csv(OUT+'/benchmark_v1.csv')
reason={'ThinkingSansCode','ThinkingAvecCode','ReferencesHistoriques'}
C=['1a Cadre nommable','1b Non résolu','2a Règle formulable','2b Monde consistant','3a Rigueur valide','3b Sans intérêt local','3c Productif','green']
lab=['Violated expectation','Unresolved','Rule recoverable','Consistent world','Valid inference','No one benefits','Further inference','ALL GREEN']
P=P.sort_values(['green','3c Productif'],ascending=[True,True])
fig,ax=plt.subplots(figsize=(5.6,5.6))
Z=P[C].values
ax.imshow(Z,cmap=cmap,vmin=0,vmax=1,aspect='auto')
# white separators
for x in np.arange(-.5,len(C),1): ax.axvline(x,color='white',lw=1.2)
for y in np.arange(-.5,len(P),1): ax.axhline(y,color='white',lw=1.2)
ax.axvline(len(C)-1.5,color='white',lw=4)
for i,v in enumerate(P.green.values):
    ax.text(len(C)-1,i,f'{v:.2f}',ha='center',va='center',fontsize=7,color='white' if v>0.45 else '#1f1f1f')
ax.set_xticks(range(len(C))); ax.set_xticklabels(lab,fontsize=7,rotation=40,ha='left',rotation_mode='anchor')
ax.xaxis.tick_top()
names=[m.split('/')[1].replace(':free','').replace('-reasoning','') for m in P.model]
names=[n+(' *' if g in reason else '') for n,g in zip(names,P.group)]
ax.set_yticks(range(len(P))); ax.set_yticklabels(names,fontsize=7)
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
cb=fig.colorbar(ax.images[0],ax=ax,fraction=0.03,pad=0.02); cb.set_label('Share of outputs meeting the criterion',fontsize=7); cb.ax.tick_params(labelsize=7); cb.outline.set_visible(False)
fig.tight_layout()
for e in ('pdf','png'): fig.savefig(os.path.join(OUT,f'fig_benchmark.{e}'),dpi=300,bbox_inches='tight')

# Figure 2
T=json.load(open(OUT+'/trends.json')); S=json.load(open(OUT+'/perm.json'))
th=['metalinguistic','numbers','legal_admin','death','property']
thl=['Words, letters,\ngrammar','Numbers,\ncounting','Legal /\nadministrative','Death,\nfunerals','Lost or\nabandoned property']
vs=['v1','v2','v3','v4']
fig,(a1,a2)=plt.subplots(1,2,figsize=(6.6,2.6),gridspec_kw={'width_ratios':[1.35,1]})
M=np.array([[T['themes'][t][v] for v in vs] for t in th])
a1.imshow(M,cmap=cmap,vmin=0,vmax=1,aspect='auto')
for x in np.arange(-.5,4,1): a1.axvline(x,color='white',lw=1.2)
for y in np.arange(-.5,5,1): a1.axhline(y,color='white',lw=1.2)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        a1.text(j,i,f'{M[i,j]*100:.0f}%',ha='center',va='center',fontsize=7,color='white' if M[i,j]>0.45 else '#1f1f1f')
a1.set_xticks(range(4)); import pandas as _pd; _D=_pd.read_pickle(OUT+'/D.pkl'); _n=_D[_D.ok].groupby('v').size().to_dict(); a1.set_xticklabels([f'{v}\n(n={_n[v]})' for v in vs],fontsize=7)
a1.set_yticks(range(5)); a1.set_yticklabels(thl,fontsize=7); a1.tick_params(length=0)
for s in a1.spines.values(): s.set_visible(False)
a1.set_title('(a) Topic indicators by prompt version',fontsize=8,loc='left')
x=np.arange(4)
ia=[S[v]['intra'] for v in vs]; ie=[S[v]['inter'] for v in vs]
a2.plot(x,ia,'-o',color='#257de0',lw=2,ms=6,mec='white',mew=1.5,label='same model')
a2.plot(x,ie,'-o',color='#f47230',lw=2,ms=6,mec='white',mew=1.5,label='different models')
a2.text(3.12,ia[-1],'same model',va='center',fontsize=7,color='#1f1f1f'); a2.text(3.12,ie[-1],'different\nmodels',va='center',fontsize=7,color='#1f1f1f')
a2.set_xticks(x); a2.set_xticklabels(vs); a2.set_xlim(-.3,3.9); a2.set_ylim(0,0.16)
a2.set_ylabel('Mean pairwise similarity',fontsize=7); a2.grid(axis='y',color='#e6e6e6',lw=0.6); a2.set_axisbelow(True)
for s in ['top','right']: a2.spines[s].set_visible(False)
a2.legend(frameon=False,fontsize=7,loc='lower left')
a2.set_title('(b) Similarity between outputs',fontsize=8,loc='left')
fig.tight_layout()
for e in ('pdf','png'): fig.savefig(os.path.join(OUT,f'fig_tendencies.{e}'),dpi=300,bbox_inches='tight')
