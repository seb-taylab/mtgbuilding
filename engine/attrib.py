import sys; sys.path.insert(0, '.')
import core, sim_wakanda, cert_mutations as CM, re
D, C = core.load('../decks/wakanda_v9'); N = 800
def score():
    R, st = sim_wakanda.run(D, C, N, 7, 'mix'); t = [g[0] for g in R.games]; return round(100 * sum(x <= 8 for x in t) / N, 1), R.pw
print('corrected', score(), flush=True)
o = core.Game.try_protect
def old_tp(s, kind='any'):
    # pre-fix protection: hexproof/protection count against wipes, one-target 'Target X' counted as all
    for c in list(s.hand):
        t = s.text(c)
        if 'Instant' in core.card(c)['type'] and re.search(r'hexproof|protection from|indestructible', t) and (s.pool_left >= core.card(c)['mv'] or 'rather than pay' in t or 'without paying' in t):
            s.hand.remove(c); s.gy.append(c); s.stats['protected'] += 1; return 'all'
    return o(s, kind)
for m in ['pain never charged', 'Stoneforge tutors twice', 'One Ring capped at 3 draws, no life', 'wipe saves an Equipment, not the carrier']:
    u = CM.mut(m); print(m, score(), flush=True); u()
core.Game.try_protect = old_tp; print('old protection rules', score(), flush=True); core.Game.try_protect = o
