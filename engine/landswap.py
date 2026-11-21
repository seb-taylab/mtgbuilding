import sys, json, core, importlib
deck, modn, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); swaps = json.loads(sys.argv[4])
M = importlib.import_module(modn); D, C = core.load(deck)
d = list(D)
for a, b in swaps: d[d.index(a)] = b
out = {}
for k, x in (('before', D), ('after', d)):
    K, _ = M.run(x, C, N, 3131, 'pod'); G, _ = M.run(x, C, N, 3132, 'gold')
    out[k] = dict(pod_T8=core.cum(K, 8), pod_T12=core.cum(K, 12), pod_win=core.podwin(K), gold_T8=core.cum(G, 8)); print(deck, k, out[k], flush=True)
json.dump(dict(fin=out, deck=d, cmd=C, swaps=swaps), open(f'../results/landswap_{deck}.json', 'w'), indent=1)
