import json, time, re
exec(open('ar_b2.py').read().split("t0 = time.time()")[0])
V = json.load(open('../b2/ar_r3.json'))['deck']
import csv, collections
own = collections.Counter(); used = collections.Counter()
for r in csv.DictReader(open('../mtg-engine/inventory/collection.csv')):
    if r['card'].lower() in idx: own[U[idx[r['card'].lower()]]['name']] += int(r['real'] or 0) + int(r['proxy_printed'] or 0)
for r in csv.DictReader(open('../mtg-engine/inventory/allocations.csv')):
    if r['source'] == 'have' and r['card'].lower() in idx: used[U[idx[r['card'].lower()]]['name']] += int(r['qty'])
fr = {n: 1 for n in own if own[n] > used[n]}
def ok(n):
    u = U[idx[n.lower()]]
    return set(u['ci']) <= {'U'} and not u.get('gc') and 'Land' not in u['type'] and not re.search(r'monarch|initiative', (u['text'] or '').lower())
owned = [n for n in fr if ok(n) and 'Artifact' in U[idx[n.lower()]]['type']]
coded = ['Kuldotha Forgemaster','Master of Etherium','Steel Overseer','Whirler Rogue','Spine of Ish Sah','Thought Monitor','Chief of the Foundry','Coldsteel Heart','Thran Dynamo','Worn Powerstone','Prismatic Lens','Fellwar Stone','Darksteel Citadel','Shuri, Wakandan Inventor','Palladium Myr']
cand = list(dict.fromkeys([c for c in owned + coded if c not in V and c.lower() in idx and ok(c)]))
for c in cand + V: ensure(c)
def obj(d, N, seed): return wr(d, N, seed, 'disrupt', 8) + wr(d, N, seed + 1, 'disrupt', 12) / 2
t0 = time.time(); base = obj(V, 2000, 801); loo = []
NOINT = lambda c: not re.search(r'counter target|Force of|Swan Song|Flusterstorm|Trickbind', c + ' ' + (A.C[c].get('text') or ''))
for c in dict.fromkeys(V):
    if c == 'Arcum Dagsson' or 'Land' in A.C[c]['type'] or not NOINT(c): continue
    d = list(V); d[d.index(c)] = 'BLANK'; loo.append((round(base - obj(d, 2000, 801), 1), c))
loo.sort(); print('LOO bottom (non-interaction)', loo[:10], flush=True)
slot = loo[0][1]; b0 = obj(V, 1500, 802); sc = []
for c in cand:
    d = list(V); d[d.index(slot)] = c; sc.append((obj(d, 1500, 802), c))
sc.sort(reverse=True); print('screen', [(round(v - b0, 1), c, 'own' if c in fr else 'print') for v, c in sc[:15]], flush=True)
top = [c for v, c in sc[:6]]; cur = list(V); acc = []
for s in [c for v, c in loo[:5]]:
    B = obj(cur, 4000, 803); best = None
    for c in top:
        if c in cur: continue
        d = list(cur); d[d.index(s)] = c; v = obj(d, 4000, 803)
        if best is None or v > best[0]: best = (v, c)
    if best and best[0] - B >= 3.0: cur[cur.index(s)] = best[1]; acc.append((s, best[1], round(best[0] - B, 1))); print('ACCEPT', acc[-1], flush=True)
    else: print('keep', s, best and (round(best[0] - B, 1), best[1]), flush=True)
fin = {k: dict(disrupt_T8=round(wr(x, 12000, 904, 'disrupt', 8), 1), disrupt_T12=round(wr(x, 12000, 904), 1), no_synth=round(ns(x, 12000, 905), 1), gold_T8=round(wr(x, 12000, 906, 'gold', 8), 1)) for k, x in (('v5.3', V), ('v5.4', cur))}
json.dump(dict(loo=loo, screen=[(round(v - b0, 1), c) for v, c in sc], accepted=acc, fin=fin, deck=cur), open('../b2/ar_t8.json', 'w'), indent=1); print('FIN', fin, round(time.time() - t0))
