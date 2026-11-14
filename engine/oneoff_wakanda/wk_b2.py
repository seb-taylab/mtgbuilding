"""Batch 2 buy test for Wakanda: each pending card vs the best free card in hand (tonight's spares). pod T12 primary, goldfish T10 secondary."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
src = open('tonight_fix.py').read().split("m.POLICY['tutor'] = 'ds_first'")[0]; exec(src)
m.POLICY['tutor'] = 'ds_first'
for c in ['Open the Armory', 'Thran Dynamo', "Tamiyo's Safekeeping", 'Swiftfoot Boots']: inject(c)
v = json.load(open('decks/v41_final.json'))
fix = {'Lightning Greaves': 'Swiftfoot Boots', 'Exotic Orchard': 'Forest', 'Nettlecyst': "Tamiyo's Safekeeping"}
D = [fix.get(c, c) for c in v]; cmd = D[0]
PEND = ["Ardenn, Intrepid Archaeologist", "Avacyn's Pilgrim", "Clever Concealment", "Fireshrieker", "Reprieve", "Three Visits", "Federation Resupply",
        "Bilbo's Ring", "Captain America, Liberator", "Forge Anew", "Holy Avenger", "Adaptive Omnitool", "Swordsman's Steel", "Hulkbuster Armor",
        "Ironsoul Enforcer", "Rogue's Passage", "Sword of Fire and Ice"]
PEND = [c for c in PEND if c in D]
FREE = [c for c in json.load(open('tonight_v3.json'))['deck'] if c not in D and c in m.C and not m.land(c)]
m.C['BLANK'] = dict(cost='{20}', mv=20, type='Sorcery', p=None, t=None, text='', prod=[])
def pod(d, N, s): return P.cum(m.run(d, cmd, N, seed=s, mode='pod')[0], 12)
def gold(d, N, s): return P.cum(m.run(d, cmd, N, seed=s, mode='gold')[0], 10)
t0 = time.time(); out = dict(final_deck=D, pend=PEND, free=FREE)
b = pod(D, 1500, 901); out['screen_base'] = b; print('base', b, round(time.time() - t0), 's', flush=True)
res = {}
for p in PEND:
    alts = ['Forest', 'Plains'] if m.land(p) else FREE + ['BLANK']
    sc = []
    for a in alts:
        d = list(D); d[d.index(p)] = a; sc.append((pod(d, 1500, 901), a))
    sc.sort(reverse=True); res[p] = sc[:3]; print(p, round(b - sc[0][0], 1), sc[:2], flush=True)
out['screen'] = res
conf = {}
B = (pod(D, 6000, 902), gold(D, 6000, 903)); out['confirm_base'] = B
for p in PEND:
    a = res[p][0][1]; d = list(D); d[d.index(p)] = a
    r = (pod(d, 6000, 902), gold(d, 6000, 903)); conf[p] = dict(alt=a, pod=round(B[0] - r[0], 1), gold=round(B[1] - r[1], 1)); print('CONF', p, conf[p], flush=True)
out['confirm'] = conf; json.dump(out, open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_b2.json', 'w'), indent=1)
print('done', round(time.time() - t0), 's')
