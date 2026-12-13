"""Hybrid models trained only on independent synthetic sessions."""
import numpy as np
from sklearn.ensemble import IsolationForest, GradientBoostingClassifier
from sklearn.metrics import average_precision_score, precision_recall_curve, confusion_matrix, auc
from .exchange import generate, feature_rows

FEATURES = ["event quantity", "recent account cancel fraction", "recent account activity count",
            "absolute depth imbalance", "spread in ticks", "recent account execution fraction",
            "last five account event count", "sequence gap to prior account event",
            "recent mean account event quantity", "recent account add fraction"]
VERSION = "hybrid-2"

def partition(seed, size=240):
    out = []
    for session in range(4):
        for j, scenario in enumerate(("normal","unusual_activity","account_link","regime_shift")):
            out.extend(feature_rows(generate(seed+session*10+j, size, scenario=scenario)))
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
        self.forest = IsolationForest(n_estimators=48, random_state=seed, n_jobs=1).fit(x[y==0])
        self.boost = GradientBoostingClassifier(n_estimators=120, max_depth=3, random_state=seed).fit(x,y)
        raw = -self.forest.score_samples(vx)
        self.lo, self.hi = np.quantile(raw,[.05,.95])
        self.reference = np.median(x[y==0],axis=0)
        self.reference_iqr = np.quantile(x[y==0],.75,axis=0)-np.quantile(x[y==0],.25,axis=0)
        self.weights = (.3,.5,.2)
        parts = self.scores(vx)
        candidates = ((.3,.5,.2),(.15,.75,.1),(.1,.85,.05),(.2,.6,.2),(0.,1.,0.))
        best=(-1.,self.weights,.5)
        for weights in candidates:
            scores=sum(w*parts[k] for w,k in zip(weights,("isolation","boosting","rules")))
            for t in np.linspace(.10,.95,35):
                f=metrics(vy,scores,t)["f1"]
                if f>best[0]:
                    best=(f,weights,float(t))
        _,self.weights,self.threshold=best
        self.partition_sizes={"train":len(y),"validation":len(vy),"test":len(self.test_y)}

    def scores(self,x):
        x = np.atleast_2d(np.asarray(x,dtype=float))
        iso = np.clip((-self.forest.score_samples(x)-self.lo)/max(1e-9,self.hi-self.lo),0,1)
        gb = self.boost.predict_proba(x)[:,1]
        rule = rules(x).any(axis=1).astype(float)
        return {"isolation":iso, "boosting":gb, "rules":rule, "hybrid":self.weights[0]*iso+self.weights[1]*gb+self.weights[2]*rule}

    def explain(self,x):
        # Reference substitution effects on the actual hybrid output, NOT SHAP.
        x = np.asarray(x,dtype=float)
        baseline = self.scores(x)["hybrid"][0]
        variants = np.tile(x,(len(x),1))
        np.fill_diagonal(variants,self.reference)
        return [dict(feature=name,value=float(x[i]),reference=float(self.reference[i]),
                     effect=float(baseline-alt)) for i,(name,alt) in enumerate(zip(FEATURES,self.scores(variants)["hybrid"]))]

    def episode_metrics(self, score, threshold):
        total=detected=0
        for start in range(0,len(self.test_y),240):
            active=False
            hit=False
            for i in range(start,min(start+240,len(self.test_y))):
                if self.test_y[i]:
                    if not active:
                        total+=1
                        active=True
                        hit=False
                    hit=hit or score[i]>=threshold
                elif active:
                    detected+=int(hit)
                    active=False
            if active:
                detected+=int(hit)
        return {"episodes":total,"detected":detected,"recall":detected/max(1,total)}

    def evaluation(self):
        y = self.test_y
        scores = self.scores(self.test_x)
        result = {}
        for name,s in scores.items():
            t = self.threshold if name=="hybrid" else .5
            p, r, _ = precision_recall_curve(y,s)
            result[name] = {"metrics":dict(metrics(y,s,t),pr_auc=float(auc(r,p))),"episodes":self.episode_metrics(s,t),"pr":[[float(a),float(b)] for a,b in zip(r,p)],
                            "scores":s.tolist()}
        return {"labels":y.tolist(),"models":result,"threshold":float(self.threshold),
                "partition_sizes":self.partition_sizes,"weights":list(self.weights),
                "version":VERSION,"features":FEATURES,"reference":self.reference.tolist(),"reference_iqr":self.reference_iqr.tolist()}
