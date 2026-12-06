import unittest
from workflow import normalize_id
class Normalize(unittest.TestCase):
    def test_identifier_contract(self):
        for raw,expected in [('  ax-009  ','AX-009'),('0007','0007'),(7,'7'),(None,'')]:
            with self.subTest(raw=raw): self.assertEqual(normalize_id(raw),expected)
        for raw in [True,7.0,[],{}]:
            with self.subTest(raw=repr(raw)), self.assertRaises(ValueError): normalize_id(raw)
        self.assertNotEqual(normalize_id('0007'), normalize_id(7))
