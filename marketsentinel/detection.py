"""Hybrid models trained only on independent synthetic sessions."""
import numpy as np
from sklearn.ensemble import IsolationForest, GradientBoostingClassifier
from sklearn.metrics import average_precision_score, precision_recall_curve, confusion_matrix
from .exchange import generate, feature_rows

FEATURES = ["event quantity", "recent account cancel fraction", "recent account activity count",
            "absolute depth imbalance", "spread in ticks", "recent account execution fraction"]
VERSION = "hybrid-1"

def partition(seed, size=240):
    out = []
    for j, scenario in enumerate(("normal","unusual_activity","account_link","regime_shift")):
        out.extend(feature_rows(generate(seed+j, size, scenario=scenario)))
    x, y = zip(*out)
    return np.asarray(x, dtype=float), np.asarray(y, dtype=int)

def rules(x):
    x = np.asarray(x)
    return np.column_stack((x[:,0] > 28, x[:,1] > .65, x[:,2] > 10, x[:,3] > .92))

RULE_NAMES = ["large event quantity", "high recent cancellation fraction",
              "concentrated account activity", "extreme depth imbalance"]

def metrics(y, score, threshold):
    y = np.asarray(y)
    score = np.asarray(score)
    tn, fp, fn, tp = confusion_matrix(y, score >= threshold, labels=[0,1]).ravel()
    precision = tp/max(1,tp+fp)
    recall = tp/max(1,tp+fn)
    return dict(threshold=float(threshold), tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp),
                precision=float(precision), recall=float(recall),
                f1=float(2*precision*recall/max(1e-12,precision+recall)),
                fpr=float(fp/max(1,fp+tn)), average_precision=float(average_precision_score(y,score)))

class Detector:
    def __init__(self, seed=42):
        x, y = partition(seed)
        vx, vy = partition(seed+1000)
        self.test_x, self.test_y = partition(seed+2000)
        self.forest = IsolationForest(n_estimators=64, random_state=seed, n_jobs=1).fit(x[y==0])
        self.boost = GradientBoostingClassifier(n_estimators=80, max_depth=2, random_state=seed).fit(x,y)
        raw = -self.forest.score_samples(vx)
        self.lo, self.hi = np.quantile(raw,[.05,.95])
        self.reference = np.median(x[y==0],axis=0)
        scores = self.scores(vx)["hybrid"]
        self.threshold = float(max(np.linspace(.2,.9,29), key=lambda t: metrics(vy,scores,t)["f1"]))

    def scores(self,x):
        x = np.atleast_2d(np.asarray(x,dtype=float))
        iso = np.clip((-self.forest.score_samples(x)-self.lo)/max(1e-9,self.hi-self.lo),0,1)
        gb = self.boost.predict_proba(x)[:,1]
        rule = rules(x).any(axis=1).astype(float)
        return {"isolation":iso, "boosting":gb, "rules":rule, "hybrid":.3*iso+.5*gb+.2*rule}

    def explain(self,x):
        # Reference substitution effects on the actual hybrid output, NOT SHAP.
        x = np.asarray(x,dtype=float)
        baseline = self.scores(x)["hybrid"][0]
        variants = np.tile(x,(len(x),1))
        np.fill_diagonal(variants,self.reference)
        return [dict(feature=name,value=float(x[i]),reference=float(self.reference[i]),
                     effect=float(baseline-alt)) for i,(name,alt) in enumerate(zip(FEATURES,self.scores(variants)["hybrid"]))]

    def evaluation(self):
        y = self.test_y
        scores = self.scores(self.test_x)
        result = {}
        for name,s in scores.items():
            t = self.threshold if name=="hybrid" else .5
            p, r, _ = precision_recall_curve(y,s)
            result[name] = {"metrics":metrics(y,s,t),"pr":[[float(a),float(b)] for a,b in zip(r,p)],
                            "scores":s.tolist()}
        return {"labels":y.tolist(),"models":result,"threshold":float(self.threshold),
                "partition_sizes":{"train":960,"validation":960,"test":960},
                "version":VERSION,"features":FEATURES}
