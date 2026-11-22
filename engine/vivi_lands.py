import core, sim_vivi as V
D, C = core.load('vivi_v1')
def sw(d, o, n):
    d = list(d)
    for a, b in zip(o, n): d[d.index(a)] = b
    return d
cheap = ['Manamorphose', 'Gut Shot', 'Burst Lightning', 'Spell Pierce']
for k in range(0, 4):
    d = sw(D, ['Island', 'Mountain', 'Island'][:k], cheap[:k])
    K, ST = core.run(d, C, V.MOD, 3000, 4242, 'pod'); G, _ = core.run(d, C, V.MOD, 3000, 4243, 'gold')
    print(f"lands {33-k}: +{cheap[:k]} pod T8 {core.cum(K,8)} T12 {core.cum(K,12)} podwin {core.podwin(K)} gold T8 {core.cum(G,8)}", flush=True)
