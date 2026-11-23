"""Why do games stall?  python3 stall.py <deck> <sim module> [games]  -> stall rate split by what happened to us in the game."""
import sys, random, importlib, collections
import core
deck, modname = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
mod = importlib.import_module(modname); D, C = core.load(deck); M = getattr(mod, 'MOD', mod)
rng = random.Random(99); R = []
for _ in range(N):
    g = core.Game(D, C, M, random.Random(rng.random()), 'mix', 14); t = g.run(); R.append((t, dict(g.stats)))
st = lambda rows: round(100 * sum(1 for t, _ in rows if t > 10) / max(1, len(rows)), 1)
print(deck, 'games', N, 'stall %', st(R))
for k in ('wiped', 'cmd_removed', 'engine_removed', 'lethal_stopped', 'must_missed', 'mull'):
    a = [r for r in R if r[1].get(k, 0) == 0]; b = [r for r in R if r[1].get(k, 0) == 1]; c = [r for r in R if r[1].get(k, 0) >= 2]
    print(f'  {k:15s} never: {100*len(a)//N:3d}% of games, stall {st(a):5.1f} | once: {100*len(b)//N:3d}%, stall {st(b):5.1f} | twice+: {100*len(c)//N:3d}%, stall {st(c):5.1f}')
clean = [r for r in R if not any(r[1].get(k, 0) for k in ('wiped', 'cmd_removed', 'engine_removed', 'lethal_stopped'))]
print('  untouched games:', 100 * len(clean) // N, '% stall', st(clean))
