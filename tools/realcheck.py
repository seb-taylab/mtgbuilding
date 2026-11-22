"""Reality check against measured Commander data (playgroup.gg, 1.6M logged games, read 22 Nov 2026):
  mulligans: 64% keep 7, 24% one, 9% two, 3% three+  (about 0.5 mulligans a game) | kept openers average 2.96 lands
  4-player seat win rates 29.1 / 25.7 / 23.6 / 21.5 | median game 9 rounds (all brackets); Bracket 3 guidance: no wins before turn 6
python3 tools/realcheck.py <deck> <sim module> [games]"""
import sys, os, importlib, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import core
deck, modname = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
mod = importlib.import_module(modname); D, cmd = core.load(deck)
K, ST = core.run(D, cmd, mod.MOD, N, 31337, 'pod', trace=True)
mu = collections.Counter(g[2] for g in K.games); ol = collections.Counter(g[3] for g in K.games)
tab = core._tab(); n = sum(sum(c.values()) for c in tab.values()); opp = []
for k, c in tab.items(): opp += [k] * sum(c.values())
import random; r = random.Random(5); ends = sorted(min(g[0], r.choice(opp)) for g in K.games)
print(deck, 'lands in deck', sum(1 for c in D if 'Land' in core.card(c)['type']))
print('  keep 7 / one mulligan / two:', [round(100 * mu[i] / N) for i in range(3)], '(real 64 / 24 / 12)')
print('  lands in kept opener: avg', round(sum(k * v for k, v in ol.items()) / N, 2), '(real 2.96)', {k: round(100 * v / N) for k, v in sorted(ol.items())})
print('  game ends: median round', ends[N // 2], '| over by turn 6:', round(100 * sum(1 for e in ends if e <= 6) / N), '% (real all-bracket: median 9, 16% by round 6)')
print('  our kills before turn 6:', round(100 * sum(1 for g in K.games if g[0] < 6) / N, 1), '% (Bracket 3 expectation: about none)')
print('  pod win going first / random seat / last:', core.podwin(K, seat='first'), K.pw, core.podwin(K, seat='last'))
