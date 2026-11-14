import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
s = open('wk_b2.py').read().split('t0 = time.time()')[0]; exec(s)
R = json.load(open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_b2.json'))
KEEP = ['Adaptive Omnitool', "Rogue's Passage"]
drop = [p for p in PEND if p not in KEEP]
# assign free cards greedily by screen rank, no repeats
order = sorted(drop, key=lambda p: R['screen'][p][0][0])
J = list(D); used = set()
for p in order:
    alts = [a for v, a in R['screen'][p] if a not in used and a != 'BLANK'] + [f for f in FREE if f not in used]
    J[J.index(p)] = alts[0]; used.add(alts[0])
def full(d, s):
    K, _ = m.run(d, cmd, 12000, seed=s, mode='pod'); g = gold(d, 12000, s + 1)
    return dict(pod_T12=P.cum(K, 12), gold_T10=g, pod_win=round(P.podwin(K), 1))
out = {'final (all 17 pending)': full(D, 931), 'buy Omnitool + Passage only': full(J, 931)}
J2 = list(J); J2[J2.index("Tamiyo's Safekeeping")] = 'Nettlecyst'; out['... + Nettlecyst for Tamiyo'] = full(J2, 931)
J3 = list(J); J3[J3.index('Adaptive Omnitool')] = [f for f in FREE if f not in used][0] if len(used) < len(FREE) else 'BLANK'; out['free only (no buys)'] = full(J3, 931)
out['swaps'] = {p: J[D.index(p)] for p in drop}; out['joint_deck'] = J
json.dump(out, open('/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/wk_joint.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'joint_deck'}, indent=1))
