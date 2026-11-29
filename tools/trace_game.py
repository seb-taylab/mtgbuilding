"""Play-by-play of single pod games, for reading by eye (audit: illegal or silly plays). python3 tools/trace_game.py <deck> <module> <seed0> <seed1>
Logs our turn starts (life, hand, mana), every permanent entering / leaving, spells cast from hand, life changes, the pod's removal and opponents' casts."""
import sys, os, random, importlib, functools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core, threats, pod as P
deck, modn, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
G = {}
def say(*x): print('   ' + ' '.join(str(y) for y in x))
def wrap(cls, name, fmt):
    f = getattr(cls, name)
    @functools.wraps(f)
    def w(s, *A, **K):
        r = f(s, *A, **K)
        try:
            t = fmt(s, A, K, r)
            if t: say(t)
        except Exception as e: say('[trace err %s %s]' % (name, e))
        return r
    setattr(cls, name, w)
wrap(core.Game, 'enter', lambda g, A, K, r: None if K.get('token') else 'T%d + %s' % (g.T, A[0]))
wrap(core.Game, 'leave', lambda g, A, K, r: 'T%d - %s leaves' % (g.T, A[0].name) if not A[0].token else None)
wrap(core.Game, 'lose_life', lambda g, A, K, r: 'T%d we lose %s life (%s) -> %d' % (g.T, A[0], A[1] if len(A) > 1 else '', g.mylife) if A[0] and (len(A) < 2 or A[1] != 'mana') else None)
wrap(threats.Opp, 'resolve', lambda o, A, K, r: 'T%d opp%d (%s) casts %s' % (o.g.T, o.k, o.CMD.split(',')[0], A[0]) if A[0] != '_answer' else None)
wrap(P.Pod, 'remove_perm', lambda p, A, K, r: 'T%d POD removes our %s%s' % (p.g.T, A[0].name, ' (exile)' if K.get('exile') else ''))
wrap(P.Pod, 'wipe', lambda p, A, K, r: 'T%d POD wipe -> %s' % (p.g.T, r))
wrap(P.Pod, 'edict', lambda p, A, K, r: 'T%d POD edict -> %s' % (p.g.T, r))
wrap(P.Pod, 'respond', lambda p, A, K, r: 'T%d we respond to %s: %s' % (p.g.T, A[0], r) if r else None)
orig = m.MOD.combat
def comb(g):
    say('   tokens %d' % sum(1 for p in g.bf if p.token and g.is_cre_perm(p)))
    say('T%d COMBAT  opp life %s  me %d | lands %d hand %d | %s' % (g.T, g.life, g.mylife, g.n_lands(), len(g.hand), ', '.join(sorted(p.name for p in g.bf if g.is_cre_perm(p) and not p.token))[:150]))
    orig(g)
m.MOD.combat = comb
for sd in range(a, b):
    g = core.Game(D, C, m.MOD, random.Random(sd), 'pod'); print('\n=== game', sd, 'opening hand:', g.hand)
    t = g.run(); print(' => ended turn', t, 'we', 'WON' if g.dead() and g.mylife > 0 else 'lost' if g.mylife <= 0 else 'timeout', '| opp life', g.life, '| me', g.mylife)
