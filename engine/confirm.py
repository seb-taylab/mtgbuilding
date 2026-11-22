"""Re-test a tuner result swap by swap on fresh paired games: python3 confirm.py <base deck> <sim module> <tuner json> [games] [drop=card,card]
Each accepted swap is reverted on its own; a swap stays only if taking it back costs a statistically real amount."""
import sys, json, math, importlib, core
base, modname, jf = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 8000
drop = set(sys.argv[5].split('=')[1].split(',')) if len(sys.argv) > 5 else set()
mod = importlib.import_module(modname); D, cmd = core.load(base); J = json.load(open(jf))
swaps = [(a[0], a[1]) for a in J['accepted'] if a[1] not in drop]
def build(sw):
    d = list(D)
    for o, n in sw: d[d.index(o)] = n
    return d
def g(d, seed):
    K, _ = core.run(d, cmd, mod.MOD, N, seed, 'mix', trace=True); return [100.0 * (x[0] <= 8) + 50.0 * x[1] for x in K.games], K
def diff(a, b):
    dd = [y - x for x, y in zip(a, b)]; m = sum(dd) / N; se = math.sqrt(sum((v - m) ** 2 for v in dd) / (N - 1) / N); return round(m, 2), round(m - 1.96 * se, 2), round(m + 1.96 * se, 2)
keep = list(swaps)
for rnd in range(2):
    full, _ = g(build(keep), 8800 + rnd); out = []
    for sw in list(keep):
        r, _ = g(build([x for x in keep if x != sw]), 8800 + rnd); d = diff(r, full)   # gain from having this swap
        print(rnd, 'swap', sw, 'gain', d, 'REAL' if d[1] > 0 else 'drop', flush=True)
        if d[1] <= 0: out.append(sw)
    if not out: break
    keep = [x for x in keep if x not in out]
b, Kb = g(D, 9900); f, Kf = g(build(keep), 9900)
print('KEEP', keep); print('TOTAL gain', diff(b, f))
for nm, K in (('before', Kb), ('after', Kf)): print(nm, 'T8', core.cum(K, 8), 'T12', core.cum(K, 12), 'podwin', K.pw, 'first', core.podwin(K, seat='first'), 'last', core.podwin(K, seat='last'))
json.dump(dict(keep=keep, deck=build(keep), cmd=cmd), open(jf.replace('.json', '_confirmed.json'), 'w'), indent=1)
