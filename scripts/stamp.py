from pathlib import Path
import subprocess,sys,shutil
out=Path(sys.argv[1])
sha=subprocess.check_output(['git','rev-parse','HEAD']).strip()
assert len(sha)==40
assert b'Tagged deployment, transfer, retry, restore and restart checks passed' in (out/'release-smoke.txt').read_bytes()
base=out/'submit'
subprocess.run(['git','archive','--format=tar','-o',str(out/'source.tar'),'HEAD'],check=True)
base.mkdir()
subprocess.run(['tar','-xf',str(out/'source.tar'),'-C',str(base)],check=True)
for p in [base/'evidence/run_manifest.txt',*(base/'report/final').glob('*Final.pdf')]:
    b=p.read_bytes()
    old=b'Awaiting local final-release tag'.ljust(40)
    assert old in b,p
    p.write_bytes(b.replace(old,sha))
for n in ['release-smoke.txt','before.txt','after.txt','demo.txt']:
    shutil.copy(out/n,base/'evidence'/('tag-'+n))
shutil.make_archive(str(out/'Campus-Wallet-Submission'),'zip',base)
