"""Build paste.sh: one block the user pastes on the cluster. It unpacks the files into ~/hallucination_beat, copies what it needs from ~/hallucination_repeat, checks them and submits the job.
Run: PYTHONPATH=.:../repeat:.. python3 make_paste.py   (needs ../data/popqa/test.tsv and ../data/hallucination_repeat)"""
import base64, hashlib, io, json, lzma, tarfile, textwrap
import questions as q, signals
F = signals.sealed('../data/popqa/test.tsv', q.load('../data/popqa/test.tsv')); sealed = ('[\n' + ',\n'.join(json.dumps([f['kind'], f['subject'], f['gold'], f['views']], ensure_ascii=False) for f in F) + '\n]\n').encode('utf8')
NEW = {'run.py': 'run.py', 'signals.py': 'signals.py', 'combine.py': 'combine.py', 'half.py': '../versus/half.py', 'check.py': '../inside/check.py', 'start.sh': 'start.sh', 'slurm/beat.sbatch': 'slurm/beat.sbatch'}
OLD = {'questions.py': 'questions.py', 'items.py': 'items.py', 'facts.json': 'facts.json'}
read = lambda p: open(p, 'rb').read(); md5 = lambda d: hashlib.md5(d).hexdigest(); D = {**{f: read(p) for f, p in NEW.items()}, 'sealed.json': sealed}; buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w') as t:
    for f, data in D.items():
        i = tarfile.TarInfo(f); i.size = len(data); i.mode = 0o644; t.addfile(i, io.BytesIO(data))
b64 = '\n'.join(textwrap.wrap(base64.b64encode(lzma.compress(buf.getvalue(), preset=9)).decode(), 76))
want = {**{f: md5(d) for f, d in D.items()}, **{f: md5(read(f'../data/hallucination_repeat/{o}')) for f, o in OLD.items()}}; assert want['questions.py'] == md5(read('../repeat/questions.py'))
copy = ' && '.join(f'cp ~/hallucination_repeat/{o} {f}' for f, o in OLD.items())
open('paste.sh', 'w').write(f'''mkdir -p ~/hallucination_beat && cd ~/hallucination_beat && {copy} && python3 - <<'EOPATCH' && bash start.sh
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
