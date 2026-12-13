"""Verify an exported investigation fixture offline; optionally pin trusted key."""
import argparse
import json
import math
from pathlib import Path
from .security import verify
from .incidents import correlate

def same_json(a, b):
    """Compare JSON values without confusing booleans and numbers.

    Browser exports may normalize an integral float to an integer.
    Accept that numeric equivalence, but never boolean/numeric coercion.
    """
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if type(a) in (int, float) and type(b) in (int, float):
        return (type(a) is int or math.isfinite(a)) and (type(b) is int or math.isfinite(b)) and a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same_json(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same_json(x, y) for x, y in zip(a, b))
    return a == b

def verify_fixture(fixture, trusted_key=None):
    try:
        rows, ledger=fixture["rows"], fixture["ledger"]
        key=trusted_key or fixture["trusted_checkpoint_key"]
        if not isinstance(rows, list) or not isinstance(ledger, list) or len(rows)!=len(ledger) or not verify(ledger,fixture["checkpoint"],key):
            return False
        for i,(row,record) in enumerate(zip(rows,ledger)):
            display=json.loads(record["body"])["record"]["display"]
            if not isinstance(row, dict) or type(row.get("evidence")) is not int or row["evidence"]!=i or not same_json(display,{k:v for k,v in row.items() if k!="evidence"}):
                return False
        if any(r['event']['instrument']!=fixture['instrument'] for r in rows):
            return False
        return same_json(fixture['incidents'],correlate(rows,fixture['instrument']))
    except (KeyError,TypeError,ValueError,AttributeError,IndexError,RecursionError,OverflowError):
        return False

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("--trusted-key",help="Independently obtained Ed25519 public key in hex")
    a=p.parse_args()
    try:
        data=json.loads(a.file.read_text(encoding="utf-8"))
        ok=verify_fixture(data.get("fixture",data),a.trusted_key)
    except (OSError,ValueError,TypeError,AttributeError):
        ok=False
    print("PASS: signed fixture and displayed rows match" if ok else "FAIL: fixture verification failed")
    if ok and not a.trusted_key:
        print("WARNING: trust key came from export; independent authenticity not established.")
    print("Analyst notes and dispositions are not signed by the fixture checkpoint.")
    raise SystemExit(0 if ok else 1)

if __name__=="__main__":
    main()
