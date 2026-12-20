import ast,hashlib,json
from pathlib import Path
e=Path(__file__).resolve().parents[1]/'evidence'
def read(n):
    return (e/n).read_text()
def data(n):
    return json.loads(read(n))
f=data('B2-receipt.txt')
assert f['transfer_id']==data('B3-idempotency.txt')['transfer_id']
assert data('B2-accounts-after.txt')==data('B3-balances.txt')
assert sorted((r['direction'],r['amount']) for r in data('B3-ledger.txt'))==[('CREDIT','25.00'),('DEBIT','25.00')]
for k in ['original','backup','restored']:
    assert hashlib.sha256((e/f'receipt-{k}.json').read_bytes()).hexdigest()==f['receipt']['sha256']
for k in ['database','minio']:
    assert read(f'B8-{k}-before.txt')==read(f'B8-{k}-after.txt')
assert 'WORKER RECOVERY TEST PASSED' in read('B5-worker-recovery.txt')
assert '6 passed' in read('B7-integration-tests-fixed.txt')
for k in ['duplicates','final-reconciliation']:
    assert '(0 rows)' in read('B9-'+k+'.txt')
for n in [1,5,10]:
    r=ast.literal_eval(read(f'B9-load-{n}.txt'))
    assert (r['requests'],r['concurrency'],r['errors'])==(50,n,0)
    print(n,r['requests_per_second'],r['p95_ms'])
print("Saved evidence checks passed")
