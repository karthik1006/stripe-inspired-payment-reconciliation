import sqlite3

from contextlib import closing

def audit(rows):
    with closing(sqlite3.connect(":memory:")) as db:
        return calculate(db, list(rows))

def calculate(db, rows):
    db.execute('create table deliveries(event_id text, kind text, object_id text, cents integer)')
    db.executemany('insert into deliveries values (?,?,?,?)', rows)
    # Only successful charges and individual successful refund objects in USD.
    if db.execute('''select 1 from deliveries group by kind, object_id
                     having min(cents) != max(cents)''').fetchone():
        raise ValueError('Conflicting amounts for the same transaction')
    for event, kind, obj, amount in rows:
        if kind not in ('charge','refund') or type(amount) != int or amount <= 0:
            raise ValueError('Invalid transaction')
    return db.execute('''
        with ledger as (
          select kind, object_id, count(*) copies,
                 case kind when 'refund' then -min(cents) else min(cents) end amount
          from deliveries group by kind, object_id
        )
        select sum(copies * amount), sum(amount), sum(copies-1) from ledger
    ''').fetchone()

sample = [('e1','charge','c1',10000), ('e1','charge','c1',10000),
          ('e2','refund','r1',1500), ('e3','charge','c1',10000),
          ('e4','refund','r2',500), ('e5','charge','c2',4000)]

if __name__ == '__main__':
    print('Raw cents, corrected cents, extra deliveries:', audit(sample))
