"""Deliberately broken engines: each must make at least one certification fixture fail (v16 P0.3). python3 cert_mutations.py"""
import re, importlib
import core, sim_wakanda, cert_fixtures as F
W = sim_wakanda.Wakanda
def mut(name):
    if name == 'pain never charged': o = core.Game.pain; core.Game.pain = lambda s, p, c: 0; return lambda: setattr(core.Game, 'pain', o)
    if name == 'protection from a colour stops wipes':
        o = core.Game.try_protect
        def tp(s, kind='any'):
            if kind == 'wipe' and "Reverent Mantra" in s.hand: s.hand.remove('Reverent Mantra'); return 'all'
            return o(s, kind)
        core.Game.try_protect = tp; return lambda: setattr(core.Game, 'try_protect', o)
    if name == 'Stoneforge tutors twice': o = W.OWN_ETB; W.OWN_ETB = ('Brightglass Gearhulk',); return lambda: setattr(W, 'OWN_ETB', o)
    if name == 'Command Tower any colour': o = core.Game.land_colours; core.Game.land_colours = lambda s, c: set('WUBRG') if c == 'Command Tower' else o(s, c); return lambda: setattr(core.Game, 'land_colours', o)
    if name == 'fetch ignores land type':
        o = core.Game.fetch_crack
        def fc(s, perm):
            s.sacrifice(perm); t = next((c for c in s.lib if s.is_land(c)), None)
            if t: s.lib.remove(t); s.enter(t, sick=False, tags=('land',))
        core.Game.fetch_crack = fc; return lambda: setattr(core.Game, 'fetch_crack', o)
    if name == 'shock land free': o = core.Game.enters_tapped; core.Game.enters_tapped = lambda s, c, forced=None: False; return lambda: setattr(core.Game, 'enters_tapped', o)
    if name == 'One Ring capped at 3 draws, no life':
        o = W.upkeep
        def up(s, g):
            if g.on('The One Ring'): g.ring += 1; g.draw(min(g.ring, 3))
            g.lib_pending = g.on('Sylvan Library')
        W.upkeep = up; return lambda: setattr(W, 'upkeep', o)
    if name == 'Cloud does not double': o = W.trig_n; W.trig_n = lambda s, g, car: 1; return lambda: setattr(W, 'trig_n', o)
    if name == 'wipe saves an Equipment, not the carrier': o = W.wipe_keep; W.wipe_keep = lambda s, g, n=1: []; return lambda: setattr(W, 'wipe_keep', o)
    if name == 'Mox Amber any colour':
        o = core.Game.sources
        def so(s):
            out = o(s)
            for p in s.bf:
                if p.name == 'Mox Amber' and not p.tapped and not any(x[0] is p for x in out): out.append([p, {'G', 'W'}, 1])
            return out
        core.Game.sources = so; return lambda: setattr(core.Game, 'sources', o)
MUTS = ['pain never charged', 'protection from a colour stops wipes', 'Stoneforge tutors twice', 'Command Tower any colour', 'fetch ignores land type',
        'shock land free', 'One Ring capped at 3 draws, no life', 'Cloud does not double', 'wipe saves an Equipment, not the carrier', 'Mox Amber any colour']
if __name__ == '__main__':
    base = F.run_all(); assert all(v[0] for v in base.values()), 'real engine must pass first'
    bad = 0
    for m in MUTS:
        undo = mut(m); r = F.run_all(); undo()
        caught = [k for k, v in r.items() if not v[0]]
        print(f"MUTATION {m:42s} {'caught by ' + ', '.join(caught[:4]) + (' ...' if len(caught) > 4 else '') if caught else 'NOT CAUGHT'}"); bad += not caught
    print('ALL MUTATIONS CAUGHT' if not bad else '%d MUTATIONS NOT CAUGHT' % bad); raise SystemExit(1 if bad else 0)
