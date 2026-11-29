"""Same-model vs different-model similarity (char 3-5-grams on rule + statement) and permutation test.
Writes perm.json used by figs.py. Requires D.pkl from trends.py."""
import os, json, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
OUT=os.environ.get('OUT','.'); D=pd.read_pickle(os.path.join(OUT,'D.pkl')); rng=np.random.default_rng(0); res={}
for v in ['v1','v2','v3','v4']:
    S=D[(D.v==v)&D.ok].reset_index(drop=True)
    X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True).fit_transform((S.Rc+' '+S.E).tolist())
    M=cosine_similarity(X); iu=np.triu_indices(len(S),1); m=M[iu]; lab=np.array(S.model.tolist(),dtype=object)
    def stat(l):
        same=(l[:,None]==l[None,:])[iu]; return m[same].mean(), m[~same].mean()
    a,b=stat(lab); null=[np.subtract(*stat(rng.permutation(lab))) for _ in range(2000)]
    res[v]={'intra':float(a),'inter':float(b),'ratio':float(a/b),'p':float((np.sum(np.array(null)>=a-b)+1)/2001)}
json.dump(res,open(os.path.join(OUT,'perm.json'),'w'),indent=1); print(res)
