import json
exec(open('ar_b2.py').read().split("t0 = time.time()")[0])
V = json.load(open('../b2/ar_r3.json'))['deck']
for c in ['Whirler Rogue']: ensure(c)
def sw(d, a, b): d = list(d); d[d.index(a)] = b; return d
var = {'v5.3': V, 'Whirler for Foundry': sw(V, 'Retrofitter Foundry', 'Whirler Rogue')}
for cut in ['Myr Convert', 'Faerie Mastermind', 'Sculpting Steel', 'Barkform Harvester', 'Crystalline Entity']:
    if cut in V: var[f'Whirler for {cut}'] = sw(V, cut, 'Whirler Rogue')
out = {}
for k, d in var.items():
    out[k] = dict(disrupt_T8=round(wr(d, 10000, 951, 'disrupt', 8), 1), disrupt_T12=round(wr(d, 10000, 951), 1), no_synth=round(ns(d, 10000, 952), 1), gold_T8=round(wr(d, 10000, 953, 'gold', 8), 1))
    print(k, out[k], flush=True)
json.dump(dict(out=out, decks=var), open('../b2/ar_t8b.json', 'w'), indent=1)
