"""Run inside the local API container. Creates fresh lab accounts on each run."""
import hashlib, os, time, uuid
import httpx
from app.storage import get_bytes, delete_object, s3
from app.config import settings

client = httpx.Client(base_url="http://localhost:8000", timeout=40)
auth = {"X-Admin-Token":os.environ["ADMIN_TOKEN"]}
key = str(uuid.uuid4())
def account(name,balance):
    return client.post("/accounts",headers=auth,json={"owner_name":name+"-"+key,"initial_balance":balance}).raise_for_status().json()["account_id"]
print(client.get("/health").raise_for_status().json())
a,b=account("Demo-A",100),account("Demo-B",10)
for expected in [201,200]:
    r=client.post("/transfers",headers={**auth,"Idempotency-Key":key},json={"from_account":a,"to_account":b,"amount":"25.00"})
    assert r.status_code==expected,r.text
    t=r.json()
    print(expected,t["transfer_id"],t["status"])
    if expected==201:
        tid=t["transfer_id"]
    assert t["transfer_id"]==tid
balances={r["account_id"]:r["balance"] for r in client.get("/accounts").json()}
print("Balances",balances[a],balances[b])
assert (balances[a],balances[b])==("75.00","35.00")
rows=client.get("/ledger/"+tid).json()
print(rows)
assert sorted((r["direction"],r["account_id"],r["amount"]) for r in rows)==[("CREDIT",b,"25.00"),("DEBIT",a,"25.00")]
path="/files/"+t["receipt"]["file_id"]
for _ in range(90):
    info=client.get(path).raise_for_status().json()
    if (info["backup_job"] or {}).get("status")=="VERIFIED":
        break
    time.sleep(1)
else:
    raise RuntimeError(info)
print(info)
original=client.get(path+"/download/original").raise_for_status().content
backup=client.get(path+"/download/backup").raise_for_status().content
assert original==backup and hashlib.sha256(original).hexdigest()==info["file"]["sha256"]
print(original.decode())
# Only the new demo receipt can be removed, after a verified backup.
obj=f"originals/{settings.run_id}/receipts/{tid}.json"
assert get_bytes(obj)==backup
delete_object(obj)
from botocore.exceptions import ClientError
try:
    s3.head_object(Bucket=settings.s3_bucket,Key=obj)
except ClientError as exc:
    assert exc.response["ResponseMetadata"]["HTTPStatusCode"]==404
    print("Demo original returned 404")
else:
    raise RuntimeError("Original still exists")
print(client.post(path+"/restore",headers=auth).raise_for_status().json())
assert client.get(path+"/download/restored").raise_for_status().content==original
print("RESTORE PASSED",tid,hashlib.sha256(original).hexdigest())
