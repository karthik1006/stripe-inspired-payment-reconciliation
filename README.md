# Stripe-inspired Payment Reconciliation Lab
Can we replay a day's payment messages without counting money twice?

## Run locally
This is an independent portfolio simulation, not an integration with Stripe or an analysis of actual Stripe payments. The SQL reconciliation milestone is complete; Tableau is planned for a later milestone.

For a fresh checkout (Python 3.10+):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data
curl -fLS https://archive.ics.uci.edu/static/public/352/online+retail.zip -o data/retail.zip
python prepare.py
python run.py
python -m unittest -v
```

The source workbook, invoice-level cache, SQLite database and detailed exceptions remain local. The committed daily CSV contains only aggregate measures; a fresh run regenerates all local outputs.
Double-click Run.command in Finder or run `./Run.command` in this folder. The first rebuild takes several minutes. The launcher uses the installed Anaconda Python, reuses the local invoice cache, rebuilds SQLite, runs tests and opens the dashboard. Use `./Run.command --check` for a terminal-only run. On a fresh Mac install Python 3.13 and run `python3 -m pip install -r requirements.txt` in a virtual environment if openpyxl is missing. No credentials required.

## Source and assumptions
[Daqing Chen (2015), Online Retail, UCI Machine Learning Repository](https://doi.org/10.24432/C5BW33), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived data groups lines by invoice, drops customer details and simulates events. Source dates are local calendar days. The final month ends December 9, 2011. Compare partial months cautiously.

1. Read warmup.md and run python3 audit.py for the small USD example. The full project uses GBP and integer pence.
2. Read prepare.py. Each line contributes quantity × unit price. Keep repeated product lines because identical lines may be legitimate. Exclude whole invoices with nonstandard IDs, mixed dates, nonpositive prices, inconsistent quantity signs or fractional-penny totals. Review exceptions.csv before changing any rule. Exclusions may include valid free items. Rebuild with python3 prepare.py after changing rules.
3. Read run.py. One eligible invoice models one successful payment or cancellation credit. Credits are separate objects, without verified original charge links. Seed 42 simulates a 5% next-day arrival probability, 8% retry and 3% second event for the same object. These are chosen exercise settings. See [Stripe duplicate events](https://docs.stripe.com/webhooks#handle-duplicate-events).
4. Read reconcile.sql. In this single-state model invoice ID represents the unique financial object. Exclude conflicting versions, collapse identical objects, compare both directions with EXCEPT and aggregate by invoice day. In a live integration preserve event type and object ID, validate webhook signatures, store raw events durably and reconcile against independent processor statements.
5. Inspect daily.csv in pence and dashboard.html in pounds. discrepancies.csv contains unmatched records. A header alone means zero differences. This is a completed batch simulation. It cannot establish actual revenue, missing source invoices, bank settlements, real losses or intraday completeness.

## Guided SQL lab
From this folder run `sqlite3 -header -column data/payments.sqlite` and try these in order.

```sql
SELECT count(*) deliveries,count(distinct event) events,count(distinct id) objects FROM events;
SELECT * FROM daily WHERE day='2011-09-20';
SELECT id,count(*) copies,count(distinct event) event_ids,min(pence) amount
FROM events WHERE day='2011-09-20' GROUP BY id HAVING count(*)>1 ORDER BY abs(min(pence)) DESC;
SELECT reason,count(*) invoices FROM invoices WHERE reason<>'' GROUP BY reason ORDER BY 2 DESC;
SELECT * FROM discrepancies;
```

Explain why 26,421 deliveries become 24,451 event IDs but only 23,738 objects. Which 713 would still be double counted by event ID alone? On September 20, explain the £22,524.19 gap from the repeated amounts. Next run python3 -m unittest -v and read test_pipeline.py to see how a missing object and a conflicting amount are detected. Type .quit to leave SQLite.

## Portfolio evidence
Processed 541,909 retail lines with Python and SQLite. Reconciled 26,421 simulated deliveries against 23,738 eligible invoices across 305 days with zero residual discrepancies after deduplication. The benchmark is generated from the same invoice baseline, so it validates replay behavior only.

| Check | Result |
| --- | ---: |
| Source invoice records | 25,900 |
| Valid financial objects | 23,738 |
| Event deliveries | 26,421 |
| Distinct event IDs | 24,451 |
| Repeat event IDs (excess deliveries) | 1,970 |
| Additional excess deliveries with different event IDs | 713 |
| Expected net amount | £9,662,132.59 |
| Raw simulated net amount | £10,790,486.46 |
| Corrected net amount | £9,662,132.59 |
| Residual unmatched objects | 0 |

The raw total was overstated by £1,128,353.87 (11.7% of expected) **in the simulation**. This is not a claim of actual money saved.

The SQL file `explore.sql` summarizes reporting days, expected versus raw versus corrected amounts, and row-level discrepancies. The local learning exercise and unpublished Tableau work are intentionally separate.
