import sys, os, random; sys.path.insert(0, os.getcwd())
import core, sim_arcum as A
D, C = core.load('../decks/arcum_v54')
M = A.MOD; orig = M.combat
def comb(g):
    arc = [p for p in g.bf if p.name == 'Arcum Dagsson']
    print(' T%d life %s me %d | lands %d avail %d hand %d | arcum %s | art %d cre %d constructs %d synth %d | acts %d' % (g.T, g.life, g.mylife, g.n_lands(), g.avail(), len(g.hand),
        'on' if arc else ('zone tax %d' % g.tax), M.n_art(g), sum(1 for p in g.bf if g.is_cre_perm(p)), sum(1 for p in g.bf if 'construct' in p.tags), M.has(g, A.SYNTH), g.stats['arcum_act']))
    orig(g)
M.combat = comb
for sd in range(int(sys.argv[1]), int(sys.argv[2])):
    g = core.Game(D, C, M, random.Random(sd), 'pod'); print('game', sd, 'hand', g.hand)
    t = g.run(); print(' => turn', t, {k: v for k, v in g.stats.items() if k.startswith(('eng_stop', 'cmd_', 'killed'))})
