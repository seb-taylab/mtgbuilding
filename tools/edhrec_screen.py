"""Screen the commander's most-played EDHREC cards that the deck does not run (29 Nov). Each candidate replaces the deck's weakest card (from its
dead-weight check) in a paired run with early stopping. Diagnostic: a winner still needs certification and the gate.
python3 tools/edhrec_screen.py <deck> <module> <cut> [top N] [games]"""
import sys, os, json, re, csv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine')); os.chdir(os.path.join(ROOT, 'engine'))
import core, fastrun, importlib
sys.path.insert(0, HERE); from edhrec_pull import slug
deck, modn, cut = sys.argv[1:4]; TOP = int(sys.argv[4]) if len(sys.argv) > 4 else 30; N = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck); ci = set(core.card(C)['ci'])
E = json.load(open(os.path.join(ROOT, 'research', 'edhrec', slug(C) + '.json')))
own = {r['card']: int(r['real'] or 0) + int(r['proxy_printed'] or 0) for r in csv.DictReader(open(os.path.join(ROOT, 'inventory', 'collection.csv')))}
gc = sum(1 for n in set(D) if core.card(n).get('gc'))
src = open(modn + '.py').read()
cands = []
for n, e in E.items():
    if n in D or n == C: continue
    try: c = core.card(n)
    except Exception: continue
    if not set(c['ci']) <= ci or 'Basic' in c['type'] or (c.get('gc') and gc >= 3): continue
    cands.append((-(e['decks'] / max(1, e['potential'])), n, e))
cands.sort()
out = []
for _, n, e in cands[:TOP]:
    d = list(D); d[d.index(cut)] = n
    mu, lo, hi, played = fastrun.gain(m, D, d, C, 4242, N)
    known = n in src or 'Land' in core.card(n)['type']
    out.append((mu, lo, hi, n, round(100 * e['decks'] / max(1, e['potential'])), own.get(n, 0), known, played))
    print('%-38s incl %3d%%  owned %d  module-coded %-5s  gain %+5.2f [%+5.2f, %+5.2f] (%d games)' % (n, out[-1][4], out[-1][5], known, mu, lo, hi, played), flush=True)
out.sort(reverse=True)
json.dump(out, open(os.path.join(ROOT, 'results', 'edhrec_screen_%s.json' % deck), 'w'), indent=1)
print('\nbest:', [(o[3], o[0]) for o in out[:8]])
