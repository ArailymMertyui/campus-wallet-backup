# Local deployment and live defense

Use Docker Desktop with Compose, Git, Bash, curl, Python 3 and the AWS CLI for local MinIO. Keep the laptop on a trusted private network. The supplied Compose file publishes ports on all interfaces. The DB dashboard reports an insecure lab cluster. Do not use real personal data or real AWS credentials.

## Existing Mac installation

Use the existing campus-wallet-backup directory and its private .env. The ZIP includes no secrets or Git history. To install new materials and prepare the final tag, follow START_RU.txt in the distribution. Run commands from the repository root. Only run one copy of the stack at a time. Preserve the project name campus-wallet-backup and the four named volumes. Avoid down -v and volume pruning.

## New installation

Clone the course repository and check out final-release after it is published. Copy .env.example to .env only on a fresh installation. Choose a new run and bucket for independent tests. Use random local access keys, password and admin token. The recorded API used this multi-host setting in .env

    DATABASE_URL=postgresql://yugabyte:yugabyte@yb1:5433,yb2:5433,yb3:5433/yugabyte?connect_timeout=5

Use compatible local credentials if you enable database authentication. Keep WORKER_DELAY_SECONDS=0 and LEASE_SECONDS=15. For a fresh cluster prepare the data directories before the first start. Skip this step on volumes with existing data. This uses the image user’s numeric group.

    export COMPOSE_PROJECT_NAME=campus-wallet-backup
    for n in yb1 yb2 yb3; do
      docker compose --profile cluster run --rm --no-deps --user root --entrypoint sh "$n" -c 'chown "$(id -u yugabyte):$(id -g yugabyte)" /home/yugabyte/yb_data'
    done
    docker compose --profile cluster up -d minio yb1

Wait until MinIO is ready. Load your own trusted shell-compatible .env using set -a, source .env, then set +a. Quote shell-sensitive settings. Create a new local bucket once.

    aws s3 mb "s3://$S3_BUCKET" --endpoint-url http://localhost:9000
    docker compose exec -T yb1 bin/ysqlsh -h yb1 -U yugabyte -d yugabyte -c 'SELECT 1'
    docker compose --profile cluster up -d yb2 yb3
    docker compose --profile cluster up -d --build
    docker compose --profile cluster ps -a
    curl -fsS http://localhost:8000/health

Check http://localhost:15433 for 3 running, replication factor 3 and zero unavailable or under-replicated tablets. Wait for convergence. The API docs are at http://localhost:8000/docs and the MinIO console is on 9001.

## Demo and tests

Use only on the local lab stack. Wait for existing jobs to finish first. The demo creates two new accounts, retries one transfer, verifies its backup and removes only that new original before restoring it. The worker exercise force-stops the first worker and recreates both with normal settings at exit. The node exercise stops only yb2 and starts it again. Check the Nodes view after recovery. Never interrupt a production service.

    docker compose exec -T api python -u -m scripts.demo
    bash scripts/failure_demo.sh worker
    bash scripts/failure_demo.sh node
    docker compose exec -T api pytest -v tests/test_integration.py

Compare tablet IDs and leader addresses in the three outputs. If none moves, record that result. A change in the master leader alone does not establish a tablet leader change. For an extra observation, use bash scripts/leaders.sh before and after a failure. If interrupted, restore with docker compose --profile cluster up -d and check health and logs. Tests add accounts and transfers. Avoid combining new totals with historical B9.

## Repeatable load test

Export SENDER_ID and RECEIVER_ID for funded local accounts, with at least 150 available credits. Run from the host shell. Container credentials come from Compose. Each batch writes its own log.

    out=$(mktemp -d)
    for n in 1 5 10; do
      docker compose exec -T -e SENDER_ID -e RECEIVER_ID -e REQUEST_COUNT=50 -e CONCURRENCY="$n" api python scripts/load_transfers.py | tee "$out/load-$n.txt"
    done
    echo "$out"

## Redeploy

Record balances and object keys first. Then run docker compose --profile cluster down followed by docker compose --profile cluster up -d --build. Wait for health. Compare saved values and read the restored object again. scripts/release.sh automates a tagged checkout and records a new smoke run outside Git. Each invocation creates additional demo data.
