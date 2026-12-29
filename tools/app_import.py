"""Bring the app's two files back into the repo: python3 tools/app_import.py <folder with game_log.csv and/or collection.csv> [--write]
Without --write it only shows what would change. The app is right about cards in hand and games; notes and cards only the repo knows are kept.
A card on order in the repo stays on order unless the app says it arrived. --orders-app: take the app's word for orders too."""
import sys, os, csv, io
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GAMES = ['date', 'deck', 'opponent', 'won', 'ended_turn', 'cmd_removed', 'removed_by', 'died_to', 'notes', 'list', 'fun', 'id']; BOX = ['card', 'real', 'proxy_printed', 'proxy_pending', 'note']
def load(p): return list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''))) if os.path.exists(p) else None
def text(fields, rows):
    f = io.StringIO(); w = csv.DictWriter(f, fields, lineterminator='\n', extrasaction='ignore', restval=''); w.writeheader(); w.writerows(rows); return f.getvalue()
def merge_box(old, new, orders_app=False):
    """The repo's cards in their order with the app's numbers, then the cards only the app has."""
    num = lambda r, k: int(r[k] or 0); by = {r['card']: r for r in new}; out = []; changed = []
    for r in old:
        n = by.pop(r['card'], None); m = dict(r, **{k: n[k] for k in BOX[1:4]}) if n else r
        if n and not orders_app: m['proxy_pending'] = str(max(num(n, 'proxy_pending'), num(r, 'proxy_pending') - max(0, num(n, 'proxy_printed') - num(r, 'proxy_printed'))))
        if n and any(num(r, k) != num(m, k) for k in BOX[1:4]): changed.append(r['card'])
        out.append(m)
    added = [r for r in by.values() if any(int(r[k] or 0) for k in BOX[1:4])]
    return out + added, changed, [r['card'] for r in added]
def merge_games(old, new):
    """The app's games, plus lines typed into the repo by hand that the app does not have."""
    was = {r['id']: r for r in old if (r.get('id') or '').strip()}
    new = [dict(r, **{f: r.get(f) or was.get(r['id'], {}).get(f, '') for f in ('removed_by', 'notes')}) for r in new]     # what was added here by hand stays
    return sorted([r for r in old if not (r.get('id') or '').strip()] + new, key=lambda r: r['date'])
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    src, write = sys.argv[1], '--write' in sys.argv; todo = []
    b = load(os.path.join(src, 'collection.csv')); g = load(os.path.join(src, 'game_log.csv'))
    if b is None and g is None: sys.exit('No game_log.csv or collection.csv in ' + src)
    if b is not None:
        p = os.path.join(ROOT, 'inventory', 'collection.csv'); rows, ch, add = merge_box(load(p), b, '--orders-app' in sys.argv); todo.append((p, text(BOX, rows)))
        print('cards: %d changed, %d new' % (len(ch), len(add))); [print('  ', n) for n in (ch + add)[:20]]
        kept = [] if '--orders-app' in sys.argv else [r['card'] for r in rows if any(n['card'] == r['card'] and int(n['proxy_pending'] or 0) < int(r['proxy_pending'] or 0) for n in b)]
        if kept: print('still on order here, not in the app (--orders-app takes the app\'s word):', ', '.join(kept))
    if g is not None:
        p = os.path.join(ROOT, 'games', 'game_log.csv'); old = load(p) or []; rows = merge_games(old, g); todo.append((p, text(GAMES, rows))); print('games: %d -> %d' % (len(old), len(rows)))
    if write: [open(p, 'w', encoding='utf-8', newline='\n').write(t) for p, t in todo]; print('written')
    else: print('nothing written; add --write')
