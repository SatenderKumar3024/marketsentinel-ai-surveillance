"""End-to-end synthetic pipeline with measured local processing durations."""
from collections import deque
from time import perf_counter_ns
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from .exchange import Book, generate, INSTRUMENTS
from .security import Ingest, Ledger, signed, public, verify
from .detection import RULE_NAMES, rules, VERSION

def run(detector, seed, instrument, scenario, n=120):
    source = Ed25519PrivateKey.generate()
    ingest = Ingest(source.public_key())
    ledger = Ledger()
    book, history = Book(), deque(maxlen=30)
    rows, incidents = [], []
    def process(packet, label):
        start = perf_counter_ns()
        status = ingest.validate(packet)
        e = packet["event"]
        score, components, indicators, explanation = None, {}, [], []
        features = None
        if status == "OK":
            try:
                book.apply(e)
            except ValueError:
                status = "BOOK_REJECTED"
            if status == "OK":
                ingest.expected += 1
                history.append(e)
                features = book.features(e,history)
                indicators = [name for name,flag in zip(RULE_NAMES,rules([features])[0]) if flag]
                if scenario == "model_failure" and e["seq"]%17 == 0:
                    status = "MODEL_UNAVAILABLE"
                else:
                    components = {k:float(v[0]) for k,v in detector.scores([features]).items()}
                    score = components["hybrid"]
                    if score >= detector.threshold:
                        explanation = detector.explain(features)
        latency = (perf_counter_ns()-start)/1e6
        levels = book.levels()
        b,a = levels["BUY"],levels["SELL"]
        alert = status != "OK" or (score is not None and score >= detector.threshold)
        row = dict(id=len(rows)+1,event=e,status=status,label=label,score=score,components=components,
                   features=features,indicators=indicators,explanation=explanation,latency_ms=latency,
                   alert=alert,levels=levels,spread=a[0][0]-b[0][0] if a and b else None,
                   mid=(a[0][0]+b[0][0])/2 if a and b else None,version=VERSION)
        row["evidence"] = ledger.append({"packet":packet,"decision":{k:row[k] for k in ("id","status","score","indicators","alert","version")}})
        rows.append(row)
        if alert:
            # Group contiguous alerts for same account and category within five accepted sequence units.
            category = status if status != "OK" else "SURVEILLANCE_INDICATOR"
            recent = next((i for i in reversed(incidents) if i["account"]==e.get("account") and i["category"]==category and row["id"]-i["events"][-1]<=5),None)
            if recent:
                recent["events"].append(row["id"])
            else:
                incidents.append(dict(id="INC-%03d"%(len(incidents)+1),category=category,
                    account=e.get("account","unknown"),instrument=instrument,
                    severity="high" if status not in ("OK","MODEL_UNAVAILABLE") else "review",
                    events=[row["id"]]))
    for e,label in generate(seed,n,instrument,scenario):
        packet = signed(source,e)
        if scenario=="integrity" and e["seq"] in (12,24,36,48):
            if e["seq"]==12:
                altered = dict(packet,event=dict(e,qty=e["qty"]+1))
            elif e["seq"]==24:
                altered = signed(source,dict(e,source="unknown"))
            elif e["seq"]==36:
                altered = signed(source,dict(e,seq=e["seq"]+1))
            else:
                altered = signed(source,dict(e,qty=-1))
            process(altered,0)
        process(packet,label)
        if scenario=="duplicate" and e["seq"]%20==0:
            process(packet,0)
    checkpoint = ledger.checkpoint()
    key = public(ledger.key)
    assert verify(ledger.rows,checkpoint,key)
    return {"instrument":instrument,"tick":INSTRUMENTS[instrument][1],"scenario":scenario,
            "seed":seed,"rows":rows,"incidents":incidents,"ledger":ledger.rows,"checkpoint":checkpoint,
            "trusted_checkpoint_key":key,"source_public_key":public(source.public_key()),
            "threshold":float(detector.threshold)}
