"""Exact single-reference Shapley attribution for a small hybrid model."""
from math import comb
import numpy as np

def shapley(detector,x):
    x=np.asarray(x,dtype=float)
    ref=detector.reference
    d=len(x)
    if d!=len(ref) or not 1<=d<=12:
        raise ValueError("unsupported feature count")
    masks=np.arange(1<<d,dtype=np.int64)
    inputs=np.where((masks[:,None]&(1<<np.arange(d)))!=0,x,ref)
    scores=detector.scores(inputs)["hybrid"]
    effects=[]
    for i in range(d):
        bit=1<<i
        without=masks[(masks&bit)==0]
        effects.append(float(sum((scores[m|bit]-scores[m])/(d*comb(d-1,int(m).bit_count())) for m in without)))
    return {"baseline":float(scores[0]),"score":float(scores[-1]),"values":effects,
            "coalitions":len(masks),"method":"exact single-reference Shapley"}
