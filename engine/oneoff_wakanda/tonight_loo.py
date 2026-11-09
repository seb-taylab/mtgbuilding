import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
src = open('tonight_lands.py').read().split("out = {}")[0]
exec(src)                                  # loads sim with tonight's picks injected; defines d0, cmd, sc
m.C['BLANK'] = dict(cost='{20}', mv=20, type='Sorcery', p=None, t=None, text='', prod=[])
def pod(d, N, seed): K, _ = m.run(d, cmd, N, seed=seed, mode='pod'); return P.cum(K, 12)
base = pod(d0, 3000, 811); rows = []
for c in dict.fromkeys(d0):
    if c == cmd or m.land(c): continue
    d = list(d0); d[d.index(c)] = 'BLANK'; rows.append((round(base - pod(d, 3000, 811), 1), c))
rows.sort(reverse=True); json.dump(dict(base=base, rows=rows), open('tonight_loo.json', 'w'), indent=1)
print('base', base); print(rows)
