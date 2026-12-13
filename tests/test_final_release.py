import copy,json,tempfile,unittest
from pathlib import Path
import numpy as np
from marketsentinel.detection import Detector
from marketsentinel.explain import shapley
from marketsentinel.artifacts import model_bytes,signed_manifest,verify_model
from marketsentinel.pipeline import run
from marketsentinel.casebook import CaseBook
from marketsentinel.verify_export import verify_fixture

class FinalReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector=Detector(42)
        cls.fixture=run(cls.detector,42,"GC-SIM","integrity",100,detailed=True)
    def test_shapley_efficiency(self):
        d=self.detector
        a=shapley(d,d.test_x[25])
        self.assertEqual(a["coalitions"],1024)
        self.assertAlmostEqual(a["baseline"]+sum(a["values"]),a["score"],places=10)
        self.assertAlmostEqual(a["score"],d.scores(d.test_x[25])["hybrid"][0],places=10)
    def test_episode_metrics(self):
        d=self.detector
        a=d.episode_metrics(np.ones(len(d.test_y)),.5)
        self.assertGreater(a["episodes"],0)
        self.assertEqual(a["detected"],a["episodes"])
        self.assertEqual(d.episode_metrics(np.zeros(len(d.test_y)),.5)["detected"],0)
    def test_model_tamper(self):
        raw=model_bytes(self.detector)
        m=signed_manifest(raw)
        self.assertTrue(verify_model(raw,m,m["public_key"]))
        self.assertFalse(verify_model(raw+b" ",m,m["public_key"]))
        self.assertFalse(verify_model(raw,m,"00"*32))
    def test_incident_tamper(self):
        f=copy.deepcopy(self.fixture)
        f["incidents"][0]["category"]="ALTERED"
        self.assertFalse(verify_fixture(f))
    def test_durable_role_casebook(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"cases.sqlite3"
            viewer="viewer-"+"v"*32
            analyst="analyst-"+"a"*32
            b=CaseBook(path,viewer,analyst)
            head=b.register(self.fixture)
            self.assertIsNone(b.authorize(""))
            self.assertIsNone(b.authorize("Bearer "+viewer,True))
            self.assertEqual(b.authorize("Bearer "+viewer),"viewer")
            self.assertEqual(b.authorize("Bearer "+analyst,True),"analyst")
            inc=self.fixture["incidents"][0]["id"]
            with self.assertRaises(PermissionError):
                b.record(head,inc,"Escalated","test","viewer")
            b.record(head,inc,"Escalated","test","analyst")
            b.close()
            b=CaseBook(path,viewer,analyst)
            self.assertEqual(b.reviews(head,"viewer")[0]["note"],"test")
            self.assertTrue(any(json.loads(r["body"])["action"]=="ACCESS_DENIED" for r in b.audit_rows()))
            b.close()
