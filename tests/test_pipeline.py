import unittest, copy, json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from marketsentinel.exchange import generate, Book, SCENARIOS
from marketsentinel.security import Ledger, verify, public, Ingest, signed
from marketsentinel.detection import Detector, metrics
from marketsentinel.pipeline import run
from marketsentinel.verify_export import verify_fixture

class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector=Detector(42)

    def test_reproducible_events_and_book(self):
        a=list(generate(1,200))
        self.assertEqual(a,list(generate(1,200)))
        book=Book()
        for e,_ in a:
            book.apply(e)
        self.assertTrue(all(v["qty"]>0 for v in book.orders.values()))
        self.assertEqual(book.levels(),book.levels())

    def test_ingest(self):
        key=Ed25519PrivateKey.generate()
        e=next(generate(1,1))[0]
        i=Ingest(key.public_key())
        self.assertEqual(i.validate(signed(key,e)),"OK")
        packet=signed(key,e)
        packet["event"]["qty"]+=1
        self.assertEqual(i.validate(packet),"INVALID_SIGNATURE")
        self.assertEqual(i.validate(signed(key,dict(e,seq=2))),"SEQUENCE_GAP")
        i.expected=2
        self.assertEqual(i.validate(signed(key,e)),"DUPLICATE")

    def test_evidence(self):
        l=Ledger()
        l.append({"x":1})
        l.append({"x":2})
        c=l.checkpoint()
        p=public(l.key)
        self.assertTrue(verify(l.rows,c,p))
        modified=copy.deepcopy(l.rows)
        modified[0]["body"]=modified[0]["body"].replace('"x":1','"x":9')
        self.assertFalse(verify(modified,c,p))
        self.assertFalse(verify(l.rows[:-1],c,p))
        self.assertFalse(verify(l.rows,c,"00"*32))

    def test_all_scenarios(self):
        for s in SCENARIOS:
            with self.subTest(s=s):
                x=run(self.detector,123,"GC-SIM",s,100)
                self.assertTrue(verify(x["ledger"],x["checkpoint"],x["trusted_checkpoint_key"]))
                self.assertEqual(len(x["rows"]),len(x["ledger"]))
                self.assertTrue(verify_fixture(x))
                modified=copy.deepcopy(x)
                modified["rows"][0]["status"]="ALTERED"
                self.assertFalse(verify_fixture(modified))
                for row,evidence in zip(x["rows"],x["ledger"]):
                    self.assertEqual(json.loads(evidence["body"])["record"]["display"],{k:v for k,v in row.items() if k!="evidence"})
                status={r["status"] for r in x["rows"]}
                if s=="integrity":
                    self.assertTrue({"INVALID_SIGNATURE","UNAUTHORIZED_SOURCE","SEQUENCE_GAP","MALFORMED"}<=status)
                if s=="duplicate":
                    self.assertIn("DUPLICATE",status)
                if s=="model_failure":
                    self.assertIn("MODEL_UNAVAILABLE",status)
                for row in x["rows"]:
                    if row["score"] is not None:
                        self.assertTrue(0<=row["score"]<=1)

    def test_model_metrics(self):
        e=self.detector.evaluation()
        self.assertEqual(len(e["labels"]),3840)
        self.assertAlmostEqual(sum(e["weights"]),1.0)
        self.assertEqual(len(e["features"]),10)
        for name,m in e["models"].items():
            v=m["metrics"]
            self.assertEqual(sum(v[k] for k in ("tp","tn","fp","fn")),3840)
            self.assertTrue(0<=v["average_precision"]<=1)
        v=metrics([0,1],[0,1],.5)
        self.assertEqual(v["f1"],1)
