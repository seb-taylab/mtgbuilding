import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
src = open('tonight_fix.py').read().split("m.POLICY['tutor'] = 'ds_first'")[0]
exec(src)
m.POLICY['tutor'] = 'ds_first'
d = json.load(open('tonight_fixed.json'))['deck']
C = ['Open the Armory', 'Thran Dynamo', 'Thought Vessel', "Tamiyo's Safekeeping", 'Llanowar Elves', 'Hatut Zeraze Strike Force', 'Whispersilk Cloak', 'Mithril Coat', 'Swiftfoot Boots']
for c in C: inject(c)
base = sc(d, 4000, 1601); print('base', base, flush=True)
for slot in ('Vizier of Remedies', 'The Immortal Sun'):
    res = []
    for c in C:
        if c in d or c == 'Swiftfoot Boots': continue
        dd = list(d); dd[dd.index(slot)] = c; res.append((sc(dd, 4000, 1601)[0], c))
    res.sort(reverse=True); print(slot, [(round(v, 1), c) for v, c in res[:5]], flush=True); d[d.index(slot)] = res[0][1]
d2 = list(d); d2[d2.index('Lightning Greaves')] = 'Swiftfoot Boots'; d2[d2.index('Exotic Orchard')] = 'Forest'
out = {'before': sc(json.load(open('tonight_fixed.json'))['deck'], 12000, 1602), 'after (cards fixed)': sc(d, 12000, 1602), 'after + Boots for Greaves + Forest for Orchard': sc(d2, 12000, 1602)}
K, _ = m.run(d2, cmd, 12000, seed=1602, mode='pod'); out['pod win'] = round(P.podwin(K), 1)
K, _ = m.run(d2, cmd, 6000, seed=1603, mode='cmdout'); out['cmdout T12'] = P.cum(K, 12)
json.dump(dict(deck=d2, out=out), open('tonight_v3.json', 'w'), indent=1); print(json.dumps(out))
