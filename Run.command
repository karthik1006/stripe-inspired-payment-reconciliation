#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH="/opt/anaconda3/bin:$PATH"
mkdir -p data
if [ ! -f data/retail.zip ]; then
 curl -fLS https://archive.ics.uci.edu/static/public/352/online+retail.zip -o data/retail.zip
fi
if [ ! -s data/invoices.csv ] || [ prepare.py -nt data/invoices.csv ] || [ data/retail.zip -nt data/invoices.csv ]; then
 python3 prepare.py
fi
python3 run.py
python3 -m unittest -v
if [ "$1" != "--check" ]; then open dashboard.html; fi
