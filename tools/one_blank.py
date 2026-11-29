"""Worth of one card (score with it minus a blank in its slot), paired. python3 tools/one_blank.py <deck> <module> <card> [games]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun, importlib
deck, modn, c = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
rows = lambda d: [r[0] for r in fastrun.rows(m, d, C, 4242, N)]
d = list(D); d[d.index(c)] = core.BLANK
print(c, 'worth', fastrun.ci([p - q for p, q in zip(rows(D), rows(d))]))
