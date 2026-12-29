"""Do the parallel search runs give the same games as playing them one after another?  python3 fastrun_test.py
Runs as a plain script with no __main__ guard on purpose: every search tool is written that way, and that is what broke on Windows."""
import os, sys, tempfile
os.environ.update(POD='1', JOBS='4'); os.environ.setdefault('PYTHONHASHSEED', '0')
import core, fastrun, importlib
m = importlib.import_module('sim_wakanda'); D, C = core.load('../decks/wakanda_v16'); N = 1000
def play(jobs):
    fastrun.CACHE = tempfile.mkdtemp(); fastrun.JOBS = jobs; return fastrun.rows(m, D, C, 4242, N)
share = tempfile.mkdtemp()
one = play(1)
os.environ['MTG_CACHE'] = share; fastrun.CACHE = share; fastrun.JOBS = 4
many, played = fastrun.rows, []
real = fastrun.chunk
def count(mod, d, c, seed, n=fastrun.CHUNK):
    if not os.path.exists(os.path.join(fastrun.CACHE, fastrun._key(d, c, seed, n) + '.json')): played.append(seed)
    return real(mod, d, c, seed, n)
fastrun.chunk = count
par = many(m, D, C, 4242, N)
ok = [('same games as one at a time', par == one), ('played by the workers, not this process', not played)]
os.environ['POLICY_VARIANT'] = 'test'; played.clear(); many(m, D, C, 4242, 500)
ok.append(('a pilot variant is played in this process', len(played) == 2)); del os.environ['POLICY_VARIANT']
for n, v in ok: print('PASS' if v else 'FAIL', n)
sys.exit(0 if all(v for _, v in ok) else 1)
