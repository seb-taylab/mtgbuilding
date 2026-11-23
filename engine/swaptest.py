"""Paired single-swap test: python3 swaptest.py <deck> <module> <games> "<out1|out2>" "<in1|in2|...>"
For every out x in pair: gain on score (100*kill<=T8 + 50*pod win), on kill<=T10 and on pod win, with 95% range, same shuffles for both decks."""
import sys, importlib, math
import core
deck, modname, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); OUT = sys.argv[4].split('|'); IN = sys.argv[5].split('|')
mod = importlib.import_module(modname); D, C = core.load(deck)
def games(d): return mod.run(d, C, N, 31337, 'mix')[0].games
def row(g): return (100.0 * (g[0] <= 8) + 50.0 * g[1], 100.0 * (g[0] <= 10), 100.0 * g[1])
A = [row(g) for g in games(D)]
def ci(x):
    m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return m, m - h, m + h
print('base score %.1f T10 %.1f podwin %.1f' % tuple(sum(a[i] for a in A) / N for i in range(3)), flush=True)
for o in OUT:
    for c in IN:
        if c in D and 'Basic' not in core.card(c)['type']: continue
        if c.lower() not in core.IDX: print('missing', c); continue
        d = list(D); d[d.index(o)] = core.card(c)['name']; B = [row(g) for g in games(d)]
        s = ci([b[0] - a[0] for a, b in zip(A, B)]); t = ci([b[1] - a[1] for a, b in zip(A, B)]); p = ci([b[2] - a[2] for a, b in zip(A, B)])
        print('%-24s -> %-28s score %+5.2f [%+5.2f,%+5.2f] | T10 %+5.2f [%+5.2f,%+5.2f] | podwin %+5.2f [%+5.2f,%+5.2f]' % (o[:24], c[:28], *s, *t, *p), flush=True)
