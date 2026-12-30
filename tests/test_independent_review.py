import unittest
import copy
from scripts.independent_review import (classification,validate,canonical,protocol,verify_protocol,
    UNRESOLVED,verify_seal,OP,FORM)

class Independent(unittest.TestCase):
    def test_separation(self):
        for args in [(False,True,False),(True,False,False),(True,True,True)]:
            self.assertEqual(classification(*args),'INDEPENDENT_VALIDATION_NOT_AVAILABLE')
        self.assertEqual(classification(True,True,False),'ELIGIBLE_FOR_SEPARATE_REVIEW')
    def test_schema(self):
        p=protocol()
        del p['historical_exposure']
        with self.assertRaises(ValueError):validate(p)
    def test_order(self):
        p=protocol()
        self.assertEqual(canonical(p),canonical(dict(reversed(list(p.items())))))
    def test_digest(self):
        self.assertTrue(verify_protocol())
    def test_unresolved(self):
        p=protocol()
        self.assertEqual(p['unresolved'],dict.fromkeys(UNRESOLVED))
        p['unresolved']['minimum_actionable_warning']=30
        with self.assertRaises(ValueError):validate(p)
    def test_locked(self):
        for changes in [dict(heldout_access=True),dict(authorized=['heldout_access']),dict(prohibited=[])]:
            with self.assertRaises(ValueError):validate(dict(protocol(),**changes))
    def test_history(self):
        verify_seal(OP)
        verify_seal(FORM)
