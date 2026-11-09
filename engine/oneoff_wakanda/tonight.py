"""Wakanda tonight: v4.1 with only cards in hand (no pending batch-2 prints). Rank free GW cards by the single-card test inside v4.1, fill the 15 pending slots, verify."""
import os, sys, json, re, time, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import sim_r3 as m, podwin as P
G = json.load(open('data/gen.json')); GX = json.load(open('data/genx.json')); POOL = {c['name']: c for c in json.load(open('data/gw_pool.json'))}
SRC = open('sim_r3.py').read()
x = json.load(open('decks/v41_final.json')); cmd = x[0]
PENDING = ["Adaptive Omnitool", "Avacyn's Pilgrim", "Bilbo's Ring", "Captain America, Liberator", "Clever Concealment", "Federation Resupply", "Fireshrieker", "Forge Anew", "Holy Avenger", "Hulkbuster Armor", "Ironsoul Enforcer", "Reprieve", "Rogue's Passage", "Swordsman's Steel", "Three Visits"]
free = [n for n, t in json.load(open(sys.argv[1]))]
def ensure(c):
    if c in m.C: return True
    p = POOL.get(c)
    if not p: return False
    m.C[c] = dict(cost=p['cost'], mv=p['mv'], type=p['type'], p=p['p'], t=p['t'], text=p['text'], prod=p['prod']); return True
def inject(c):
    if c in G['GEN']: m.GENA[c] = G['GEN'][c]
    if c in G['ROCKS']: r = G['ROCKS'][c]; m.ROCK[c] = (r['kind'], r['n'])
    if c in GX:
        e = GX[c]; m.GENX[c] = e
        if 'dork' in e: m.DORK[c] = 'A'
        if 'ramp' in e: m.RAMP[c] = e['ramp']
        if 'tutor' in e: m.TUTOR_HAND.add(c)
        if e.get('inst') and any(k in e for k in ('trick', 'counters', 'protect', 'flicker')): m.HOLD.add(c)
        if 'Creature' in m.C[c]['type'] and c not in m.BODY_RANK: m.BODY_RANK.append(c)
def modelled(c):
    return c in G['GEN'] or c in G['ROCKS'] or c in GX or re.search(re.escape(repr(c)[1:-1]), SRC) is not None
UNI = json.load(open(os.path.join(HERE, '..', '..', 'data', 'universe.json'))); BYN = {v['name']: v for v in UNI.values()}
banned_red = [c for c in free if c in BYN and (BYN[c]['gc'] or re.search(r'monarch|initiative', (BYN[c]['text'] or '').lower()))]
cands = [c for c in free if c not in banned_red and ensure(c) and modelled(c)]
print('excluded (Game Changer cap is full at 3, or monarch/initiative red line):', banned_red); unmod = [c for c in free if c not in cands]
for c in cands: inject(c)
# base: v4.1 without pending; Rogue's Passage -> Plains, other 14 slots get candidates
base = [c for c in x if c not in PENDING] + ['Plains']
need = 100 - len(base)
def score(d, N, seed, modes=('pod',)): return [P.cum(m.run(d, cmd, N, seed=seed, mode=mo)[0], 12 if mo == 'pod' else 10) for mo in modes]
# single-card test: candidate in place of one Plains in full v4.1
ref = score(x, 1500, 501)[0]; rank = []
t0 = time.time()
for c in cands:
    d = list(x); d[d.index('Plains')] = c; rank.append((score(d, 1500, 501)[0] - ref, c))
rank.sort(reverse=True)
print('ranked', len(cands), 'in', round(time.time() - t0), 's; top 25:', [(round(v, 1), c) for v, c in rank[:25]])
pick = [c for v, c in rank[:need]]
deck = base + pick
# local improvement: try swapping each of the 5 weakest picks for the next 8 candidates (3000 games)
bench = [c for v, c in rank[need:need + 8]]
cur = score(deck, 3000, 502)[0]
for w in [c for v, c in rank[:need]][-5:]:
    best = None
    for b in bench:
        if b in deck: continue
        d = list(deck); d[d.index(w)] = b; s = score(d, 3000, 502)[0]
        if s > cur + 1.0 and (not best or s > best[0]): best = (s, b)
    if best: deck[deck.index(w)] = best[1]; cur = best[0]; print('swap', w, '->', best[1], cur)
# verify on fresh seeds: tonight vs v4.1 target vs base filled with Plains
filler = base + ['Plains'] * need
R = {k: score(d, 12000, 9001, ('pod', 'gold')) for k, d in (('tonight', deck), ('v4.1 (after batch 2)', x), ('v4.1 minus pending, basics only', filler))}
K, _ = m.run(deck, cmd, 12000, seed=9001, mode='pod')
json.dump(dict(deck=deck, picks=[c for c in deck if c not in base], R=R, pod_win=round(P.podwin(K), 1), rank=rank[:40], unmodelled=unmod), open('tonight.json', 'w'), indent=1)
print(json.dumps(R), 'pod win', round(P.podwin(K), 1)); print('picks', [c for c in deck if c not in base])
