"""Public-key verification and hash-linked audit evidence for a synthetic lab."""
import json
from hashlib import sha256
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from .exchange import INSTRUMENTS, KINDS

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)

def digest(s):
    return sha256(s.encode("utf-8")).hexdigest()

def public(key):
    return key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()

def signed(key, event):
    return {"event": dict(event), "signature": key.sign(canonical(event).encode()).hex()}

class Ingest:
    def __init__(self, trusted):
        self.trusted = trusted
        self.expected = 1

    def validate(self, packet):
        if not isinstance(packet,dict):
            return "MALFORMED"
        e = packet.get("event")
        fields = {"seq","instrument","source","kind","qty","time_ms","order","account","side","price"}
        if not isinstance(e, dict) or set(e) != fields:
            return "MALFORMED"
        if any(type(e[k]) is not int or not 0 < e[k] <= 10**9 for k in ("seq","qty","time_ms","price")):
            return "MALFORMED"
        if any(not isinstance(e[k], str) or not 0 < len(e[k]) <= 32 for k in ("source","instrument","kind","order","account","side")):
            return "MALFORMED"
        if e["kind"] not in KINDS or e["side"] not in ("BUY","SELL") or e["instrument"] not in INSTRUMENTS:
            return "MALFORMED"
        if e["source"] != "exchange-sim":
            return "UNAUTHORIZED_SOURCE"
        try:
            self.trusted.verify(bytes.fromhex(packet["signature"]), canonical(e).encode())
        except (InvalidSignature, ValueError, TypeError, KeyError):
            return "INVALID_SIGNATURE"
        if e["seq"] < self.expected:
            return "DUPLICATE"
        if e["seq"] > self.expected:
            return "SEQUENCE_GAP"
        return "OK"

class Ledger:
    def __init__(self, checkpoint_key=None):
        self.rows = []
        self.key = checkpoint_key or Ed25519PrivateKey.generate()

    def append(self, record):
        prev = self.rows[-1]["hash"] if self.rows else "0"*64
        body = canonical({"index":len(self.rows), "prev":prev, "record":record})
        self.rows.append({"body":body, "hash":digest(body)})
        return len(self.rows)-1

    def checkpoint(self):
        payload = canonical({"count":len(self.rows), "head":self.rows[-1]["hash"] if self.rows else "0"*64})
        return {"body":payload, "signature":self.key.sign(payload.encode()).hex(),
                "public_key":public(self.key)}

def verify(rows, checkpoint, trusted_key):
    try:
        prev = "0"*64
        for i, row in enumerate(rows):
            body = json.loads(row["body"])
            if type(body["index"]) is not int or body["index"] != i or body["prev"] != prev or digest(row["body"]) != row["hash"]:
                return False
            prev = row["hash"]
        payload = json.loads(checkpoint["body"])
        if not isinstance(payload, dict) or type(payload.get("count")) is not int or payload != {"count":len(rows), "head":prev}:
            return False
        if checkpoint["public_key"] != trusted_key:
            return False
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(trusted_key)).verify(
            bytes.fromhex(checkpoint["signature"]), checkpoint["body"].encode())
        return True
    except (KeyError, TypeError, ValueError, InvalidSignature, AttributeError, IndexError, RecursionError):
        return False
