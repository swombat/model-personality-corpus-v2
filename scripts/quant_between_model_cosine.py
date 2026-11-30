"""Between-model freeflow cosine for the quant ladder (same vectoriser as compile_full_quant_report.py).

Prints the BF16 x BF16 matrix across models, then for every arm its mean cosine to its own model's
BF16 arms against its best cosine to any other model's BF16 arm. Run from the repo root; needs scikit-learn.
"""
import json,glob,os,re,collections,sys
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
D='data/traces_freeflow/'
arms={}
for d in sorted(glob.glob(D+'freeflow_exp-quant-*')):
    name=os.path.basename(d)[len('freeflow_exp-quant-'):].split('-llamacpp')[0]
    ts={}
    for f in sorted(glob.glob(d+'/*.json')):
        o=json.load(open(f))
        t=o.get('result') or ''
        if t.strip() and not isinstance(o.get('error'),str): ts[os.path.basename(f)]=t
    arms[name]=ts
names=list(arms)
vec=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),min_df=2,max_features=200000,sublinear_tf=True,norm="l2")
X=vec.fit_transform(["\n\n".join(arms[n].values()) for n in names])
S=cosine_similarity(X)
bf=[n for n in names if 'bf16-r' in n]
print('BF16 x BF16 (pooled-doc, Reed method)')
print(' '*28+' '.join(f'{i:>5}' for i in range(len(bf))))
for i,a in enumerate(bf):
    print(f'{i:2} {a:25}', ' '.join(f'{S[names.index(a),names.index(b)]:.3f}' for b in bf))
fam=lambda n: re.sub(r'-(bf16|q\d|iq\d).*','',n)
# for each non-bf16 arm: cos to own bf16 mean vs max cos to other-model bf16
print('\narm: own-bf16 mean | best other-model bf16')
for n in names:
    own=[S[names.index(n),names.index(b)] for b in bf if fam(b)==fam(n) and b!=n]
    oth=[(S[names.index(n),names.index(b)],fam(b)) for b in bf if fam(b)!=fam(n)]
    print(f'{n:38} n={len(arms[n]):3} own={np.mean(own):.3f} other={max(oth)[0]:.3f} ({max(oth)[1]})')
