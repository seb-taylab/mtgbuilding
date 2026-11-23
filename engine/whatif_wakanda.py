"""What-if sizing for Wakanda: give the deck one advantage for free and see how much it is worth. Tells us which lever to build for."""
import copy, core, sim_wakanda as W
D, C = core.load('wakanda_v5'); N = 5000
def score(label):
    K, S = W.run(D, C, N, 2024, 'mix'); print('%-46s T8 %5.1f  T10 %5.1f  T12 %5.1f  pod win %5.1f' % (label, core.cum(K, 8), core.cum(K, 10), core.cum(K, 12), core.podwin(K)), flush=True)
M = W.Wakanda; base = {k: getattr(M, k) for k in ('combat', 'setup', 'cmd_shield', 'equip_cost')}; blk = core.Game.blockers; prof = copy.deepcopy(core.PROF)
def reset():
    for k, v in base.items(): setattr(M, k, v)
    core.Game.blockers = blk; core.PROF.clear(); core.PROF.update(copy.deepcopy(prof))
score('v5 as built')
def c2(s, g):
    g.snap = (list(g.cdmg), list(g.poison)); car = s.carrier(g)
    for i in range(2):
        if g.dead(): break
        s.one_combat(g, car, False)
        if car and car in g.bf: car.tapped = False
M.combat = c2; score('two combats every turn (a permanent Genji Glove)'); reset()
def c3(s, g):
    g.snap = (list(g.cdmg), list(g.poison)); car = s.carrier(g)
    for i in range(3):
        if g.dead(): break
        s.one_combat(g, car, False)
        if car and car in g.bf: car.tapped = False
M.combat = c3; score('three combats every turn'); reset()
core.Game.blockers = lambda s: 0; score('never blocked'); reset()
def s1(s, g): base['setup'](s, g); g.enter('Sprawl', token=True, sick=False, tags=('src', 'any'))
M.setup = s1; score('one extra mana from turn 1'); reset()
def s2(s, g): base['setup'](s, g); [g.enter('Sprawl', token=True, sick=False, tags=('src', 'any')) for _ in range(2)]
M.setup = s2; score('two extra mana from turn 1'); reset()
M.equip_cost = lambda s, g, e, car: 0; score('every equip is free'); reset()
M.cmd_shield = lambda s, g: True; score("T'Challa cannot be removed by targeted removal"); reset()
for k in core.PROF:
    if isinstance(core.PROF[k], dict) and 'wipe' in core.PROF[k]: core.PROF[k]['wipe'] = 0
score('the table never casts a board wipe'); reset()
for k in core.PROF:
    if isinstance(core.PROF[k], dict) and 'stop' in core.PROF[k]: core.PROF[k]['stop'] = 0
score('nobody ever answers the killing blow'); reset()
