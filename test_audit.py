import unittest
from audit import audit, sample

class AuditTests(unittest.TestCase):
    def test_partial_refunds(self):
        self.assertEqual(audit(sample), (32000,12000,2))
    def test_replay(self):
        self.assertEqual(audit(sample*2)[1],12000)
    def test_order(self):
        self.assertEqual(audit(sample[::-1]),audit(sample))
    def test_conflict(self):
        with self.assertRaises(ValueError):
            audit(sample+[('e6','charge','c1',1)])
