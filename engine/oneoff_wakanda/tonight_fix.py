"""Fix tonight's Wakanda: Ardenn isn't in hand (batch 2); Auratouched Mage and Ranger-Captain can't fetch equipment (re-coded as bodies). Refill the open slots and re-verify."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
exec(open('tonight_lands.py').read().split("def sc(")[0].split("import sim_r3 as m, podwin as P")[1].replace("import", "import", 1)) if False else None
import sim_r3 as m, podwin as P
G = json.load(open('data/gen.json')); GX = json.load(open('data/genx.json')); POOL = {c['name']: c for c in json.load(open('data/gw_pool.json'))}
t = json.load(open('tonight.json')); d0 = list(t['deck']); cmd = d0[0]
for c in ('Auratouched Mage', 'Ranger-Captain of Eos'):
    GX[c] = {k: v for k, v in GX[c].items() if k != 'tutor'}; GX[c]['body'] = {'p': 3 if c == 'Auratouched Mage' else 3, 'kw': []}
def ensure(c):
    if c not in m.C and c in POOL:
        p = POOL[c]; m.C[c] = dict(cost=p['cost'], mv=p['mv'], type=p['type'], p=p['p'], t=p['t'], text=p['text'], prod=p['prod'])
def inject(c):
    ensure(c)
    if c in G['GEN']: m.GENA[c] = G['GEN'][c]
    if c in G['ROCKS']: r = G['ROCKS'][c]; m.ROCK[c] = (r['kind'], r['n'])
    if c in GX:
        e = GX[c]; m.GENX[c] = e
        if 'dork' in e: m.DORK[c] = 'A'
        if 'ramp' in e: m.RAMP[c] = e['ramp']
        if 'tutor' in e: m.TUTOR_HAND.add(c)
        else: m.TUTOR_HAND.discard(c)
        if e.get('inst') and any(k in e for k in ('trick', 'counters', 'protect', 'flicker')): m.HOLD.add(c)
        if 'Creature' in m.C[c]['type'] and c not in m.BODY_RANK: m.BODY_RANK.append(c)
cands = [c for v, c in t['rank'] if c not in d0 and c not in ('Auratouched Mage', 'Ardenn, Intrepid Archaeologist') and (c in m.C or c in POOL)]
for c in set(t['picks']) | set(cands): inject(c)
def sc(d, N, seed): return [P.cum(m.run(d, cmd, N, seed=seed, mode=mo)[0], 12 if mo == 'pod' else 10) for mo in ('pod', 'gold')]
m.POLICY['tutor'] = 'ds_first'
d = list(d0)
out = {'tonight as sent (Ardenn counted, Mage re-coded)': sc(d0, 6000, 1501)}
# re-check Ranger-Captain with the honest model
d[d.index('Ardenn, Intrepid Archaeologist')] = 'FILL1'; d[d.index('Auratouched Mage')] = 'FILL2'
m.C['FILL1'] = m.C['FILL2'] = dict(cost='{20}', mv=20, type='Sorcery', p=None, t=None, text='', prod=[])
for slot in ('FILL1', 'FILL2'):
    res = []
    for c in cands[:30] + ['Plains', 'Forest']:
        if c in d: continue
        dd = list(d); dd[dd.index(slot)] = c; res.append((sc(dd, 2500, 1502)[0], c))
    res.sort(reverse=True); print(slot, [(round(v, 1), c) for v, c in res[:6]], flush=True); d[d.index(slot)] = res[0][1]
rc = [(c if c != 'Ranger-Captain of Eos' else None) for c in d]
res = []
for c in cands[:30] + ['Plains']:
    if c in d: continue
    dd = list(d); dd[dd.index('Ranger-Captain of Eos')] = c; res.append((sc(dd, 2500, 1503)[0], c))
res.sort(reverse=True); keep = sc(d, 2500, 1503)[0]; print('Ranger-Captain slot: keep', round(keep, 1), 'best alt', [(round(v, 1), c) for v, c in res[:4]])
if res[0][0] > keep + 2: d[d.index('Ranger-Captain of Eos')] = res[0][1]
out['fixed tonight'] = sc(d, 12000, 1504); K, _ = m.run(d, cmd, 12000, seed=1504, mode='pod'); out['pod win'] = round(P.podwin(K), 1)
K, _ = m.run(d, cmd, 6000, seed=1505, mode='cmdout'); out['commander removed T12'] = P.cum(K, 12)
new = [c for c in d if c not in d0]; gone = [c for c in d0 if c not in d]
json.dump(dict(deck=d, new=new, gone=gone, out=out), open('tonight_fixed.json', 'w'), indent=1); print(json.dumps(out), 'out:', gone, 'in:', new)
