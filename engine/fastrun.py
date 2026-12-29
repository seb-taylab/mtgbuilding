"""Speed layer for searches (owner, 26 Nov: searches kept dying at the 2-hour limit).

1. Chunked, cached runs: a deck is played in chunks of CHUNK games, chunk i on its own seed. Every chunk's per-game scores are
   saved to ../cache/ keyed by (deck list, commander, seed, chunk, engine fingerprint). A rerun after a time-out, another
   script, or the same baseline used by two searches costs nothing. The fingerprint covers every engine file and every model
   setting in the environment, so a model change can never reuse old results.
2. Early stopping: a challenger is played chunk by chunk against the same chunks of the baseline (still paired) and dropped
   as soon as its 95% range is wholly below zero (after MINCH chunks). Most candidates in a search are clearly worse, so most
   of the time is saved there. A candidate that is not clearly worse is played to the full count - accepts are never cut short.
Score per game = 100 x (kill by turn 8) + 50 x pod win, as everywhere else.
"""
import re, os, json, hashlib, math, glob
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get('MTG_CACHE') or os.path.join(HERE, '..', 'cache')
CHUNK = int(os.environ.get('CHUNK', '250')); MINCH = int(os.environ.get('MINCH', '2'))
ENVKEYS = ('POD', 'POD2', 'POL', 'KHANDI', 'SEPHFREE', 'ATKUS', 'XDMG', 'IVAL', 'MUSTP', 'DSHIFT', 'MODE', 'ANSTHR', 'POLICY', 'SEATRULE', 'SEATFIX',
           'FOCUS', 'LOCK', 'HOLDMANA', 'REPEAT', 'WIPEOPP', 'PIVOT', 'PIVOTTAX', 'WAIT', 'HASTE', 'SSTARGET', 'FLOOR', 'PODSRC', 'SPLITEQ')
_FP = None
NOT_GAME = {'JOBS', 'CHUNK', 'MINCH', '_CHILD', 'AUDIT', 'PAIRK', 'NSLOT', 'NCUT', 'CUTG', 'PRE', 'PREKEEP', 'MTG_CACHE'}   # run plumbing, not game rules or pilot
def fingerprint():
    """Engine code + every environment setting the engine reads. The setting names are found by scanning the engine source for
    os.environ.get('X' (owner, 27 Nov: a hand-kept list missed GENJI, so a GENJI=0 test would have reused GENJI=1 games).
    The code hash is computed once; the settings part is read on every call, so a setting changed mid-run is never missed."""
    global _FP, _KEYS
    if _FP is None:
        h = hashlib.sha256(); keys = set(ENVKEYS) | {'POLICY_VARIANT'}      # a pilot-policy A/B (tools/policy_ab.py) gets its own cache
        for f in sorted(glob.glob(os.path.join(HERE, '*.py'))):
            src = open(f, 'rb').read()
            if os.path.basename(f).startswith(('cert', 'tune', 'package', 'robust', 'adopt', 'fastrun', 'pair_search', 'pilot', 'p0_', 'ss_probe')): continue   # search scripts do not change game results
            h.update(src)
            if '_pre' not in os.path.basename(f): keys |= set(re.findall(r"os\.environ\.get\(['\"]([A-Z0-9_]+)['\"]", src.decode('utf-8', 'ignore')))
        _FP = h.hexdigest()[:16]; _KEYS = sorted(keys - NOT_GAME)
    return _FP + hashlib.sha256(json.dumps({k: os.environ.get(k) for k in _KEYS}, sort_keys=True).encode()).hexdigest()[:8]
_KEYS = None
def _key(d, C, seed, n):
    return hashlib.sha256(json.dumps([sorted(d), C, seed, n, fingerprint()]).encode()).hexdigest()[:24]
def chunk(mod, d, C, seed, n=CHUNK):
    """Per-game (score, pod-win%) for one chunk, from the cache when possible."""
    os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, _key(d, C, seed, n) + '.json')
    if os.path.exists(p):
        try: return [tuple(x) for x in json.load(open(p))]
        except Exception: pass
    R = mod.run(d, C, n, seed, os.environ.get('MODE', 'mix'))[0]
    rows = [(100.0 * (g[0] <= 8) + 50.0 * g[1], 100.0 * g[1]) for g in R.games]
    tmp = '%s.%d.tmp' % (p, os.getpid())                    # one per process: two processes may play the same chunk
    with open(tmp, 'w') as f: json.dump(rows, f)             # closed before the rename (Windows refuses to move an open file)
    try: os.replace(tmp, p)
    except PermissionError: os.remove(tmp)                   # Windows: another process has the same finished chunk open
    return rows
JOBS = int(os.environ.get('JOBS', os.cpu_count() or 1)); _POOL = None
def _work(a):
    import importlib; modname, d, C, seed, n = a; return chunk(importlib.import_module(modname), d, C, seed, n)
class _Procs:
    """Worker processes for systems without fork (Windows). Each one runs this file with --serve, reads tasks as JSON lines and leaves its
    rows in the cache. The search scripts have no __main__ guard, so multiprocessing's spawn would run the whole script again in every worker."""
    def __init__(self, n):
        import subprocess, sys
        env = dict(os.environ, JOBS='1'); env.setdefault('PYTHONHASHSEED', '0')
        self.p = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env, text=True, encoding='utf-8') for _ in range(n)]
    def map(self, _, tasks):
        import queue, threading
        q = queue.SimpleQueue(); err = []
        for t in tasks: q.put(t)
        def drive(w):
            while not err:
                try: t = q.get_nowait()
                except queue.Empty: return
                try: w.stdin.write(json.dumps(t) + '\n'); w.stdin.flush(); a = w.stdout.readline().strip()
                except OSError as e: a = repr(e)
                if a != 'ok': err.append(a or 'worker stopped (its error is printed above)')
        th = [threading.Thread(target=drive, args=(w,)) for w in self.p]
        for t in th: t.start()
        for t in th: t.join()
        if err: raise RuntimeError('fastrun worker failed: ' + err[0])
def _pool():
    import multiprocessing as mp
    return mp.get_context('fork').Pool(JOBS) if 'fork' in mp.get_all_start_methods() else _Procs(JOBS)
def many(mod, tasks):
    """Several chunks at once on every core: tasks = [(list, seed)]. Cached chunks are read, missing ones are played in parallel."""
    global _POOL
    todo = [(d, sd) for d, sd in tasks if not os.path.exists(os.path.join(CACHE, _key(d, C_OF[0], sd, CHUNK) + '.json'))] if C_OF else tasks
    if JOBS > 1 and len(todo) > 1 and not os.environ.get('POLICY_VARIANT'):      # a pilot variant is patched into this process only: workers would play (and cache) the normal pilot
        if _POOL is None: _POOL = _pool()
        _POOL.map(_work, [(mod.__name__, d, C_OF[0], sd, CHUNK) for d, sd in todo])
    return [chunk(mod, d, C_OF[0], sd) for d, sd in tasks]
C_OF = []
def rows(mod, d, C, seed, n):
    """n games as ceil(n / CHUNK) cached chunks; chunk i uses seed*1009 + i (the same chunks for every deck, so comparisons stay paired)."""
    C_OF[:] = [C]; out = []
    for r in many(mod, [(d, seed * 1009 + i) for i in range(max(1, math.ceil(n / CHUNK)))]): out += r
    return out[:n] if n >= CHUNK else out
def ci(x):
    m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / max(1, len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x))
    return round(m, 2), round(m - h, 2), round(m + h, 2)
def gain(mod, base, d, C, seed, n, i=0, early=True):
    """Paired gain of list d over list base. With early=True, stop once the 95% range is wholly below zero. Returns (mean, lo, hi, games played)."""
    diffs = []; k = max(1, math.ceil(n / CHUNK))
    C_OF[:] = [C]
    for j in range(k):
        a, b = many(mod, [(base, seed * 1009 + j), (d, seed * 1009 + j)])
        diffs += [y[i] - x[i] for x, y in zip(a, b)]
        if early and j + 1 >= MINCH and j + 1 < k:
            m, lo, hi = ci(diffs)
            if hi < 0: return m, lo, hi, len(diffs)
    m, lo, hi = ci(diffs); return m, lo, hi, len(diffs)
if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--serve']:
        out, sys.stdout = sys.stdout, sys.stderr             # stray prints from a sim must not be read as an answer
        for line in sys.stdin: _work(json.loads(line)); print('ok', file=out, flush=True)
