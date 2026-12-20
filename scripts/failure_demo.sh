#!/bin/bash
set -euo pipefail
dc(){ docker compose --profile cluster "$@"; }
if [ "${1:-}" = node ]; then
  trap 'dc start yb2' EXIT
  bash scripts/leaders.sh
  dc stop yb2
  sleep 12
  dc ps -a yb2
  bash scripts/leaders.sh
  curl -fsS --max-time 45 http://localhost:8000/accounts | python3 -c 'import sys,json;print("Accounts readable",len(json.load(sys.stdin)))'
  dc start yb2
  trap - EXIT
  sleep 25
  bash scripts/leaders.sh
  curl -fsS --max-time 45 http://localhost:8000/health
  exit
fi
[ "${1:-}" = worker ] || exit 2
workers(){ WORKER_DELAY_SECONDS="$1" LEASE_SECONDS=15 docker compose --profile cluster up -d --no-deps --force-recreate backup-worker-1 backup-worker-2; }
trap 'workers 0' EXIT
workers 10
dc stop backup-worker-2
file=$(dc exec -T api python -c 'import httpx,os,uuid;print(httpx.post("http://localhost:8000/files",headers={"X-Admin-Token":os.environ["ADMIN_TOKEN"]},files={"file":("demo.txt",str(uuid.uuid4()).encode())},timeout=30).raise_for_status().json()["file_id"])')
job(){ curl -fsS "http://localhost:8000/files/$file" | python3 -c 'import json,sys;j=json.load(sys.stdin)["backup_job"] or {};print(j.get("status"),j.get("worker_id"),j.get("attempts"))'; }
for n in {1..40}; do
  state=$(job); echo "$file $state"
  if [ "$state" = 'RUNNING worker-1 1' ]; then
    dc kill -s SIGKILL backup-worker-1
    dc stop backup-worker-1
    dc start backup-worker-2
    for m in {1..80}; do
      state=$(job); echo "$(date) $file $state"
      if [ "$state" = 'VERIFIED worker-2 2' ]; then echo 'WORKER RECOVERY PASSED'; exit 0; fi
      sleep 1
    done
    break
  fi
  sleep 0.5
done
echo 'Recovery not confirmed. Check worker logs.'; exit 1
