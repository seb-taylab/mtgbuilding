"""A0.W / A0.C diagnostics for Wakanda: which creature wins, how often T'Challa is removed, and what happens when he is denied.
DIAGNOSTIC - not competitive evidence (the gate is blocked by opponent-model limits). python3 wakanda_routes.py [games]"""
import sys, collections, random
import core, sim_wakanda
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
D, C = core.load(sys.argv[2] if len(sys.argv) > 2 else '../decks/wakanda_v9')
def runs(label, deny=None):
    W = sim_wakanda.Wakanda; o = None
    if deny == 'never':                        # artificial: T'Challa can never be cast (labelled diagnostic intervention)
        o = W.main
        def m(s, g, second=False): g.cmd_zone = True; g.tax = 99; return o(s, g, second)
        W.main = m
    if deny == 'removed_t5':                   # artificial: T'Challa answered once at turn 5 regardless of the pod draw
        o = core.Game.__init__
        def init(s, *a, **k): o(s, *a, **k); s.cmd_out_T = 5; s.cmd_out_T2 = 8
        core.Game.__init__ = init
    try:
        R, st = sim_wakanda.run(D, C, N, 11, 'mix')
    finally:
        if deny == 'never': W.main = o
        if deny == 'removed_t5': core.Game.__init__ = o
    t = [g[0] for g in R.games]; wins = sum(1 for x in t if x < 99)
    rt = {k[6:]: v * N for k, v in st.items() if k.startswith('route_')}
    tch = sum(v for k, v in rt.items() if k.endswith('tchalla')); oth = sum(v for k, v in rt.items() if 'other' in k); poi = sum(v for k, v in rt.items() if 'poison' in k)
    print(f"{label:34s} win by T8 {100*sum(x<=8 for x in t)/N:5.1f}%  pod win {R.pw:5.1f}  kills {100*wins/N:5.1f}%  | by T'Challa {100*tch/max(1,wins):4.0f}%  other carrier {100*oth/max(1,wins):4.0f}%  poison {100*poi/max(1,wins):4.0f}%  | T'Challa removed {st.get('cmd_removed',0):.2f}/game")
    return rt
r = runs('normal pod')
print('   winning creatures:', sorted(((k, round(v)) for k, v in r.items()), key=lambda x: -x[1])[:8])
runs("T'Challa removed on turn 5", 'removed_t5')
r = runs("T'Challa never available", 'never')
print('   winning creatures:', sorted(((k, round(v)) for k, v in r.items()), key=lambda x: -x[1])[:8])
