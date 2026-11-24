"""Finish a tune_keep run that hit the time limit: python3 tune_cont.py <deck> <module> "<out1>out1>in1;..." "<slot1|slot2>" "<cand1|cand2>" <out json> [games]
Starts from the deck with the already-accepted swaps, then runs the same greedy + fresh re-test on the remaining slots, and the whole-list test."""
import sys, importlib, math, json
import core
deck, modname, done, slots, top, out = sys.argv[1:7]; N = int(sys.argv[7]) if len(sys.argv) > 7 else 2000
mod = importlib.import_module(modname); D, C = core.load(deck)
def rows(d, seed, n=None): return [(100.0 * (g[0] <= 8) + 50.0 * g[1], 100.0 * g[1]) for g in mod.run(d, C, n or N, seed, 'mix')[0].games]
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return round(m, 2), round(m - h, 2), round(m + h, 2)
def gain(A, B, i=0): return ci([b[i] - a[i] for a, b in zip(A, B)])
cur = list(D); acc = []
for p in done.split(';'):
    o, i = p.split('>'); cur[cur.index(o)] = i; acc.append((o, i, 'from earlier run'))
top = top.split('|')
for s in slots.split('|'):
    B0 = rows(cur, 12); best = None
    for c in top:
        if c in cur and 'Basic' not in core.card(c)['type']: continue
        d = list(cur); d[d.index(s)] = c; g = gain(B0, rows(d, 12))
        if best is None or g[0] > best[0][0]: best = (g, c)
    if best and best[0][1] > 0:
        d = list(cur); d[d.index(s)] = best[1]; g2 = gain(rows(cur, 13), rows(d, 13))
        if g2[1] > 0: cur = d; acc.append((s, best[1], g2)); print('ACCEPT', s, '->', best[1], g2, flush=True); continue
        print('failed fresh re-test', s, '->', best[1], g2, flush=True)
    else: print('keep', s, best, flush=True)
X, Y = rows(D, 14), rows(cur, 14)
print('WHOLE LIST on fresh shuffles: score', gain(X, Y), 'pod win', gain(X, Y, 1), flush=True)
json.dump(dict(accepted=acc, deck=cur, cmd=C), open(out, 'w'), indent=1)
