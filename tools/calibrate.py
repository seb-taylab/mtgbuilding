"""Reality check (owner, 27 Nov: 'advance the system further'): does the model's pod behave like the real pod?
python3 tools/calibrate.py [games log csv] [model games]

Every result so far comes from the simulated pod. This compares it with real games, logged one line per game in
games/game_log.csv (template: tools/real_games_template.csv; the old pre-v2 checker is tools/calibrate_v1_profile.py):
  date, deck, won (y/n), ended_turn (the turn we won or died; blank if it went long), cmd_removed (times our commander was removed),
  removed_by (edict / wipe / spot / counter - comma list, optional), died_to (combat / drain / combo / concede - blank if we won)
For each deck with real games it runs the model and shows the model figure, the real figure and whether the real one falls inside
what the model would produce with that many games (95% range). 'OFF' means the model disagrees with your table on that point -
the thing to fix before trusting a close swap result. Few games = wide ranges: 10 games tell you little, 30+ start to bite."""
import sys, os, csv, math, collections, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
os.environ['AUDIT'] = '1'; os.environ.setdefault('POD', '1')
import core
LOG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'games', 'game_log.csv'); N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
# 29 Nov audit: current adopted lists, all four decks, and which deck the Krenko player brought ('opponent' column: krenko / shera)
DECKS = {'wakanda': ('wakanda_v16', 'sim_wakanda'), 'winota': ('winota_v14', 'sim_winota'), 'landfall': ('aesi_landfall_v12', 'sim_landfall'), 'arcum': ('arcum_v64', 'sim_arcum')}
TABLE = os.environ.get('CAL_TABLE')
rows = [r for r in csv.DictReader(open(LOG, encoding='utf-8')) if r.get('deck', '').strip()] if os.path.exists(LOG) else []
other = [r for r in rows if (r.get('opponent') or 'krenko').strip().lower() not in ('krenko', 'shera')]      # the app also logs other tables; the model has no such pod
if other: rows = [r for r in rows if r not in other]; print('%d game(s) against another table left out: the model only knows krenko and shera' % len(other)) if TABLE is None else None
tables = sorted({(r.get('opponent') or 'krenko').strip().lower() for r in rows})
if rows and TABLE is None:                                           # one pass per table: the pod model reads SHERA at import
    import subprocess
    for t in tables: subprocess.run([sys.executable] + sys.argv, env=dict(os.environ, CAL_TABLE=t, SHERA='1' if t == 'shera' else '0'))
    sys.exit()
rows = [r for r in rows if (r.get('opponent') or 'krenko').strip().lower() == TABLE]
if rows: print('\n=== table: Krenko player on %s ===' % TABLE)
if not rows: print('No real games logged yet in', LOG, '- fill in one line per game (template: tools/real_games_template.csv).'); sys.exit()
def rng(p, n):
    """The 95% range of a share the model says is p, seen over n real games."""
    h = 1.96 * math.sqrt(max(p * (1 - p), 1e-9) / n); return max(0, p - h), min(1, p + h)
by = collections.defaultdict(list)
for r in rows: by[(r['deck'].strip().lower(), (r.get('list') or '').strip())].append(r)       # the app says which list was played; older lines do not
for (dk, played), games in by.items():
    if dk not in DECKS: print('unknown deck %r (known: %s)' % (dk, ', '.join(DECKS))); continue
    name, modn = DECKS[dk]; name = played or name
    if not os.path.isdir(os.path.join(HERE, '..', 'decks', name)): print('unknown list %r' % name); continue
    mod = importlib.import_module(modn); D, C = core.load(os.path.join(HERE, '..', 'decks', name))
    R, _ = core.run(D, C, mod.MOD, N, 777, 'pod'); A = R.audit; n = len(games)
    yes = lambda r, k: r.get(k, '').strip().lower() in ('y', 'yes', '1', 'won', 'w')
    real, model = collections.OrderedDict(), collections.OrderedDict()
    real['won the game'] = sum(yes(r, 'won') for r in games) / n; model['won the game'] = sum(a['w'] for a in A) / N
    ended = [int(r['ended_turn']) for r in games if yes(r, 'won') and r.get('ended_turn', '').strip().isdigit()]
    real['won by turn 8'] = sum(1 for t in ended if t <= 8) / n; model['won by turn 8'] = sum(1 for a in A if a['t'] <= 8) / N
    real['died by turn 8'] = sum(1 for r in games if not yes(r, 'won') and r.get('ended_turn', '').strip().isdigit() and int(r['ended_turn']) <= 8) / n
    model['died by turn 8'] = sum(1 for a in A if a['st'].get('killed_by_pod') and any(k.startswith('died_T_') and int(k[7:]) <= 8 for k in a['st'])) / N
    cr = [int(r['cmd_removed']) for r in games if r.get('cmd_removed', '').strip().isdigit()]
    if cr:
        real['commander removed at least once'] = sum(1 for x in cr if x >= 1) / len(cr); model['commander removed at least once'] = sum(1 for a in A if a['st'].get('cmd_removed', 0) >= 1) / N
        real['commander removed twice or more'] = sum(1 for x in cr if x >= 2) / len(cr); model['commander removed twice or more'] = sum(1 for a in A if a['st'].get('cmd_removed', 0) >= 2) / N
    print('\n%s (model %s, %d real games)' % (dk.title(), name, n))
    print('   %-34s %8s %8s   %s' % ('', 'model', 'real', 'verdict'))
    for k in model:
        if k not in real: continue
        m_, r_ = model[k], real[k]; lo, hi = rng(m_, n)
        v = 'ok' if lo <= r_ <= hi else ('OFF - real is %s' % ('higher' if r_ > hi else 'lower'))
        print('   %-34s %7.0f%% %7.0f%%   %s' % (k, 100 * m_, 100 * r_, v))
    rb = collections.Counter(x.strip().lower() for r in games for x in (r.get('removed_by') or '').split(',') if x.strip())
    if rb:
        mb = collections.Counter()
        for a in A:
            for k, v in a['st'].items():
                if k.startswith('cmd_by:'): mb['edict' if 'edict' in k else 'wipe' if 'wipe' in k else 'spot'] += v
            mb['counter'] += a['st'].get('cmd_countered', 0)
        tm, tr = sum(mb.values()) or 1, sum(rb.values())
        print('   what removed the commander (share):  ' + '  '.join('%s model %.0f%% / real %.0f%%' % (k, 100 * mb[k] / tm, 100 * rb[k] / tr) for k in ('edict', 'wipe', 'spot', 'counter')))
    if n < 15: print('   (only %d games: the ranges are wide - read this as a first hint, not a verdict)' % n)
