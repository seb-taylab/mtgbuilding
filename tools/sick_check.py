"""Summoning-sickness audit: a nontoken creature that entered this turn without haste must not become tapped by attacking or a {T} ability
on our turn. Flags who tapped it (the code path), so legal cases (enters tapped and attacking, tapped by an opponent) can be told apart.
python3 tools/sick_check.py <deck> <module> [games]"""
import sys, os, random, importlib, collections, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
deck, modn = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 200
m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
F = collections.Counter(); EX = {}
class Watch:                                                       # replaces Perm.tapped with a property that logs sick taps
    pass
orig_set = core.Perm.__dict__['tapped'].__set__; orig_get = core.Perm.__dict__['tapped'].__get__
G = {'g': None}
def setter(p, v):
    g = G['g']
    if v and g is not None and g.T == p.born and p.born >= 1 and not p.token and g.is_cre_perm(p) and p in g.bf and not getattr(g, '_opp_phase', False):
        hasty = False
        try:
            hasty = bool(g.mod_haste(p)) if hasattr(g, 'mod_haste') else False
            if hasattr(g.mod, 'hasty'): hasty = hasty or bool(g.mod.hasty(g, p))
            if hasattr(g.mod, 'kws'): hasty = hasty or 'haste' in g.mod.kws(g, p)
            hasty = hasty or 'Haste' in (core.card(p.name).get('kw') or [])
            st0 = [f.name for f in traceback.extract_stack(limit=8)]
            if hasattr(g.mod, 'act_hasty') and not any('combat' in n for n in st0): hasty = hasty or bool(g.mod.act_hasty(g, p))   # Thousand-Year Elixir: {T} abilities as though hasty (not attacks)
        except Exception: pass
        if not hasty and 'haste' not in p.tags:
            st = traceback.extract_stack(limit=6)[:-1][::-1]
            fr = ' < '.join(f.name for f in st[:3]); key = fr + ' | ' + p.name; F[key] += 1; EX.setdefault(key, p.name)
    orig_set(p, v)
class P2(core.Perm):
    __slots__ = ()
core.Perm.tapped = property(lambda p: orig_get(p, core.Perm), setter)
oinit = core.Game.__init__
def gi(g, *a, **k): G['g'] = g; oinit(g, *a, **k)
core.Game.__init__ = gi
oot = core.Game.opponents_turns
def ot(g, *a, **k):
    g._opp_phase = True
    try: return oot(g, *a, **k)
    finally: g._opp_phase = False
core.Game.opponents_turns = ot
for sd in range(N):
    g = core.Game(D, C, m.MOD, random.Random(5000 + sd), 'pod'); g._opp_phase = False
    try: g.run()
    except Exception as e: F['CRASH ' + repr(e)[:70]] += 1
print(deck, N, 'games')
for k, v in F.most_common(80): print('  %5d  %s   e.g. %s' % (v, k, EX.get(k, '')))
