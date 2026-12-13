"""Non-executable model snapshot and signed SHA-256 manifest."""
from hashlib import sha256
import json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from .security import canonical,public
from .detection import VERSION,FEATURES

def tree(est):
    t=est.tree_
    return {k:getattr(t,k).tolist() for k in ("children_left","children_right","feature","threshold","value","n_node_samples","weighted_n_node_samples")}

def model_bytes(detector):
    forest=detector.forest
    boost=detector.boost
    return canonical({"version":VERSION,"features":FEATURES,"weights":list(detector.weights),
        "threshold":detector.threshold,"reference":detector.reference.tolist(),
        "reference_iqr":detector.reference_iqr.tolist(),"scaling":[float(detector.lo),float(detector.hi)],
        "forest":{"trees":[tree(e) for e in forest.estimators_],"feature_indices":[f.tolist() for f in forest.estimators_features_],"max_samples":int(forest.max_samples_)},
        "boost":{"trees":[tree(e) for e in boost.estimators_.ravel()],"learning_rate":float(boost.learning_rate),"class_prior":boost.init_.class_prior_.tolist()}}).encode()

def signed_manifest(raw,key=None):
    key=key or Ed25519PrivateKey.generate()
    body=canonical({"algorithm":"SHA-256","sha256":sha256(raw).hexdigest(),"bytes":len(raw),"version":VERSION})
    return {"body":body,"signature":key.sign(body.encode()).hex(),"public_key":public(key)}

def verify_model(raw,manifest,trust_key):
    try:
        if manifest["public_key"]!=trust_key:
            return False
        if json.loads(manifest["body"])!={"algorithm":"SHA-256","sha256":sha256(raw).hexdigest(),"bytes":len(raw),"version":VERSION}:
            return False
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(trust_key)).verify(bytes.fromhex(manifest["signature"]),manifest["body"].encode())
        return True
    except (KeyError,ValueError,TypeError,InvalidSignature):
        return False

def write_artifacts(detector,out):
    raw=model_bytes(detector)
    manifest=signed_manifest(raw)
    if not verify_model(raw,manifest,manifest["public_key"]):
        raise RuntimeError("model snapshot verification failed")
    (out/"model-snapshot.json").write_bytes(raw)
    (out/"model-manifest.json").write_text(canonical(manifest),encoding="utf-8")
    return manifest
