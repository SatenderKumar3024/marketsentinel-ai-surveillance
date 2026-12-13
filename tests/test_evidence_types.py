"""Regression tests for signed fixture verification across browser/Python JSON."""
import unittest
from copy import deepcopy
from marketsentinel.security import Ledger, public, verify
from marketsentinel.verify_export import verify_fixture

class EvidenceTypes(unittest.TestCase):
    def setUp(self):
        ledger=Ledger()
        row={"id":1,"event":{"instrument":"GC-SIM"},"alert":False,"score":1.0}
        ledger.append({"display":row})
        self.fixture={"rows":[dict(row,evidence=0)],"ledger":ledger.rows,
                      "checkpoint":ledger.checkpoint(),"trusted_checkpoint_key":public(ledger.key),
                      "instrument":"GC-SIM","incidents":[]}

    def test_valid_and_browser_number_normalization(self):
        self.assertTrue(verify_fixture(self.fixture))
        changed=deepcopy(self.fixture)
        changed["rows"][0]["score"]=1
        self.assertTrue(verify_fixture(changed))

    def test_boolean_number_confusion_rejected(self):
        for field,value in (("alert",0),("score",True),("id",True),("evidence",False)):
            with self.subTest(field=field):
                changed=deepcopy(self.fixture)
                changed["rows"][0][field]=value
                self.assertFalse(verify_fixture(changed))

    def test_malformed_rows_fail_closed(self):
        for value in (None,{},[None],[[]]):
            changed=deepcopy(self.fixture)
            changed["rows"]=value
            self.assertFalse(verify_fixture(changed))

    def test_wrong_pinned_key_rejected(self):
        self.assertFalse(verify_fixture(self.fixture,"00"*32))

    def test_boolean_checkpoint_count_rejected_even_when_signed(self):
        ledger=Ledger()
        ledger.append({"demo":1})
        checkpoint=ledger.checkpoint()
        checkpoint["body"]=checkpoint["body"].replace('"count":1','"count":true')
        checkpoint["signature"]=ledger.key.sign(checkpoint["body"].encode()).hex()
        self.assertFalse(verify(ledger.rows,checkpoint,public(ledger.key)))
