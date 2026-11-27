"""Impact report (owner, 27 Nov: 'advance the model and capability / consideration of the system').
python3 tools/impact.py <deck> <module> [games] [--json out]

Three things the win-rate alone hides:
1. HOW WE LOSE - every game sorted into one outcome: win by T8 / win later / died to the pod (by when) / stalled alive.
   For each, how often our commander was removed, countered or never landed.
2. CARD IMPACT - for every nonland card: how often it is played by turn 5, and the score in games where it was played by T5
   versus games where it was SEEN by T5 but not played (held - too expensive, no target, wrong moment).
   'Seen but not played' is the fair comparison: both groups drew the card, so 'drew more cards' is not what is measured.
   It is still correlation, not cause. CHECKED 27 Nov against the blank test: it matched 3 of Winota's 12 weakest slots and
   0 of Wakanda's 12 - 'held' mostly marks a bad game (no mana, behind) and protection held on purpose. So it is NOT a cut ranking:
   use section 1 (how games end) and the play rates; cuts come from the blank test (pair_search2).
3. DEAD CARDS - cards often held in hand and rarely played.
Score per game: 100 x (kill by T8) + 50 x pod win, as everywhere else."""
import sys, os, json, collections, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
os.environ['AUDIT'] = '1'
import core
deck, modname = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 3000
mod = importlib.import_module(modname); D, C = core.load(deck)
R, _ = mod.run(D, C, N, 4711, os.environ.get('MODE', 'mix'))
A = R.audit; sc = lambda a: 100.0 * (a['t'] <= 8) + 50.0 * a['w']; base = sum(map(sc, A)) / len(A)
def outcome(a):
    if a['t'] <= 8: return 'win by T8'
    if a['t'] < 99: return 'win after T8'
    if a['st'].get('killed_by_pod'):
        dt = next((int(k[7:]) for k in a['st'] if k.startswith('died_T_')), 99)
        return 'died to the pod by T8' if dt <= 8 else 'died to the pod after T8'
    if a['st'].get('self_dead'): return 'died to our own costs'
    return 'stalled (alive, no kill by T14)'
print('%s  %d games  score %.1f  (win by T8 %.1f%%, pod win %.1f%%)' % (os.path.basename(deck.rstrip('/')), N, base,
      100 * sum(a['t'] <= 8 for a in A) / N, 100 * sum(a['w'] for a in A) / N))
print('\n1. HOW THE GAMES END')
O = collections.defaultdict(list)
for a in A: O[outcome(a)].append(a)
print('   %-34s %6s  %8s %8s %8s %8s' % ('outcome', 'games', 'cmd hit', 'cmd x2+', 'countrd', 'no cmd'))
for k in ('win by T8', 'win after T8', 'died to the pod by T8', 'died to the pod after T8', 'died to our own costs', 'stalled (alive, no kill by T14)'):
    g = O.get(k, [])
    if not g: continue
    f = lambda p: '%7.0f%%' % (100 * sum(1 for a in g if p(a)) / len(g))
    print('   %-34s %5.1f%%  %s %s %s %s' % (k, 100 * len(g) / N, f(lambda a: a['st'].get('cmd_removed', 0) >= 1), f(lambda a: a['st'].get('cmd_removed', 0) >= 2),
          f(lambda a: a['st'].get('cmd_countered', 0) >= 1), f(lambda a: not a['st'].get('cmd_cast'))))
print('   (cmd hit = our commander removed at least once; x2+ = twice or more; countrd = countered; no cmd = never cast)')
print('\n2. CARD PLAY RATES  (P - H is NOT a cut ranking: it matched the blank test on 3 of 12 / 0 of 12 slots)')
rows = []
for c in sorted(set(D) - {C}):
    if 'Land' in core.card(c)['type']: continue
    seen = [a for a in A if a['seen'].get(c, 99) <= 5]; pl = [a for a in seen if a['play'].get(c, 99) <= 5]; held = [a for a in seen if a['play'].get(c, 99) > 5]
    ever = sum(1 for a in A if c in a['play']) / N
    s_pl = sum(map(sc, pl)) / len(pl) if pl else None; s_h = sum(map(sc, held)) / len(held) if held else None
    rows.append(dict(card=c, mv=core.card(c)['mv'], seen5=len(seen) / N, played5=len(pl) / max(1, len(seen)), ever=ever,
                     s_played=s_pl, s_held=s_h, delta=(s_pl - s_h) if s_pl is not None and s_h is not None and len(pl) >= 30 and len(held) >= 30 else None))
print('   %-38s %4s %7s %9s %8s %8s %8s' % ('card', 'mv', 'seen T5', 'played|s', 'score P', 'score H', 'P - H'))
for r in sorted(rows, key=lambda r: -(r['delta'] if r['delta'] is not None else -999)):
    fm = lambda x: '%8.1f' % x if x is not None else '       -'
    print('   %-38s %4g %6.0f%% %8.0f%% %s %s %s' % (r['card'][:38], r['mv'], 100 * r['seen5'], 100 * r['played5'], fm(r['s_played']), fm(r['s_held']), fm(r['delta'])))
print('   (played|s = played by T5 when seen by T5; P - H shown only with 30+ games each side; correlation, not cause)')
print('\n3. OFTEN HELD, RARELY PLAYED  (seen by T5 in 20%+ of games, played by T5 in under 40% of those)')
dead = [r for r in rows if r['seen5'] >= 0.2 and r['played5'] < 0.4]
for r in sorted(dead, key=lambda r: r['played5']): print('   %-38s seen by T5 %3.0f%%, played by T5 %3.0f%% of those, ever played %3.0f%%' % (r['card'][:38], 100 * r['seen5'], 100 * r['played5'], 100 * r['ever']))
if not dead: print('   none')
if '--json' in sys.argv: json.dump({'base': base, 'outcomes': {k: len(v) / N for k, v in O.items()}, 'cards': rows}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
