import core, sim_vivi as V
D, C = core.load('vivi_v2')
def sw(d, o, n):
    d = list(d)
    for a, b in zip(o, n): d[d.index(a)] = b
    return d
def ev(d):
    K, _ = core.run(d, C, V.MOD, 3000, 4242, 'pod'); return core.cum(K, 8), core.cum(K, 12), core.podwin(K)
print('v2', ev(D), flush=True)
for gc in ['Mana Vault', "Jeska's Will", 'Fierce Guardianship']:
    for new in ['Mystical Tutor', 'Rhystic Study', 'Gamble', 'Underworld Breach', 'Chrome Mox']:
        print(gc, '->', new, ev(sw(D, [gc], [new])), flush=True)
