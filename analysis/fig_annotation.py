"""Figure 1: (a) criterion profile per annotator, (b) per-model all-green rate, annotator vs annotator.
Reads benchmark_v1.csv and bench.json produced by bench.py."""
import os, json, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT=os.environ.get('OUT','.')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7.5,'axes.edgecolor':'#9a9a9a','axes.linewidth':0.6})
B=json.load(open(os.path.join(OUT,'bench.json'))); P=pd.read_csv(os.path.join(OUT,'benchmark_v1.csv'))
C=['1a Cadre nommable','1b Non résolu','2a Règle formulable','2b Monde consistant','3a Rigueur valide','3b Sans intérêt local','3c Productif']
lab=['Violated expectation','Unresolved','Rule recoverable','Consistent world','Valid inference','No one benefits','Further inference']
ch=[B['crit_mean'][c]['Charles'] for c in C]; ca=[B['crit_mean'][c]['Casanove'] for c in C]
ch.append(B['green_rate']['Charles']); ca.append(B['green_rate']['Casanove']); lab.append('ALL GREEN')
order=list(np.argsort([(a+b)/2 for a,b in zip(ch[:-1],ca[:-1])])[::-1])+[7]
BLUE,ORANGE='#257de0','#f47230'
fig,(a1,a2)=plt.subplots(1,2,figsize=(6.6,2.7),gridspec_kw={'width_ratios':[1.25,1]})
y=np.arange(len(order))[::-1]
for yi,i in zip(y,order):
    a1.plot([ch[i],ca[i]],[yi,yi],color='#c9c9c9',lw=2,zorder=1)
a1.scatter([ch[i] for i in order],y,color=BLUE,s=28,zorder=2,label='Annotator CP',edgecolor='white',lw=0.8)
a1.scatter([ca[i] for i in order],y,color=ORANGE,s=28,zorder=2,label='Annotator MdN',edgecolor='white',lw=0.8)
a1.axhline(0.5,color='#9a9a9a',lw=0.6,ls=':')
a1.set_yticks(y); a1.set_yticklabels([lab[i] for i in order]); a1.get_yticklabels()[-1].set_fontweight('bold')
a1.set_xlim(0,1.02); a1.set_xlabel('Share of the 117 outputs meeting the criterion')
a1.grid(axis='x',color='#e6e6e6',lw=0.6); a1.set_axisbelow(True); a1.tick_params(length=0)
for s in ['top','right','left']: a1.spines[s].set_visible(False)
a1.legend(frameon=False,loc='lower right',fontsize=7,handletextpad=0.2)
a1.set_title('(a) Criterion profile: same ordering ($\\rho$ = 0.93)',fontsize=8,loc='left')
rng=np.random.default_rng(3)
x=P.green_Ch.values; yv=P.green_Ca.values
jx=x+rng.uniform(-.025,.025,len(x)); jy=yv+rng.uniform(-.025,.025,len(x))
a2.plot([0,1],[0,1],color='#c9c9c9',lw=0.8,ls='--',zorder=0)
a2.scatter(jx,jy,s=22,color='#4b4b4b',alpha=0.75,edgecolor='white',lw=0.6)
names={m:m.split('/')[1] for m in P.model}
lbl={'anthropic/claude-fable-5.2':('Claude Fable 5.2',(6,-2)),'z-ai/glm-5.3':('GLM-5.3',(6,2)),
     'qwen/qwen3.8-max':('Qwen3.8-Max',(-4,-11)),'openai/gpt-6-astra':('GPT-6 Astra',(5,-10)),'openai/o3':('o3',(6,-3))}
for k,(m,(t,o)) in enumerate(lbl.items()):
    i=list(P.model).index(m); a2.annotate(t,(jx[i],jy[i]),xytext=o,textcoords='offset points',fontsize=6.5,color='#1f1f1f',ha='left' if o[0]>0 else 'right')
a2.text(0.055,0.05,'5 models at 0 for both',fontsize=6,va='bottom')
a2.set_xlim(-.06,1.06); a2.set_ylim(-.06,1.06); a2.set_aspect('equal')
a2.set_xlabel('All-green rate, annotator CP'); a2.set_ylabel('All-green rate, annotator MdN')
a2.grid(color='#eeeeee',lw=0.6); a2.set_axisbelow(True)
for s in ['top','right']: a2.spines[s].set_visible(False)
a2.set_title(f"(b) Per model: r = {B['model_r_green_annotators']:.2f}",fontsize=8,loc='left')
fig.tight_layout()
for e in ('pdf','png'): fig.savefig(os.path.join(OUT,f'fig_annotation.{e}'),dpi=300,bbox_inches='tight')
