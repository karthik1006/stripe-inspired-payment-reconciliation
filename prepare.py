from pathlib import Path
import csv, hashlib, io, zipfile
from decimal import Decimal
from collections import defaultdict
import openpyxl

raw=Path('data/retail.zip').read_bytes()
if hashlib.sha256(raw).hexdigest()!='f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b':
    raise ValueError('Unexpected archive version')
book=openpyxl.load_workbook(io.BytesIO(zipfile.ZipFile(io.BytesIO(raw)).read('Online Retail.xlsx')),read_only=True,data_only=True)
rows=book.active.values
print(next(rows),flush=True)
groups=defaultdict(list)
for invoice,sku,desc,qty,date,price,*_ in rows:
    groups[str(invoice)].append((date.date().isoformat(),qty,Decimal(str(price))))
with open('data/invoices.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['id','day','lines','pence','reason'])
    for key,items in groups.items():
        total=sum(q*p*100 for d,q,p in items)
        reasons=[]
        if not key.removeprefix('C').isdigit(): reasons.append('nonstandard id')
        if len({d for d,q,p in items})!=1: reasons.append('multiple days')
        if any(p<=0 for d,q,p in items): reasons.append('nonpositive price')
        if any(q==0 or (q<0)!=key.startswith('C') for d,q,p in items): reasons.append('quantity sign')
        if total!=int(total): reasons.append('fractional penny')
        w.writerow([key,items[0][0],len(items),total if reasons else int(total),' | '.join(reasons)])
print(len(groups))
