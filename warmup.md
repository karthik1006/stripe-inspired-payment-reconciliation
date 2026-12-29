# Can finance trust today's payment total?

Run `python3 audit.py` and `python3 -m unittest -v` from this folder. Python 3 standard library only.

The six synthetic rows represent normalized successful transactions in USD cents. Each row contains an event ID, kind, transaction object ID and positive amount. Two charges total $140. Two distinct partial refunds total $20. One charge arrives three times, including once with a new event ID. Grouping by event ID alone leaves a $100 overstatement. The SQL groups by transaction type and object ID. Each refund needs its own refund ID.

This is a batch exercise. It excludes fees, disputes, currency conversion and settlement timing. It does not receive live webhooks.

## Week one
1. Trace the six rows by hand. Write a SQL query grouping only by event ID and explain the remaining error.
2. Generate 10,000 synthetic transactions with a fixed seed. Save the original ledger separately before adding retries.
3. Add a CSV importer and quarantine missing IDs, conflicting event IDs and invalid amounts.
4. Reconcile daily totals to the original ledger using transaction timestamps. Test midnight and late delivery.
5. Build a Power BI or Tableau view showing raw and corrected totals, duplicate counts and unresolved exceptions.
6. Replay the batch twice. Record the difference against the original ledger, test count and runtime.
7. Record a two-minute walkthrough and document an example where deduplication could hide a legitimate refund.

Pass when every clean day matches the original ledger to the cent, replay leaves totals unchanged and bad rows are reported.

Reference https://docs.stripe.com/webhooks#handle-duplicate-events
