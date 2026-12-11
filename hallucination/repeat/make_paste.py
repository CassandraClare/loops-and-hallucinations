"""Build paste.sh: one block the user pastes on the cluster. It unpacks the files into ~/hallucination_repeat, checks them and submits the job.
Run: PYTHONPATH=.. python3 make_paste.py   (needs ../data/popqa/test.tsv; only the chosen facts are sent)"""
import base64, hashlib, io, json, lzma, tarfile, textwrap
import questions as q
F = q.load('../data/popqa/test.tsv'); facts = '[\n' + ',\n'.join(json.dumps([f['kind'], f['subject'], f['gold'], f['views']], ensure_ascii=False) for f in F) + '\n]\n'
D = {f: open(p, 'rb').read() for f, p in [('run.py', 'run.py'), ('score.py', 'score.py'), ('questions.py', 'questions.py'), ('items.py', '../items.py'), ('start.sh', 'start.sh'),
                                         ('slurm/repeat.sbatch', 'slurm/repeat.sbatch')]}
D['facts.json'] = facts.encode('utf8'); buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w') as t:
    for f, data in D.items():
        i = tarfile.TarInfo(f); i.size = len(data); i.mode = 0o644; t.addfile(i, io.BytesIO(data))
b64 = '\n'.join(textwrap.wrap(base64.b64encode(lzma.compress(buf.getvalue(), preset=9)).decode(), 76))
want = {f: hashlib.md5(data).hexdigest() for f, data in D.items()}
open('paste.sh', 'w').write(f'''mkdir -p ~/hallucination_repeat && cd ~/hallucination_repeat && python3 - <<'EOPATCH' && bash start.sh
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
