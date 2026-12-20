#!/bin/bash
set -euo pipefail
root=$(pwd)
test -f .env
test "$(git rev-parse HEAD)" = "$(git rev-parse 'final-release^{commit}')"
out=$(mktemp -d "$HOME/Downloads/CW-release-XXXXXX")
echo "Results in $out"
git clone -q --no-local --branch final-release "$root" "$out/checkout"
cd "$out/checkout"
install -m 600 "$root/.env" .env
trap 'rm -f "$out/checkout/.env"' EXIT
export COMPOSE_PROJECT_NAME=campus-wallet-backup
dc(){ docker compose --profile cluster "$@"; }
ready(){
 for n in {1..90}; do
   if curl -fsS --max-time 4 http://localhost:8000/health 2>/dev/null | grep -q CWFB-ARAILYM-RUN01; then
     curl -fsS http://localhost:8000/health; echo; return
   fi
   sleep 2
 done
 echo "Check RUN_ID, docker compose logs api and the DB dashboard"; return 1
}
snapshot(){ dc exec -T yb1 bin/ysqlsh -h yb1 -U yugabyte -d yugabyte -At -c "SELECT account_id,balance FROM accounts WHERE run_id='CWFB-ARAILYM-RUN01' ORDER BY account_id"; }
{
 date
 git rev-parse HEAD
 dc up -d --build
 ready
 dc exec -T api python -u -m scripts.demo | tee "$out/demo.txt"
 snapshot > "$out/before.txt"
 dc down
 dc up -d --build
 ready
 snapshot > "$out/after.txt"
 diff "$out/before.txt" "$out/after.txt"
 tid=$(awk '/RESTORE PASSED/{print $3}' "$out/demo.txt")
 digest=$(awk '/RESTORE PASSED/{print $4}' "$out/demo.txt")
 fid=$(curl -fsS "http://localhost:8000/transfers/$tid" | python3 -c 'import json,sys;print(json.load(sys.stdin)["receipt"]["file_id"])')
 actual=$(curl -fsS "http://localhost:8000/files/$fid/download/restored" | shasum -a 256 | awk '{print $1}')
 test "$actual" = "$digest"
 echo "Tagged deployment, transfer, retry, restore and restart checks passed"
 date
} 2>&1 | tee "$out/release-smoke.txt"
python3 scripts/stamp.py "$out"
echo "Ready in $out/submit"
