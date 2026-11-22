import core, sim_vivi as V, sys
D, C = core.load('vivi_v1')
D[D.index('Island')] = 'Manamorphose'
def sw(d, o, n):
    d = list(d)
    for a, b in zip(o, n): d[d.index(a)] = b
    return d
def ev(d):
    K, _ = core.run(d, C, V.MOD, 3000, 4242, 'pod'); return core.cum(K, 8), core.cum(K, 12), core.podwin(K)
print('base32+mm', ev(D), flush=True)
for o, n in [(['Electrostatic Field'], ['Whispersilk Cloak']), (['Electrostatic Field'], ['Key to the City']),
             (['Swiftfoot Boots'], ['Whispersilk Cloak']), (['Electrostatic Field', 'Third Path Iconoclast'], ['Whispersilk Cloak', 'Key to the City'])]:
    print(o, '->', n, ev(sw(D, o, n)), flush=True)
