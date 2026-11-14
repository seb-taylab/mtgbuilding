import json, time, re
exec(open('ar_b2.py').read().split("t0 = time.time()")[0])
V = json.load(open('../b2/ar_joint.json'))['decks']['drop 5 weakest']
Pl = json.load(open('../b2/pool.json')); fr = Pl['free']
SRC = open('sim_arcum.py').read()
def ok(n):
    u = U[idx[n.lower()]]
    return set(u['ci']) <= {'U'} and not u.get('gc') and 'Land' not in u['type'] and not re.search(r'monarch|initiative', (u['text'] or '').lower())
owned = [n for n in fr if ok(n) and 'Artifact' in U[idx[n.lower()]]['type'] and n not in V]
coded = ['Kuldotha Forgemaster','Master of Etherium','Sai, Master Thopterist','Steel Overseer','Whirler Rogue','Thopter Spy Network','Blightsteel Colossus','Spine of Ish Sah','Thought Monitor','Chief of the Foundry','Coldsteel Heart','Everflowing Chalice','Thran Dynamo','Worn Powerstone','Prismatic Lens','Fellwar Stone','Darksteel Citadel','Shuri, Wakandan Inventor','Palladium Myr','Thousand-Year Elixir','Voltaic Key','Lavaspur Boots','Aphetto Alchemist']
cand = list(dict.fromkeys([c for c in owned + coded if c not in V and c.lower() in idx and ok(c)]))
for c in cand: ensure(c)
print('candidates', len(cand), flush=True)
t0 = time.time(); base = obj(V, 3000, 601); loo = []
for c in dict.fromkeys(V):
    if c == 'Arcum Dagsson' or 'Land' in A.C[c]['type']: continue
    d = list(V); d[d.index(c)] = 'BLANK'; loo.append((round(base - obj(d, 3000, 601), 1), c))
loo.sort(); print('LOO bottom', loo[:12], flush=True)
slot = loo[0][1]; b2 = obj([('BLANK' if c == slot else c) for c in V], 1500, 602); sc = []
for c in cand:
    d = list(V); d[d.index(slot)] = c; sc.append((obj(d, 1500, 602), c))
sc.sort(reverse=True); print('screen', [(round(v - b2, 1), c, 'own' if c in fr else 'print') for v, c in sc[:20]], flush=True)
top = [c for v, c in sc[:12]]; cur = list(V); acc = []
for s in [c for v, c in loo[:8]]:
    B = obj(cur, 6000, 603); best = None
    for c in top:
        if c in cur: continue
        d = list(cur); d[d.index(s)] = c; v = obj(d, 6000, 603)
        if best is None or v > best[0]: best = (v, c)
    if best and best[0] - B >= 3.0: cur[cur.index(s)] = best[1]; acc.append((s, best[1], round(best[0] - B, 1))); print('ACCEPT', acc[-1], flush=True)
    else: print('keep', s, best and (round(best[0] - B, 1), best[1]), flush=True)
fin = {k: dict(disrupt_T12=round(wr(x, 12000, 604), 1), no_synth=round(ns(x, 12000, 605), 1), gold_T10=round(wr(x, 12000, 606, 'gold', 10), 1)) for k, x in (('before', V), ('after', cur))}
json.dump(dict(loo=loo, screen=[(round(v - b2, 1), c) for v, c in sc], accepted=acc, fin=fin, deck=cur), open('../b2/ar_pool.json', 'w'), indent=1); print('FIN', fin, round(time.time() - t0))
