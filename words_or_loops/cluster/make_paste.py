"""Builds cluster/paste.sh: one block the user pastes into a cluster terminal. It unpacks the code into ~/loops,
checks every file's md5, and runs start.sh (which submits the job). Usage: python make_paste.py"""
import base64, hashlib, io, lzma, os, tarfile
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
FILES = ['words_or_loops/' + f for f in ['ouro_lite.py', 'qwen_lite.py', 'items.py', 'exchange/run.py', 'order/run.py', 'compare/run.py',
         'realfacts/items_real.py', 'realfacts/run.py', 'mechanism/run.py', 'mechanism/check.py', 'cluster/start.sh', 'cluster/loops.sbatch']]
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w') as t:
    for f in FILES: t.add(os.path.join(ROOT, f), arcname=f)
b = base64.b64encode(lzma.compress(buf.getvalue())).decode(); b = '\n'.join(b[i:i + 76] for i in range(0, len(b), 76))
want = {f: hashlib.md5(open(os.path.join(ROOT, f), 'rb').read()).hexdigest() for f in FILES}
open(os.path.join(H, 'paste.sh'), 'w').write(f"""mkdir -p ~/loops && cd ~/loops && python3 - <<'EOPATCH' && bash words_or_loops/cluster/start.sh
import base64, hashlib, io, lzma, sys, tarfile
B = \"\"\"
{b}
\"\"\"
tarfile.open(fileobj=io.BytesIO(lzma.decompress(base64.b64decode(''.join(B.split()))))).extractall('.')
want = {want!r}
got = {{f: hashlib.md5(open(f, 'rb').read()).hexdigest() for f in want}}
print('ALL MATCH' if got == want else 'MISMATCH - tell Claude'); sys.exit(got != want)
EOPATCH
""")
print(len(b), 'base64 characters')
