"""python3 quick.py <deck> <module> [games]: kill by T8, pod win and selected stats."""
import sys, importlib, collections, core
d, m = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
D, C = core.load(d); r = importlib.import_module(m).run(D, C, N, 7, 'mix')
gs = r[0].games; st = collections.Counter()
print(d, 'T8 %.1f' % (100 * sum(g[0] <= 8 for g in gs) / len(gs)), 'pod %.1f' % (100 * sum(g[1] for g in gs) / len(gs)))
try:
    S = r[1]
    if S: print({k: v for k, v in S.items() if any(x in k for x in ('pact', 'harmon', 'tutor_miss', 'miss:', 'soft'))})
except Exception as e: print(e)
