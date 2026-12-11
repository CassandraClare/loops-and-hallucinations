"""Build paste.sh: one block the user pastes on the cluster. It unpacks the files into ~/hallucination_inside, copies what it needs from ~/hallucination_repeat, checks them and submits the job.
Run: python3 make_paste.py   (needs the repeat test's results in ../data/hallucination_repeat)"""
import base64, hashlib, io, lzma, tarfile, textwrap
NEW = ['run.py', 'check.py', 'start.sh', 'slurm/inside.sbatch']; OLD = {'questions.py': 'questions.py', 'score.py': 'score.py', 'items.py': 'items.py', 'facts.json': 'facts.json',
                                                                     'old_answers.json': 'results/answers.json', 'old_results.json': 'results/results.json'}
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest(); buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w') as t:
    for f in NEW:
        data = open(f, 'rb').read(); i = tarfile.TarInfo(f); i.size = len(data); i.mode = 0o644; t.addfile(i, io.BytesIO(data))
b64 = '\n'.join(textwrap.wrap(base64.b64encode(lzma.compress(buf.getvalue(), preset=9)).decode(), 76))
want = {f: md5(f) for f in NEW}; want.update({f: md5(f'../data/hallucination_repeat/{o}') for f, o in OLD.items()})
for f in ('questions.py', 'score.py'):
    assert md5(f'../repeat/{f}') == want[f], f
copy = ' && '.join(f'cp ~/hallucination_repeat/{o} {f}' for f, o in OLD.items())
open('paste.sh', 'w').write(f'''mkdir -p ~/hallucination_inside && cd ~/hallucination_inside && {copy} && python3 - <<'EOPATCH' && bash start.sh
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
