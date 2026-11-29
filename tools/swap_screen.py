"""Paired screen of one-card swaps (diagnostic - candidates are not yet certified): python3 tools/swap_screen.py <deck> <module> <cut> <add1|add2|...> [games]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun, importlib
deck, modn, cut, adds = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
rows = lambda d: [r[0] for r in fastrun.rows(m, d, C, 4242, N)]
b = rows(D)
for a in adds.split('|'):
    d = list(D); d[d.index(cut)] = a
    print('%-40s for %-24s gain %s' % (a, cut, fastrun.ci([q - p for p, q in zip(b, rows(d))])), flush=True)
