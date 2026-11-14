"""Batch 2/3 buy test for Arcum v5: each pending card vs the best free card in hand. Objective = disruption win by T12 + win without Simulacrum Synthesizer."""
import json, sys, re, csv, collections, time
src = open('tonight_arcum.py').read().split("STAND = [")[0]; exec(src)
v5 = json.load(open('arcum_v5_final.json'))['deck']; tn = json.load(open('tonight_arcum_final.json'))
for c in v5 + tn['deck']: ensure(c)
PEND = ["Akroma's Memorial", 'Command Chair', 'Counterspell', 'Fleet Captain Christopher Pike', 'Memnite', 'Myr Battlesphere', 'Ornithopter', 'Palladium Myr',
        'Phyrexian Walker', 'Plague Myr', 'Retrofitter Foundry', 'Scotty, Chief Engineer', 'The Holodeck', 'Nettlecyst']
PEND = [c for c in PEND if c in v5]
FREE = sorted((set(tn['deck']) | set(free)) - set(v5)); FREE = [c for c in FREE if not land(c)] if 'land' in dir() else FREE
FREE = [c for c in FREE if 'Land' not in A.C[c]['type']] + ['BLANK']
print('pend', PEND); print('free', FREE, flush=True)
t0 = time.time(); b = obj(v5, 1500, 501); print('base', round(b, 1), round(time.time() - t0), 's', flush=True)
res = {}
for p in PEND:
    sc = []
    for a in FREE:
        d = list(v5); d[d.index(p)] = a; sc.append((obj(d, 1500, 501), a))
    sc.sort(reverse=True); res[p] = [(round(x, 1), a) for x, a in sc[:3]]; print(p, round(b - sc[0][0], 1), res[p][:2], flush=True)
B = (wr(v5, 6000, 502), ns(v5, 6000, 503)); conf = {}
for p in PEND:
    a = res[p][0][1]; d = list(v5); d[d.index(p)] = a
    r = (wr(d, 6000, 502), ns(d, 6000, 503)); conf[p] = dict(alt=a, disrupt=round(B[0] - r[0], 1), no_synth=round(B[1] - r[1], 1)); print('CONF', p, conf[p], flush=True)
json.dump(dict(base=B, screen=res, confirm=conf, free=FREE), open('../b2/ar_b2.json', 'w'), indent=1); print('done', round(time.time() - t0))
