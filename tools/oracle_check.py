"""Card-by-card Oracle check: every card in our 4 decks, the opponent lists, and every card name hard-coded in the engine,
compared field by field against the latest Scryfall Oracle bulk file (Scryfall = the Oracle source Moxfield also uses).
Usage: python3 tools/oracle_check.py <oracle-cards.jsonl.gz>"""
import json, gzip, re, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECKS = ['wakanda_v16', 'winota_v14', 'aesi_landfall_v12', 'arcum_v64', 'pod_shera_assumed']
def rec(c):
    f = c.get('card_faces', [c])
    return dict(name=c['name'], type=c['type_line'], mv=float(c.get('cmc', 0)), cost=f[0].get('mana_cost', '') or c.get('mana_cost', ''),
        text='\n//\n'.join(x.get('oracle_text', '') for x in f) if 'card_faces' in c else c.get('oracle_text', ''),
        p=f[0].get('power', c.get('power')), t=f[0].get('toughness', c.get('toughness')), ci=c['color_identity'],
        gc=c.get('game_changer', False), kw=sorted(c.get('keywords', [])), legal=c['legalities'].get('commander'))
scry = {}
for line in gzip.open(sys.argv[1], 'rt'):
    line = line.strip().rstrip(',')
    if not line.startswith('{'): continue
    c = json.loads(line)
    if c.get('layout') in ('art_series', 'token', 'double_faced_token', 'emblem'): continue
    r = rec(c); scry[r['name']] = r
    if ' // ' in r['name']: scry.setdefault(r['name'].split(' // ')[0], r)
local = {v['name']: v for v in json.load(open(os.path.join(ROOT, 'data/universe.json'))).values()}
names = {}
for d in DECKS:
    for f in glob.glob(os.path.join(ROOT, 'decks', d, 'list.txt')):
        for l in open(f):
            l = l.strip()
            if not l or l.startswith('#'): continue
            n = re.sub(r'^\d+x?\s+', '', l); names.setdefault(n, set()).add(d)
src = ' '.join(open(f).read() for f in glob.glob(os.path.join(ROOT, 'engine', '*.py')) if 'cert_' not in f)
for n in local:                                   # card names hard-coded in the engine (opponent cards, special cases)
    if len(n) > 5 and (("'" + n + "'") in src or ('"' + n + '"') in src): names.setdefault(n, set()).add('engine')
bad = 0; checked = 0
for n in sorted(names):
    s = scry.get(n); l = local.get(n)
    if s is None: print('NOT ON SCRYFALL  ', n, sorted(names[n])); bad += 1; continue
    if l is None: print('NOT IN LOCAL DB  ', n, sorted(names[n])); bad += 1; continue
    checked += 1; diffs = []
    for k in ('type', 'cost', 'text', 'p', 't', 'gc'):
        if (l.get(k) or '') != (s.get(k) or ''): diffs.append(k)
    if float(l.get('mv') or 0) != s['mv']: diffs.append('mv')
    if sorted(l.get('ci') or []) != sorted(s['ci']): diffs.append('ci')
    if sorted(l.get('kw') or []) != s['kw']: diffs.append('kw')
    if s['legal'] != 'legal' and 'engine' not in names[n]: diffs.append('LEGALITY=' + s['legal'])
    if diffs:
        bad += 1; print('DIFF', n, sorted(names[n]), diffs)
        for k in diffs:
            if k in ('text', 'type', 'cost', 'kw'): print('   local :', repr(l.get(k))[:400]); print('   oracle:', repr(s.get(k))[:400])
print(f'checked {checked} cards ({len(names)} names); {bad} with differences')
