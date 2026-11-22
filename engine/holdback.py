"""Test a 'don't overextend into a wipe' pilot: on turns 4-6, with >= K creatures already out, hold extra creatures in hand."""
import sys, importlib, core
deck, mod = sys.argv[1], sys.argv[2]
M = importlib.import_module(mod); D, C = core.load(deck)
cls = M.MOD.__class__
orig = cls.priority
def make(K, keep):
    def pr(s, g, c):
        v = orig(s, g, c)
        if v is None or c == g.cmd or 'Creature' not in core.card(c)['type']: return v
        if 4 <= g.T <= 6 and sum(1 for p in g.bf if g.is_cre_perm(p)) >= K and len(g.hand) <= 7:
            held = sum(1 for x in g.hand if 'Creature' in core.card(x)['type'] and x != c)
            if held < keep: return None
        return v
    return pr
res = []
for K, keep in [(99, 0), (3, 1), (4, 1), (4, 2), (5, 1), (6, 2)]:
    cls.priority = make(K, keep)
    Kd, _ = core.run(D, C, M.MOD, 3000, 4242, 'pod')
    print(f"{deck} hold K={K} keep={keep}: T8 {core.cum(Kd,8):5.1f} T10 {core.cum(Kd,10):5.1f} pod {core.podwin(Kd):5.1f}", flush=True)
