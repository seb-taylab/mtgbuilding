import sys, importlib, core, itertools
deck, mod, cuts, adds = sys.argv[1], sys.argv[2], sys.argv[3].split('|'), sys.argv[4].split('|')
M = importlib.import_module(mod); D, C = core.load(deck)
def obj(d, N=3000, seed=4242):
    K, _ = core.run(d, C, M.MOD, N, seed, 'pod'); return core.cum(K, 8) + core.podwin(K) / 2, core.cum(K, 8), core.podwin(K)
b = obj(D); print(deck, 'base', b, flush=True)
res = []
for k in (1, 2):
    for a in itertools.combinations(adds, k):
        d = list(D)
        for cut, add in zip(cuts, a): d[d.index(cut)] = add
        v = obj(d); res.append((round(v[0] - b[0], 1), a, v)); print(round(v[0] - b[0], 1), a, v, flush=True)
