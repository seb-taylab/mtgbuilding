"""What each current deck still needs: cards not in hand today (real or printed proxy), split into 'on order' and 'NOT ordered'.
python3 tools/have_need.py  -> results/have_need.md"""
import csv, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine')); os.chdir(os.path.join(ROOT, 'engine'))
import core
DECKS = [('Wakanda', 'wakanda_v16'), ('Winota', 'winota_v14'), ('Landfall', 'aesi_landfall_v12'), ('Arcum', 'arcum_v64')]
rows = {r['card']: r for r in csv.DictReader(open('../inventory/collection.csv'))}
def q(n, f): return max(int(rows.get(k, {}).get(f) or 0) for k in (n, n.split(' // ')[0]))
out = ['# Have / need by deck', '']; todo = {}
for label, d in DECKS:
    D, C = core.load(d); names = [n for n in dict.fromkeys([C] + D) if 'Basic' not in core.card(n)['type']]
    miss = [n for n in names if q(n, 'real') + q(n, 'proxy_printed') == 0]
    pend = [n for n in miss if q(n, 'proxy_pending')]; new = [n for n in miss if not q(n, 'proxy_pending')]
    out += ['## %s (%s): %d of %d non-basic cards in hand' % (label, d, len(names) - len(miss), len(names)), '',
            '- On order (%d): %s' % (len(pend), ', '.join(pend) or '-'), '- NOT ordered yet (%d): %s' % (len(new), ', '.join(new) or '-'), '']
    for n in new: todo.setdefault(n, []).append(label)
out += ['## Add to the next print order', ''] + ['- %s (%s)' % (n, ', '.join(v)) for n, v in sorted(todo.items())]
open('../results/have_need.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
