"""Dead-weight check (29 Nov): each distinct nonland card replaced by an empty slot, same shuffles. A card whose blank costs nothing
(or helps) is not pulling its weight in the model. python3 tools/blank_test.py <deck> <module> [games] [out json]"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, fastrun, importlib
deck, modn = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000; out = os.path.abspath(os.path.join(HERE, '..', sys.argv[4])) if len(sys.argv) > 4 else None   # relative to the repo root
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
rows = lambda d: [r[0] for r in fastrun.rows(m, d, C, 4242, N)]
b = rows(D); res = []
for c in dict.fromkeys(D):
    if c == C or core.card(c)['type'].startswith('Basic') or 'Land' in core.card(c)['type'] and '//' not in c: continue
    d = list(D); d[d.index(c)] = core.BLANK
    g = fastrun.ci([p - q for p, q in zip(b, rows(d))])                 # what the card is worth: score with it minus score without it
    res.append((g, c)); print('%-40s worth %+6.2f [%+6.2f, %+6.2f]' % (c, *g), flush=True)
res.sort()
print('\nweakest:', [(c, round(g[0], 2)) for g, c in res[:12]])
if out: json.dump([(c, g) for g, c in res], open(out, 'w'), indent=1)
