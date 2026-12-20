#!/bin/bash
set -eu
for table in accounts transfers ledger_entries; do
  echo "$table"
  docker compose exec -T yb1 bin/yb-admin -master_addresses yb1:7100,yb2:7100,yb3:7100 list_tablets ysql.yugabyte "$table" 0
done
