import core, sim_landfall as L
D, C = core.load('aesi_landfall_v5')
def ev(d):
    K, _ = core.run(d, C, L.MOD, 3000, 777, 'pod'); return core.cum(K, 8), core.cum(K, 12), core.podwin(K)
d2 = list(D); d2[d2.index('Ashaya, Soul of the Wild')] = 'Entish Restoration'
print('v5 (Ashaya modelled)', ev(D)); print('Entish for Ashaya', ev(d2))
