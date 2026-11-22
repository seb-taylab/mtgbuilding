"""Greedy tuner for core-based deck sims. Objective = win by T8 vs pod + half the pod-win %.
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
pool = [core.card(n)['name'] for n in dict.fromkeys(pool) if ok(n)]
pool = [n for n in pool if n not in D and 'Land' not in core.card(n)['type'] and (gc_in < 3 or not core.card(n).get('gc'))]
if BASIC: pool.append(BASIC)
# removal and counters are now valued by core.interact (IVAL); only partially-modelled protection stays uncuttable
INTER = re.compile(r'protection from|indestructible|hexproof|phase out' if core.IVAL else r'counter target|destroy target|exile target|return target|protection from|indestructible|hexproof', re.I)
def obj(d, N, seed):
    K, _ = mod.run(d, CMD, N, seed, 'pod'); return core.cum(K, 8) + core.podwin(K) / 2, K
t0 = time.time()
b, _ = obj(D, NL, 701); loo = []
for c in dict.fromkeys(D):
    if c == CMD or 'Land' in core.card(c)['type'] or INTER.search(core.card(c)['text'] or ''): continue
    dd = list(D); dd[dd.index(c)] = 'Wastes' if 'Wastes'.lower() in core.IDX else D[0]
    loo.append((round(b - obj(dd, NL, 701)[0], 2), c))
loo.sort(); print('pool', len(pool), 'LOO bottom', loo[:10], round(time.time() - t0), flush=True)
slot = loo[0][1]; sc = []
b0, _ = obj(D, NS, 702)
for c in pool:
    dd = list(D); dd[dd.index(slot)] = c; sc.append((round(obj(dd, NS, 702)[0] - b0, 2), c))
sc.sort(reverse=True); print('screen top', sc[:15], round(time.time() - t0), flush=True)
top = [c for v, c in sc[:12] if v > 0]
cur = list(D); acc = []
for s in [c for v, c in loo[:8]]:
    B, _ = obj(cur, NG, 703); best = None
    for c in top:
        if c in cur and c != BASIC: continue
        dd = list(cur); dd[dd.index(s)] = c; v, _ = obj(dd, NG, 703)
        if best is None or v > best[0]: best = (v, c)
    if best and best[0] - B >= 2.5:
        cur[cur.index(s)] = best[1]; acc.append((s, best[1], round(best[0] - B, 1))); print('ACCEPT', acc[-1], flush=True)
    else: print('keep', s, best and (round(best[0] - B, 1), best[1]), flush=True)
fin = {}
for k, d in (('before', D), ('after', cur)):
    K, _ = mod.run(d, CMD, NF, 909, 'pod'); G, _ = mod.run(d, CMD, NF, 910, 'gold')
    fin[k] = dict(pod_T8=core.cum(K, 8), pod_T10=core.cum(K, 10), pod_T12=core.cum(K, 12), pod_win=core.podwin(K), gold_T8=core.cum(G, 8))
print('FIN', fin, round(time.time() - t0), flush=True)
json.dump(dict(loo=loo, screen=sc, accepted=acc, fin=fin, deck=cur, cmd=CMD), open(out, 'w'), indent=1)
