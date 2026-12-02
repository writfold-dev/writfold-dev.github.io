
## 2026-12-02T23:25:00Z

harbor-api will write the ledger itself, 500 rows a transaction. Then retire harbor-worker.

## 2026-12-02T23:25:02Z

Replay timed at both batch sizes.

## 2026-12-02T23:25:02Z

Committed. harbor-worker cannot retire yet: harbor-api still depends on it. Next, after the rollout: drop that link, run decommission, retire the worker, advance.
