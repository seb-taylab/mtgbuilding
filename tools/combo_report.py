"""Combos one card away for a deck, with the missing card, its result, piece count, legality under the house rules and ownership.
python3 tools/combo_report.py <deck>"""
import sys, os, json, csv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import core
deck = sys.argv[1]; D, C = core.load(deck); have = set(D)
R = json.load(open(os.path.join(ROOT, 'research', 'combos', deck + '.json')))
own = {r['card']: (int(r['real'] or 0), int(r['proxy_printed'] or 0)) for r in csv.DictReader(open(os.path.join(ROOT, 'inventory', 'collection.csv')))}
WIN = ('nfinite', 'Win the game', 'Each opponent loses the game', 'Near-infinite')
rows = []
for v in R['almostIncluded']:
    miss = [c for c in v['cards'] if c not in have and c != C]
    if len(miss) != 1: continue
    m = miss[0]; inf = any(any(w in p for w in WIN) for p in v['produces'])
    two = len(v['cards']) <= 2 and inf
    rows.append((m, len(v['cards']), inf, two, own.get(m, (0, 0)), v['produces'][:3], v['cards']))
from collections import defaultdict
by = defaultdict(list)
for r in rows: by[r[0]].append(r)
print(deck, '- missing cards that complete combos (owned real/proxy):')
for m, rs in sorted(by.items(), key=lambda x: (-sum(1 for r in x[1] if r[2] and not r[3]), x[0])):
    ok = [r for r in rs if r[2] and not r[3]]
    print('  %-34s own %s  combos %d (infinite/win, legal: %d, 2-card banned: %d) | e.g. %s with %s' % (
        m, rs[0][4], len(rs), len(ok), sum(1 for r in rs if r[3]), (ok or rs)[0][5][:2], [c for c in (ok or rs)[0][6] if c != m]))
