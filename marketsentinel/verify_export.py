"""Verify an exported investigation fixture offline; optionally pin trusted key."""
import argparse
import json
from pathlib import Path
from .security import verify
from .incidents import correlate

def verify_fixture(fixture, trusted_key=None):
    try:
        rows, ledger=fixture["rows"], fixture["ledger"]
        key=trusted_key or fixture["trusted_checkpoint_key"]
        if len(rows)!=len(ledger) or not verify(ledger,fixture["checkpoint"],key):
            return False
        for i,(row,record) in enumerate(zip(rows,ledger)):
            display=json.loads(record["body"])["record"]["display"]
            if row.get("evidence")!=i or display!={k:v for k,v in row.items() if k!="evidence"}:
                return False
        if any(r['event']['instrument']!=fixture['instrument'] for r in rows):
            return False
        return fixture['incidents']==correlate(rows,fixture['instrument'])
    except (KeyError,TypeError,ValueError):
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
