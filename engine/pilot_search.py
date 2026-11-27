"""Pilot search (owner, 27 Nov): does playing the SAME deck differently win more?  python3 pilot_search.py <deck> <module> [screen] [full]
Each pilot setting the deck module exposes is tried against the default on the same shuffles (base situation, screen games).
The best one that is ahead goes through the full 14-situation test (robust.py with BENV) - a pilot change is adopted only if it
is above zero in every situation, the same bar as a card swap. The result is a piloting note for the owner, not a decklist change."""
import sys, os, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
deck, m = sys.argv[1:3]; NS = sys.argv[3] if len(sys.argv) > 3 else '3000'; NF = sys.argv[4] if len(sys.argv) > 4 else '6000'
KNOBS = {'sim_wakanda': [('GENJI=0', 'equipment tutors do NOT fetch Genji Glove first'), ('HASTE=1', 'a summoning-sick carrier gets a haste Equipment first'),
                         ('WIPEOPP=5', 'cast a creature wipe once the opponents have 5 creatures (default 8)'), ('WIPEOPP=12', 'wipe only at 12 opponent creatures'),
                         ('PIVOT=1', "after T'Challa has been answered twice, tutors fetch Kaldra Compleat"), ('SSTARGET=other', "Super State on a second body, not T'Challa"),
                         ('WAIT=mana', "wait for T'Challa only if he can be recast now, else equip a backup body"), ('SPLITEQ=8', 'two carriers: spread Equipment past 8 power'),
                         ('FODDER=1', "keep the last living-weapon Germ (don't move its Equipment) while it is T'Challa's only other creature")]}
def robust(benv, n, base_only):
    env = dict(os.environ, BENV=benv)
    if base_only: env['_CHILD'] = '1'
    out = subprocess.run([sys.executable, os.path.join(HERE, 'robust.py'), deck, deck, m, n], env=env, capture_output=True, text=True, cwd=HERE).stdout.strip().split('\n')
    return out
res = []
ONLY = os.environ.get('ONLY')
for benv, why in [k for k in KNOBS.get(m, []) if not ONLY or k[0] in ONLY.split('|')]:
    r = json.loads(robust(benv, NS, True)[-1]); res.append((r['gain'], benv, why, r))
    print('SCREEN %-16s gain %6.2f [%6.2f, %6.2f]  T8/pw default %s -> %s   (%s)' % (benv, r['gain'], r['lo'], r['hi'], r['A'], r['B'], why), flush=True)
best = max(res) if res else None
if best and best[3]['lo'] > 0:
    print('\nFULL 14-situation test for', best[1], flush=True)
    for line in robust(best[1], NF, False): print('  ' + line, flush=True)
else: print('\nNo pilot setting beats the default on the screen - the current piloting stays.', flush=True)
