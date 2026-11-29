"""Pilot audit: worth of every nonland card in a deck (with it minus a blank), paired. Flags cards whose worth is clearly negative -
either the card is bad here or the pilot misplays it. python3 tools/neg_sweep.py <deck> <module> [games]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun, importlib
deck, modn = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 800
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
rows = lambda d: [r[0] for r in fastrun.rows(m, d, C, 4242, N)]
base = rows(D); out = []
for c in sorted(set(D)):
    if core.card(c)['type'].startswith('Basic') or 'Land' in core.card(c)['type']: continue
    d = list(D); d[d.index(c)] = core.BLANK
    g, lo, hi = fastrun.ci([p - q for p, q in zip(base, rows(d))])[:3]
    out.append((g, lo, hi, c)); print('%-34s %6.2f [%6.2f, %6.2f]%s' % (c, g, lo, hi, '  <-- NEGATIVE' if hi < 0 else ''), flush=True)
print('\nclearly negative:', [c for g, lo, hi, c in out if hi < 0] or 'none')
