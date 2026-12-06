import unittest
from workflow import build_index, lookup
class Index(unittest.TestCase):
    def test_duplicates_and_conflicts_are_not_last_wins(self):
        a={'employee_id':'X1','name':'Synthetic Cedar'}
        idx=build_index([a,dict(a),{'employee_id':'X2','name':'Synthetic Pine'},{'employee_id':'X2','name':'Synthetic Elm'}],['employee_id'])
        self.assertEqual(lookup(idx,' x1 '),(a,'duplicate_identical'))
        self.assertEqual(lookup(idx,'X2'),(None,'conflict'))
        self.assertEqual(lookup(idx,''),(None,'unmatched'))
