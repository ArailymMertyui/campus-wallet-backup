# Campus Wallet
CSS4004 • Arailym Maxalamova • CWFB-ARAILYM-RUN01

This local lab transfers credits between accounts. A worker turns each committed transfer into a JSON receipt and verifies a separate MinIO copy. The seven services run in the Docker Compose cluster profile.

- Start with DEPLOYMENT.md. Keep credentials in a private .env file.
- Open report/final for the report, 12 slides and bilingual rehearsal notes. Original checkpoint PDFs remain under report.
- See CONTRIBUTIONS.md for the lab source, response-code fix and AI disclosure.
- Run `python3 scripts/check_evidence.py` without Docker to check the archived results. This does not rerun the live stack.
- Use evidence/run_manifest.txt for the measured revision. A local release produces a stamped copy outside Git so that the tag can point to an immutable commit.

## Evidence map
B1 records cluster membership. B2 shows balances, entries and receipt metadata. B3 checks a retry and competing transfers. B4 contains the object loss and restore checks. B5 records lease recovery. B6 captures node outages, including an API connection error. B7 retains the failing and passing suites. B8 compares volumes, SQL summaries and object lists. B9 holds three load measurements and final reconciliation. See evidence/screens for cropped terminal and dashboard images.

## Code map
app/main.py defines API routes. app/schema.sql defines constraints, app/db.py manages connections and money formatting, app/worker.py builds receipts and handles leases, and app/storage.py calls MinIO. tests/test_integration.py exercises the API. README_LAB.md preserves the earlier instructions.

## References
CSS4004 Full Lab Tutorial by Kazi Golam Rabbany, Parts A–D. [Raft replication](https://docs.yugabyte.com/stable/architecture/docdb-replication/replication/) • [yb-admin](https://docs.yugabyte.com/stable/admin/yb-admin/) • [MinIO](https://docs.min.io/).
