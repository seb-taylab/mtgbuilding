"""Paired screen of multi-card packages (combo pieces): python3 tools/pkg_screen.py <deck> <module> "cut1+cut2>add1+add2;cut>add;..." [games]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun, importlib
deck, modn, pk = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
rows = lambda d: [r[0] for r in fastrun.rows(m, d, C, 4242, N)]
b = rows(D)
for p in pk.split(';'):
    cuts, adds = [x.split('+') for x in p.split('>')]; d = list(D)
    for c, a in zip(cuts, adds): d[d.index(c)] = a
    print('%-60s gain %s' % (p[:60], fastrun.ci([q - pp for pp, q in zip(b, rows(d))])), flush=True)
