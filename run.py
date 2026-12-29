import csv, json, random, sqlite3
from datetime import date,timedelta
from pathlib import Path

def build(db):
    db.executescript("""
    CREATE TABLE invoices(id TEXT PRIMARY KEY,day TEXT,lines INTEGER,pence NUMERIC,reason TEXT);
    CREATE TABLE events(event TEXT NOT NULL,id TEXT NOT NULL,day TEXT NOT NULL,pence INTEGER NOT NULL,arrival TEXT);
    CREATE INDEX by_id ON events(id);
    CREATE INDEX by_event ON events(event);
    """)
    with open('data/invoices.csv') as f:
        rows=csv.reader(f)
        next(rows)
        db.executemany('INSERT INTO invoices VALUES(?,?,?,?,?)',rows)
    db.executescript(Path('reconcile.sql').read_text())
    rng=random.Random(42)
    batch=[]
    for i,(key,day,p) in enumerate(db.execute('SELECT * FROM ledger ORDER BY id')):
        arrival=(date.fromisoformat(day)+timedelta(days=int(rng.random()<.05))).isoformat()
        row=(f'evt_{i}',key,day,p,arrival)
        batch.append(row)
        if rng.random()<.08: batch.append(row)
        if rng.random()<.03: batch.append((f'reissued_{i}',*row[1:]))
    rng.shuffle(batch)
    db.executemany('INSERT INTO events VALUES(?,?,?,?,?)',batch)
    db.commit()

def report(db):
    for name,sql in [('exceptions',"select * from invoices where reason!=''"),('daily','select * from daily'),('discrepancies','select * from discrepancies')]:
        cursor=db.execute(sql)
        rows=cursor.fetchall()
        with open(name+'.csv','w',newline='') as f:
            w=csv.writer(f)
            w.writerow([c[0] for c in cursor.description])
            w.writerows(rows)
        print(name,len(rows))
        if name=='daily':
            Path('dashboard.html').write_text(Path('template.html').read_text().replace('DATA_HERE',json.dumps(rows)))
            print('expected,raw,corrected,deliveries,objects,variance',[sum(c) for c in list(zip(*rows))[1:]])
    if rows: raise ValueError('Review discrepancies.csv')

if __name__=='__main__':
    db=sqlite3.connect('data/build.sqlite')
    db.close()
    Path('data/build.sqlite').unlink()
    db=sqlite3.connect('data/build.sqlite')
    build(db)
    report(db)
    db.close()
    Path('data/build.sqlite').replace('data/payments.sqlite')
