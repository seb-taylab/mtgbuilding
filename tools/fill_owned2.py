"""Today's list, step 2: rank every on-hand candidate against an empty slot once (same shuffles), fill the open slots with the best,
then test land counts (k of the weakest picks swapped for basics) and keep the best on fresh shuffles.
python3 tools/fill_owned2.py <deck dir with Empty Slots> <module> <cands json> <out deck> [rank games] [land-test games]"""
import sys, os, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, cert, fastrun, importlib
src, modn, cj, outn = sys.argv[1:5]; N1 = int(sys.argv[5]) if len(sys.argv) > 5 else 1000; N2 = int(sys.argv[6]) if len(sys.argv) > 6 else 4000
mod = importlib.import_module(modn); D, C = core.load('../decks/' + src)
rows = lambda d, n, s: [r[0] for r in fastrun.rows(mod, d, C, s, n)]
def put(d, c): d = list(d); d[d.index(core.BLANK)] = c; return d
cands = [c for c in json.load(open(cj)) if c not in D]
b = rows(D, N1, 31); sc = []
for c in cands:
    g = fastrun.ci([p - q for p, q in zip(rows(put(D, c), N1, 31), b)]); sc.append((g, c)); print('RANK %-34s %s' % (c, g), flush=True)
sc.sort(reverse=True); open_ = D.count(core.BLANK); picks = [c for _, c in sc[:open_]]
print('PICKS', picks, flush=True)
def build(k):
    d = list(D)
    for c in picks[:open_ - k]: d = put(d, c)
    for i in range(k): d = put(d, 'Plains' if i % 2 == 0 else 'Forest')
    return d
base = build(0); rb = rows(base, N2, 9393); best = (0, 0.0)
for k in (2, 4, 6):
    g = fastrun.ci([p - q for p, q in zip(rows(build(k), N2, 9393), rb)]); print('LANDS +%d (weakest %d picks -> basics) vs all picks: %s' % (k, k, g), flush=True)
    if g[1] > 0 and g[0] > best[1]: best = (k, g[0])
d = build(best[0]); cnt = collections.Counter(d)
os.makedirs('../decks/' + outn, exist_ok=True)
with open('../decks/%s/list.txt' % outn, 'w') as f:
    f.write('# Commander\n%s\n# Deck\n' % C)
    for n, q in cnt.items():
        if n != C: f.write('%d %s\n' % (q, n))
print('WROTE %s with %d extra basics; picks used: %s' % (outn, best[0], picks[:open_ - best[0]]), flush=True)
