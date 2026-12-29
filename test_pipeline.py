import sqlite3,unittest
from run import build

class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(':memory:')
        cls.addClassCleanup(cls.db.close)
        build(cls.db)
    def tearDown(self):
        self.db.rollback()
    def count(self,table):
        return self.db.execute('select count(*) from '+table).fetchone()[0]
    def test_source(self):
        self.assertEqual(self.db.execute('select sum(lines) from invoices').fetchone()[0],541909)
        self.assertGreater(self.count('ledger'),10000)
        self.assertEqual(self.count('discrepancies'),0)
    def test_replay(self):
        self.db.execute('insert into events select * from events')
        self.assertEqual(self.count('discrepancies'),0)
        self.assertEqual(self.count('daily where variance!=0'),0)
    def test_missing(self):
        self.db.execute('delete from events where id=(select id from ledger limit 1)')
        self.assertEqual(self.count('discrepancies'),1)
    def test_collision(self):
        self.db.execute("insert into events select event,'other',day,pence,arrival from events limit 1")
        self.assertEqual(self.count('conflicts'),2)
        self.assertGreater(self.count('discrepancies'),0)
    def test_amount(self):
        self.db.execute("insert into events select event,id,day,pence+1,arrival from events limit 1")
        self.assertEqual(self.count('conflicts'),1)
    def test_late(self):
        self.assertGreater(self.count('events where arrival>day'),0)
        self.assertEqual(self.count('daily where variance!=0'),0)
