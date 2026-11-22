"""Significance tuner (v3). Objective per game = win by T8 + half the pod-win chance, compared on PAIRED shuffles.
A swap is accepted only if, on fresh seeds, the 95% range of its paired gain is above zero (no fixed point threshold).
Pool: EDHREC cards for the commander (>=12% inclusion) + owned spares, in colour identity, no monarch/initiative,
Game Changers only if the deck has fewer than 3. Swaps are judged on paired seeds; accepted swaps confirmed on fresh seeds."""
import sys, os, json, re, csv, collections, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
deck, modname, slug, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
NL, NS, NG, NF = [int(x) for x in sys.argv[5].split(',')]
mod = importlib.import_module(modname)
if deck.endswith('.json'):
    _j = json.load(open(deck)); D, CMD = _j['deck'], _j['cmd']
else:
    D, CMD = core.load(deck)
BASIC = sys.argv[6] if len(sys.argv) > 6 else None
S = os.path.join(os.path.dirname(__file__), '..', '..')
ci = set(core.card(CMD)['ci'])
def ok(n):
    if n.lower() not in core.IDX: return False
    u = core.card(n)
    if not set(u['ci']) <= ci or 'Basic' in u['type']: return False
    if re.search(r'monarch|initiative', (u['text'] or '').lower()): return False
    return True
gc_in = sum(1 for n in set(D) if core.card(n).get('gc'))
j = json.load(open(os.path.join(S, 'b2', 'edh', slug + '.json')))
pool = []
for cl in j['container']['json_dict']['cardlists']:
    for cv in cl['cardviews']:
        inc = cv.get('num_decks', 0) / max(1, cv.get('potential_decks', 1))
        if inc >= float(os.environ.get('MININC', '0.08')): pool.append(cv['name'])
own = collections.Counter(); used = collections.Counter()
for r in csv.DictReader(open(os.path.join(os.path.dirname(__file__), '..', 'inventory', 'collection.csv'))):
    if r['card'].lower() in core.IDX: own[core.card(r['card'])['name']] += int(r['real'] or 0) + int(r['proxy_printed'] or 0)
for r in csv.DictReader(open(os.path.join(os.path.dirname(__file__), '..', 'inventory', 'allocations.csv'))):
    if r['source'] == 'have' and r['card'].lower() in core.IDX: used[core.card(r['card'])['name']] += int(r['qty'])
pool += [n for n in own if own[n] > used[n]] if os.environ.get('OWNED', '1') == '1' else []
pool += [x.strip() for x in os.environ.get('EXTRA', '').split('|') if x.strip()]
pool = [core.card(n)['name'] for n in dict.fromkeys(pool) if ok(n)]
pool = [n for n in pool if n not in D and 'Land' not in core.card(n)['type'] and (gc_in < 3 or not core.card(n).get('gc'))]
if BASIC: pool.append(BASIC)
# removal and counters are now valued by core.interact (IVAL); only partially-modelled protection stays uncuttable
INTER = re.compile(r'protection from|indestructible|hexproof|phase out' if core.IVAL else r'counter target|destroy target|exile target|return target|protection from|indestructible|hexproof', re.I)
import math
NC = int(os.environ.get('NC', '6000')); MODE = os.environ.get('MODE', 'mix')
def games(d, N, seed):
    K, _ = mod.run.__globals__['core'].run(d, CMD, mod.MOD, N, seed, MODE, trace=True)
    return [100.0 * (t <= 8) + 50.0 * w for t, w, _, _ in K.games], K
def diff(base, d, N, seed):
    x, _ = games(d, N, seed); dd = [b - a for a, b in zip(base, x)]; m = sum(dd) / N
    se = math.sqrt(sum((v - m) ** 2 for v in dd) / (N - 1) / N); return m, se
t0 = time.time()
b, _ = games(D, NL, 701); loo = []
for c in dict.fromkeys(D):
    if c == CMD or 'Land' in core.card(c)['type'] or INTER.search(core.card(c)['text'] or ''): continue
    dd = list(D); dd[dd.index(c)] = 'Wastes'
    m, se = diff(b, dd, NL, 701); loo.append((round(-m, 2), c))
loo.sort(); print('pool', len(pool), 'LOO bottom', loo[:12], round(time.time() - t0), flush=True)
slots = [c for v, c in loo[:10]]
b0, _ = games(D, NS, 702); sc = collections.defaultdict(float)
for slot in slots[:2]:                      # screen against the two weakest slots, keep each card's better showing
    for c in pool:
        dd = list(D); dd[dd.index(slot)] = c; m, se = diff(b0, dd, NS, 702); sc[c] = max(sc.get(c, -99), round(m, 2))
sc = sorted(((v, c) for c, v in sc.items()), reverse=True); print('screen top', sc[:16], round(time.time() - t0), flush=True)
top = [c for v, c in sc[:14] if v > 0]
cur = list(D); acc = []; rej = []
for s in slots:
    if s not in cur: continue
    B, _ = games(cur, NG, 703); best = None
    for c in top:
        if c in cur and c != BASIC: continue
        dd = list(cur); dd[dd.index(s)] = c; m, se = diff(B, dd, NG, 703)
        if best is None or m > best[0]: best = (m, se, c)
    if not best or best[0] - 1.0 * best[1] <= 0: print('keep', s, best and (round(best[0], 2), best[2]), flush=True); continue
    dd = list(cur); dd[dd.index(s)] = best[2]
    Bc, _ = games(cur, NC, 7000 + len(acc) + len(rej)); m, se = diff(Bc, dd, NC, 7000 + len(acc) + len(rej))   # fresh seeds: removes winner's curse
    if m - 1.96 * se > 0:
        cur = dd; acc.append((s, best[2], round(m, 2), round(m - 1.96 * se, 2), round(m + 1.96 * se, 2))); print('ACCEPT', acc[-1], flush=True)
    else: rej.append((s, best[2], round(m, 2), round(se, 2))); print('NOISE', rej[-1], flush=True)
fin = {}
Ka = games(D, NF, 909)[1]; Kb = games(cur, NF, 909)[1]
for k, K in (('before', Ka), ('after', Kb)):
    fin[k] = dict(pod_T8=core.cum(K, 8), pod_T10=core.cum(K, 10), pod_T12=core.cum(K, 12), pod_win=core.podwin(K), first=core.podwin(K, seat='first'), last=core.podwin(K, seat='last'))
print('FIN', fin, round(time.time() - t0), flush=True)
json.dump(dict(loo=loo, screen=sc, accepted=acc, noise=rej, fin=fin, deck=cur, cmd=CMD), open(out, 'w'), indent=1)
