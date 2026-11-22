import core, sim_vivi as V
D, C = core.load('vivi_v2')
def sw(d, o, n):
    d = list(d)
    for a, b in zip(o, n): d[d.index(a)] = b
    return d
def ev(d):
    K, _ = core.run(d, C, V.MOD, 3000, 4242, 'pod'); return core.cum(K, 8), core.cum(K, 12), core.podwin(K)
G = sw(D, ['Fierce Guardianship'], ['Gamble'])
print('G', ev(G), flush=True)
for o, n in [(['Lightning Bolt'], ['Dizzy Spell']), (['Strike It Rich'], ['Muddle the Mixture']), (['Lightning Bolt', 'Strike It Rich'], ['Dizzy Spell', 'Muddle the Mixture'])]:
    print(o, '->', n, ev(sw(G, o, n)), flush=True)
