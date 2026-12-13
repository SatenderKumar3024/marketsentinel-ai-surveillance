"""Seeded defensive fixtures; no connectivity or live market manipulation logic."""
from dataclasses import dataclass, field
from random import Random
from collections import deque

INSTRUMENTS = {"GC-SIM": (23000, 0.1), "EQ-SIM": (10000, 0.01), "FX-SIM": (11000, 0.0001)}
SCENARIOS = ("normal", "unusual_activity", "account_link", "duplicate", "integrity", "model_failure", "load", "regime_shift")
KINDS = {"ADD", "MODIFY", "CANCEL", "TRADE"}

@dataclass
class Book:
    orders: dict = field(default_factory=dict)

    def apply(self, e):
        key = e["order"]
        kind = e["kind"]
        if kind == "ADD":
            if key in self.orders:
                raise ValueError("existing order")
            self.orders[key] = dict(e)
            return
        old = self.orders.get(key)
        if old is None or any(e[k] != old[k] for k in ("account", "side", "price", "instrument")):
            raise ValueError("unknown or inconsistent resting order")
        if kind == "CANCEL":
            if e["qty"] != old["qty"]:
                raise ValueError("cancel quantity mismatch")
            del self.orders[key]
        elif kind == "MODIFY":
            self.orders[key] = dict(e)
        elif kind == "TRADE":
            if e["qty"] > old["qty"]:
                raise ValueError("execution exceeds resting quantity")
            left = old["qty"] - e["qty"]
            if left:
                self.orders[key] = dict(old, qty=left)
            else:
                del self.orders[key]
        else:
            raise ValueError("unsupported kind")

    def levels(self):
        out = {"BUY": {}, "SELL": {}}
        for e in self.orders.values():
            side = out[e["side"]]
            side[e["price"]] = side.get(e["price"], 0) + e["qty"]
        return {side: [[p, q] for p, q in sorted(values.items(), reverse=side == "BUY")]
                for side, values in out.items()}

    def features(self, e, history):
        levels = self.levels()
        b, a = levels["BUY"], levels["SELL"]
        bq, aq = sum(x[1] for x in b), sum(x[1] for x in a)
        related = [x for x in history if x["account"] == e["account"]]
        n = len(related)
        return [float(e["qty"]), sum(x["kind"] == "CANCEL" for x in related) / max(1, n),
                float(n), abs(bq-aq)/max(1, bq+aq),
                float(a[0][0]-b[0][0]) if a and b else 0.,
                sum(x["kind"] == "TRADE" for x in related)/max(1,n),
                float(sum(x["account"]==e["account"] for x in list(history)[-5:])),
                float(e["seq"]-related[-2]["seq"]) if n>=2 else 31.,
                float(sum(x["qty"] for x in related))/max(1,n),
                float(sum(x["kind"]=="ADD" for x in related))/max(1,n)]

def generate(seed, n, instrument="GC-SIM", scenario="normal"):
    """Orders are non-crossing; executions consume referenced resting quantity.
    Labels describe injected test conditions, never proven abuse. No matching venue."""
    if instrument not in INSTRUMENTS or scenario not in SCENARIOS or not 1 <= n <= 20000:
        raise ValueError("invalid fixture request")
    rng = Random(seed)
    base, _ = INSTRUMENTS[instrument]
    book = Book()
    for i in range(1, n+1):
        abnormal = scenario in ("unusual_activity", "account_link") and i % 40 in range(20, 30)
        regime = scenario == "regime_shift" and i > n//2
        account = "A%02d" % rng.randrange(8)
        if abnormal and scenario == "account_link":
            account = "A00"
        existing = list(book.orders.values())
        if existing and (len(existing) > 28 or rng.random() < .48) and not abnormal:
            old = rng.choice(existing)
            kind = rng.choice(["CANCEL", "TRADE", "MODIFY"])
            qty = old["qty"] if kind == "CANCEL" else (rng.randint(1, old["qty"]) if kind == "TRADE" else rng.randint(1, 18))
            e = {k: old[k] for k in ("order", "account", "side", "price")}
        else:
            kind = "ADD"
            qty = rng.randint(28, 65) if abnormal and scenario == "unusual_activity" else rng.randint(1, 27 if regime else 20)
            side = rng.choice(["BUY", "SELL"])
            e = dict(order="O%05d" % i, account=account, side=side,
                     price=base + (-1 if side == "BUY" else 1)*rng.randint(1, 8))
        e.update(seq=i, instrument=instrument, source="exchange-sim", kind=kind,
                 qty=qty, time_ms=i*100)
        book.apply(e)
        yield e, int(abnormal)

def feature_rows(events):
    book, history = Book(), deque(maxlen=30)
    for e, label in events:
        book.apply(e)
        history.append(e)
        yield book.features(e, history), label
