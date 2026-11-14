import json
exec(open('ar_b2.py').read().split("t0 = time.time()")[0])
R = json.load(open('../b2/ar_b2.json'))
def build(drop):
    J = list(v5); used = set()
    for p in sorted(drop, key=lambda p: -R['screen'][p][0][0]):
        alts = [a for v, a in R['screen'][p] if a not in used and a != 'BLANK'] + [f for f in FREE if f not in used and f != 'BLANK']
        J[J.index(p)] = alts[0]; used.add(alts[0])
    return J
def full(d): return dict(disrupt_T12=round(wr(d, 12000, 941), 1), no_synth=round(ns(d, 12000, 942), 1), gold_T10=round(wr(d, 12000, 943, 'gold', 10), 1))
base_drop = ['Fleet Captain Christopher Pike', 'Palladium Myr', 'Plague Myr', 'Scotty, Chief Engineer', 'The Holodeck']
V = {'v5 (all pending)': v5, 'drop 5 weakest': build(base_drop), '... and drop Phyrexian Walker': build(base_drop + ['Phyrexian Walker']),
     '... and drop Walker + Counterspell': build(base_drop + ['Phyrexian Walker', 'Counterspell'])}
out = {k: full(d) for k, d in V.items()}
out['swaps (drop 5)'] = {p: V['drop 5 weakest'][v5.index(p)] for p in base_drop}
out['swaps (drop 7)'] = {p: V['... and drop Walker + Counterspell'][v5.index(p)] for p in base_drop + ['Phyrexian Walker', 'Counterspell']}
json.dump(dict(out=out, decks=V), open('../b2/ar_joint.json', 'w'), indent=1); print(json.dumps(out, indent=1))
