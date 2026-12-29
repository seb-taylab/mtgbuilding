"""Audit of the OLD house rule (26 Nov - 29 Dec 2026; run it with FLOOR=6 set - the current rule has no turn limit): nobody is eliminated before every player has had turn 6. Plays pod games and records the first elimination (an opponent
at 0 life or poisoned out, or us at 0) with the turn it happened and whose turn it was. python3 tools/turn6_check.py <deck> <module> [games]"""
import sys, os, random, importlib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
deck, modn = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 400
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
F = collections.Counter()
def first_death(g):
    if g.mylife <= 0: return 'us'
    for k in range(3):
        if g.life[k] <= 0 or getattr(g, 'poison', [0, 0, 0])[k] >= 10: return 'opp%d' % k
    return None
orun = core.Game._run
oot = core.Game.opponents_turns; ocomb = m.MOD.combat
def ot(g, *a, **k):
    r = oot(g, *a, **k); d = first_death(g)
    if d and not getattr(g, '_dead_seen', False): g._dead_seen = True; F[('their turns', g.T < 6, d)] += 1
    return r
def cb(g, *a, **k):
    r = ocomb(g, *a, **k); d = first_death(g)
    if d and not getattr(g, '_dead_seen', False): g._dead_seen = True; F[('our turn', g.T < 6 or (g.T == 6 and g.seat < 4), d)] += 1
    return r
core.Game.opponents_turns = ot; m.MOD.combat = cb
for sd in range(N):
    g = core.Game(D, C, m.MOD, random.Random(9000 + sd), 'pod'); g._dead_seen = False
    g.run()
    d = first_death(g)
    if d and not g._dead_seen: F[('other phase', g.T < 6, d)] += 1
    if g.stats.get('early_elim', 0): F[('forced drain (engine counter)', True, 'any')] += 1
print(deck, N, 'games;  first elimination:')
for (ph, early, who), v in sorted(F.items()): print('  %5d  %-12s %-6s %s' % (v, ph, who, 'BEFORE TURN 6  <-- rule broken' if early else 'turn 6+'))
