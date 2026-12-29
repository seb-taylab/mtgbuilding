"""Does bringing the app's files back keep what only the repo knows?  python3 tools/app_import_test.py"""
import app_import as a
row = lambda c, r=0, p=0, o=0, n='': dict(card=c, real=str(r), proxy_printed=str(p), proxy_pending=str(o), note=n)
old = [row('Kept note', 1, 0, 0, 'precon'), row('Arrived', 0, 0, 1), row('Ordered in the repo', 0, 0, 2), row('Never in the app', 0, 0, 0, 'batch 2'), row('Sold', 1)]
app = [row('Kept note', 1), row('Arrived', 0, 1, 0), row('Ordered in the repo', 0, 0, 0), row('Sold', 0), row('New', 1)]
rows, changed, added = a.merge_box(old, app); by = {r['card']: r for r in rows}
assert by['Kept note']['note'] == 'precon' and 'Never in the app' in by and by['Sold']['real'] == '0' and added == ['New']
assert (by['Arrived']['proxy_printed'], by['Arrived']['proxy_pending']) == ('1', '0') and by['Ordered in the repo']['proxy_pending'] == '2' and changed == ['Arrived', 'Sold']
assert {r['card']: r for r in a.merge_box(old, app, True)[0]}['Ordered in the repo']['proxy_pending'] == '0'
g = lambda **k: dict(dict.fromkeys(a.GAMES, ''), date='2026-12-29', deck='winota', **k)
out = a.merge_games([g(id='1', removed_by='wipe', notes='mine'), g(id='gone'), g()], [g(id='1', won='y'), g(id='2', notes='app')])
assert [(r['id'], r['removed_by'], r['notes'], r['won']) for r in out] == [('', '', '', ''), ('1', 'wipe', 'mine', 'y'), ('2', '', 'app', '')]      # a game deleted in the app goes; a line typed here by hand stays
print('PASS')
