"""Package search: test groups of cards that work together, swapped in at once for the weakest slots - not one card at a time.
python3 package_search.py <deck> <module> <packages json> <out json> [screen games] [confirm games]
packages json: {"name": [cards...], ...}. Every card must be certified in the deck's context (cert gate); the incumbent must pass the full gate.
1. Screen: each package vs the incumbent on paired shuffles (seed A). Cuts: the first k slots of CUTS that are not needed by the package.
2. Confirm: the top packages on fresh shuffles (seed B) - kept only if the low end of the 95% range is above zero.
3. House rules: tools/check_all.py --combos on the best list (no 2-card infinite, Game Changers, colour identity).
The 14-situation adoption test (adopt.py) is still the final word."""
import sys, os, json, math, importlib, subprocess, itertools
import core, cert
deck, modname, pk, out = sys.argv[1:5]
NS = int(sys.argv[5]) if len(sys.argv) > 5 else 800; NC = int(sys.argv[6]) if len(sys.argv) > 6 else 2500
mod = importlib.import_module(modname); D, C = core.load(deck)
cert.require(deck, 'package search incumbent')
P = json.load(open(pk)); CUTS = P.pop('_cuts'); TOP = P.pop('_top', 5)
for name, cards in P.items():
    bad = [c for c in cards if not cert.certified_in(deck, c)]
    if bad: raise SystemExit('package %s has uncertified cards %s - certify first' % (name, bad))
import fastrun                                         # cached chunks: a rerun after a time-out replays nothing
def rows(d, seed, n): return [x[0] for x in fastrun.rows(mod, d, C, seed, n)]
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return round(m, 2), round(m - h, 2), round(m + h, 2)
def build(cards):
    d = list(D); cut = []
    for c in cards:
        if c == 'Forest' or c == 'Plains': pass
        s = next(x for x in CUTS if x in d and x not in cut and x not in cards)
        d[d.index(s)] = c; cut.append(s)
    return d, cut
st = json.load(open(out + '.state')) if os.path.exists(out + '.state') else {}
if 'base' not in st: st['base'] = rows(D, 4242, NS); json.dump(st, open(out + '.state', 'w'))
res = st.setdefault('screen', {})
for name, cards in P.items():
    if name in res: continue
    d, cut = build(cards); r = fastrun.gain(mod, D, d, C, 4242, NS)[:3]                 # a clearly worse package stops early
    res[name] = [r, cards, cut]; json.dump(st, open(out + '.state', 'w'))
    print('SCREEN %-34s +%s  -%s  gain %s' % (name, ' + '.join(cards), ' - '.join(cut), r), flush=True)
best = sorted(res.items(), key=lambda kv: -kv[1][0][0])[:TOP]
conf = st.setdefault('confirm', {})
if 'base2' not in st: st['base2'] = rows(D, 9191, NC); json.dump(st, open(out + '.state', 'w'))
for name, (r, cards, cut) in best:
    if name in conf or r[0] <= 0: continue
    d, cut = build(cards); r2 = ci([b - a for a, b in zip(st['base2'], rows(d, 9191, NC))])
    conf[name] = [r2, cards, cut]; json.dump(st, open(out + '.state', 'w'))
    print('CONFIRM %-33s gain on fresh shuffles %s %s' % (name, r2, 'KEEP' if r2[1] > 0 else 'drop'), flush=True)
ok = [(v[0][0], k, v) for k, v in conf.items() if v[0][1] > 0]
if ok:
    g, name, (r2, cards, cut) = max(ok); d, cut = build(cards)
    nd = deck.rstrip('/') + '_pkg'; os.makedirs(nd, exist_ok=True)
    from collections import Counter
    cnt = Counter(d); lines = ['# Commander', C, '# Deck'] + ['%d %s' % (q, n) for n, q in cnt.items() if n != C]
    open(os.path.join(nd, 'list.txt'), 'w').write('\n'.join(lines))
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'check_all.py'), nd, '--combos'], capture_output=True, text=True).stdout
    print('BEST', name, '+', cards, '-', cut, 'gain', r2, '| house rules', 'PASS' if '"verdict": "PASS"' in r else 'FAIL', '| written to', nd)
json.dump(st, open(out, 'w'))
