import core, sim_vivi as V
D, C = core.load('vivi_v1')
def sw(d, o, n):
    d = list(d)
    for a, b in zip(o, n): d[d.index(a)] = b
    return d
B = sw(D, ['Island', 'Electrostatic Field', 'Third Path Iconoclast'], ['Manamorphose', 'Whispersilk Cloak', 'Key to the City'])
def ev(d):
    K, _ = core.run(d, C, V.MOD, 3000, 4242, 'pod'); return core.cum(K, 8), core.cum(K, 12), core.podwin(K)
print('B', ev(B), flush=True)
for o, n in [(['Mana Geyser'], ['Niv-Mizzet, Visionary']), (['Crackle with Power'], ['Imperial Recruiter']),
             (['Mana Geyser', 'Crackle with Power'], ['Niv-Mizzet, Visionary', 'Imperial Recruiter']),
             (['Mana Geyser', 'Crackle with Power', 'Young Pyromancer'], ['Niv-Mizzet, Visionary', 'Imperial Recruiter', 'Merchant Scroll'])]:
    print(o, '->', n, ev(sw(B, o, n)), flush=True)
