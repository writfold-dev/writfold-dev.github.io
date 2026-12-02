# Batch ledger writes: research

harbor-api hands each ledger row to harbor-worker, which writes it to
harbor-db in a transaction of its own. Replaying a day of rows takes about
nine minutes.

- Precedent: the invoice export already writes 500 rows per transaction.
- Approach: harbor-api writes the ledger itself, 500 rows per transaction.
- Follow-up: once nothing depends on harbor-worker, retire it.
