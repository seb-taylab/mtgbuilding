import core, sim_vivi as V, random, collections
D, C = core.load('vivi_v1'); D[D.index('Island')] = 'Manamorphose'
rng = random.Random(9); agg = collections.Counter(); n = 0
for _ in range(1500):
    g = core.Game(D, C, V.MOD, random.Random(rng.random()), 'pod', 12); t = g.run()
    if t <= 12: continue
    n += 1; v = V.MOD.vivi(g)
    agg['vivi_on'] += bool(v); agg['vivi_pw'] += (V.MOD.pw(v) if v else 0)
    agg['opp_life_left'] += sum(max(0, l) for l in g.life); agg['alive'] += len(g.alive())
    agg['lands'] += g.n_lands(); agg['hand'] += len(g.hand); agg['lib'] += len(g.lib)
    agg['cmd_casts'] += g.stats['cmd_cast']; agg['wiped'] += g.stats['wiped']; agg['removed'] += g.stats['cmd_removed']
    agg['eye'] += any(p.name in V.EYES for p in g.bf); agg['tax'] += g.tax
print('stalled games', n, {k: round(v / n, 2) for k, v in agg.items()})
