"""Build paste.sh: one block the user pastes on the cluster. It unpacks the files into ~/hallucination_names, checks them and submits the job.
Run: python3 make_paste.py"""
import base64, hashlib, io, lzma, tarfile, textwrap
FILES = ['run.py', 'score.py', 'names.py', 'start.sh', 'slurm/names.sbatch']
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w') as t:
    for f in FILES:
        data = open(f, 'rb').read(); i = tarfile.TarInfo(f); i.size = len(data); i.mode = 0o644; t.addfile(i, io.BytesIO(data))
b64 = '\n'.join(textwrap.wrap(base64.b64encode(lzma.compress(buf.getvalue(), preset=9)).decode(), 76))
want = {f: hashlib.md5(open(f, 'rb').read()).hexdigest() for f in FILES}
open('paste.sh', 'w').write(f'''mkdir -p ~/hallucination_names && cd ~/hallucination_names && python3 - <<'EOPATCH' && bash start.sh
import base64, hashlib, io, lzma, sys, tarfile
B = """
{b64}
"""
tarfile.open(fileobj=io.BytesIO(lzma.decompress(base64.b64decode(''.join(B.split()))))).extractall('.')
want = {want}
got = {{f: hashlib.md5(open(f, 'rb').read()).hexdigest() for f in want}}
print('ALL MATCH' if got == want else 'MISMATCH - tell Claude'); sys.exit(got != want)
EOPATCH
''')
