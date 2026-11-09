"""Land review for Wakanda tonight: land count, colour sources, and every free owned land in place of a basic."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import sim_r3 as m, podwin as P
G = json.load(open('data/gen.json')); GX = json.load(open('data/genx.json')); POOL = {c['name']: c for c in json.load(open('data/gw_pool.json'))}
LP = {c['name']: c for c in json.load(open('data/land_pool.json'))}; LX = json.load(open('data/landx.json'))
t = json.load(open('tonight.json')); d0 = t['deck']; cmd = d0[0]
def ensure(c, src):
    if c not in m.C and c in src:
        p = src[c]; m.C[c] = dict(cost=p['cost'], mv=p['mv'], type=p['type'], p=p['p'], t=p['t'], text=p['text'], prod=p['prod'])
for c in t['picks']:
    ensure(c, POOL)
    if c in G['GEN']: m.GENA[c] = G['GEN'][c]
    if c in GX:
        e = GX[c]; m.GENX[c] = e
        if 'dork' in e: m.DORK[c] = 'A'
        if 'ramp' in e: m.RAMP[c] = e['ramp']
        if 'tutor' in e: m.TUTOR_HAND.add(c)
        if e.get('inst') and any(k in e for k in ('trick', 'counters', 'protect', 'flicker')): m.HOLD.add(c)
        if 'Creature' in m.C[c]['type'] and c not in m.BODY_RANK: m.BODY_RANK.append(c)
def sc(d, N, seed): return [P.cum(m.run(d, cmd, N, seed=seed, mode=mo)[0], 12 if mo == 'pod' else 10) for mo in ('pod', 'gold')]
out = {}
base = sc(d0, 8000, 7101); out['tonight'] = base
# land count: -1 (Plains -> Harmonize-style spell? use the best unused pick from rank), +1 (lowest pick -> Plains), +2
rank = [c for v, c in t['rank'] if c not in d0 and c in m.C]
lowpick = t['picks'][-1]; nextspell = rank[0]
d = list(d0); d[d.index('Plains')] = nextspell; out[f'37 lands (Plains -> {nextspell})'] = sc(d, 8000, 7101)
d = list(d0); d[d.index(lowpick)] = 'Plains'; out[f'39 lands ({lowpick} -> Plains)'] = sc(d, 8000, 7101)
d = list(d0); d[d.index(lowpick)] = 'Plains'; d[d.index(t['picks'][-2])] = 'Forest'; out['40 lands'] = sc(d, 8000, 7101)
# free lands in place of a basic
free = json.load(open(sys.argv[1])); res = []
for c in free:
    if c not in LP: continue
    ensure(c, LP); m.LANDX.clear(); m.LANDX[c] = {k: v for k, v in LX.get(c, {}).items() if k != 'roles'}
    prod = set(LP[c]['prod']); basic = 'Plains' if ('W' in prod or not prod) else 'Forest'
    d = list(d0); d[d.index(basic)] = c; r = sc(d, 3000, 7102); res.append((round(r[0] - 0, 1), c, basic, LX.get(c, {}).get('roles')))
m.LANDX.clear(); b3 = sc(d0, 3000, 7102)
res = sorted([(round(v - b3[0], 1), c, b, roles) for v, c, b, roles in res], reverse=True)
out['land_screen_vs_basic (3000 games, pod T12 delta)'] = res
top = [c for v, c, b, r in res[:5]]
rt = {}
for c in top:
    m.LANDX.clear(); m.LANDX[c] = {k: v for k, v in LX.get(c, {}).items() if k != 'roles'}
    basic = 'Plains' if ('W' in set(LP[c]['prod']) or not LP[c]['prod']) else 'Forest'
    d = list(d0); d[d.index(basic)] = c; r = sc(d, 12000, 7103); rt[c] = r
m.LANDX.clear(); out['retest base 12000'] = sc(d0, 12000, 7103); out['retest top5 12000'] = rt
json.dump(out, open('tonight_lands.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if 'screen' not in k}, indent=1)); print(res[:12]); print(res[-5:])
