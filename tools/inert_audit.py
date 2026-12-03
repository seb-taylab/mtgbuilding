"""Card-correctness audit 2 (30 Nov): every nonland card of our four decks is resolved in a mid-game test state (turn 7, eight lands, a few
of our creatures / artifacts, three opponents with boards and hands, cards in graveyards). A full snapshot is compared before / after.
  INERT     - an instant / sorcery whose resolution changed nothing
  ETB-NONE  - a permanent with a 'When ... enters' clause that only entered (nothing else changed)
  STATIC    - a permanent with no enters clause: only entering is expected (listed for completeness, count only)
python3 tools/inert_audit.py [deck ...]"""
import sys, os, random, importlib, copy, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
os.environ.setdefault('POD', '1')
import core
from core import card
DECKS = {'wakanda_v16': 'sim_wakanda', 'winota_v14': 'sim_winota', 'aesi_landfall_v11': 'sim_landfall', 'arcum_v64': 'sim_arcum'}
want = sys.argv[1:] or list(DECKS)
def snap(g):
    s = {'bf': sorted((p.name, p.ctr, p.tapped, tuple(sorted(map(str, p.tags)))) for p in g.bf), 'hand': sorted(g.hand), 'lib': len(g.lib), 'gy': sorted(g.gy),
         'life': (g.mylife, tuple(g.life)), 'poison': tuple(getattr(g, 'poison', [0, 0, 0])), 'cdmg': tuple(getattr(g, 'cdmg', [0, 0, 0]))}
    if g.pod and getattr(g.pod, 'opp', None):
        s['opp'] = tuple((tuple(sorted((n, q) for n, q in o.bf.items() if q)), o.tok, len(o.hand), o.cmd_on, len(o.lib)) for o in g.pod.opp)
        s['podhand'] = tuple(tuple(sorted(h)) for h in g.pod.hand)
    s['stats'] = tuple(sorted((k, v) for k, v in g.stats.items() if v))
    return s
for deck in want:
    modn = DECKS[deck]; m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
    inert, etb, static, err = [], [], 0, []
    for c in sorted(set(D)):
        u = card(c)
        if 'Land' in u['type'] and 'Creature' not in u['type']: continue
        g = core.Game(D, C, m.MOD, random.Random(7), 'pod'); g.T = 7
        try:
            for _ in range(3): g._turn_setup() if hasattr(g, '_turn_setup') else None
        except Exception: pass
        g.bf = [p for p in g.bf if False]
        basics = [x for x in ('Plains', 'Island', 'Forest', 'Mountain', 'Swamp') if any(col in core.card(x).get('prod', []) for col in (g.ci or ['C']))] or ['Wastes']
        for i in range(8): q = g.enter(basics[i % len(basics)], sick=False, tags=('land',)); q.born = 1
        others = [x for x in D if x != c and 'Creature' in card(x)['type'] and 'Land' not in card(x)['type']][:2] + [x for x in D if x != c and 'Artifact' in card(x)['type'] and 'Creature' not in card(x)['type'] and 'Land' not in card(x)['type']][:2]
        for x in others: q = g.enter(x, sick=False); q.born = 1
        g.gy = [x for x in D if x not in others and x != c][:6]
        g.hand = [x for x in D if x not in others and x != c and x not in g.gy][:3]
        if g.pod and getattr(g.pod, 'opp', None):
            for o in g.pod.opp:
                o.cmd_on = True; o.tok = 3
                for x in list(o.lib)[:4]:
                    if x.lower() in core.IDX and 'Land' not in card(x)['type']: o.bf[x] += 1
        before = snap(g)
        try:
            m.MOD.resolve(g, c)
        except Exception as e: err.append((c, repr(e)[:70])); continue
        after = snap(g); changed = [k for k in before if before[k] != after[k]]
        if os.environ.get('EFFECTS') and (not any(t in u['type'] for t in ('Instant', 'Sorcery')) and not re.search(r'enters|When', u['text'] or '') ) is False:
            import collections as _c
            bb, ab = _c.Counter(n for n, *_ in before['bf']), _c.Counter(n for n, *_ in after['bf'])
            d = []
            if ab - bb: d.append('+bf ' + ','.join(sorted((ab - bb).elements()))[:90])
            if bb - ab: d.append('-bf ' + ','.join(sorted((bb - ab).elements()))[:90])
            hb, ha = _c.Counter(before['hand']), _c.Counter(after['hand'])
            if ha - hb: d.append('+hand ' + ','.join(sorted((ha - hb).elements()))[:60])
            if hb - ha: d.append('-hand ' + ','.join(sorted((hb - ha).elements()))[:60])
            if after['lib'] != before['lib']: d.append('lib %+d' % (after['lib'] - before['lib']))
            gb, ga = _c.Counter(before['gy']), _c.Counter(after['gy'])
            if ga - gb: d.append('+gy ' + ','.join(sorted((ga - gb).elements()))[:60])
            if gb - ga: d.append('-gy ' + ','.join(sorted((gb - ga).elements()))[:60])
            if after['life'] != before['life']: d.append('life %s->%s' % (before['life'], after['life']))
            if after.get('opp') != before.get('opp'):
                for k, (x, y) in enumerate(zip(before['opp'], after['opp'])):
                    if x != y:
                        bx, by = dict(x[0]), dict(y[0]); lost = [n for n in bx if by.get(n, 0) < bx[n]]; got = [n for n in by if by[n] > bx.get(n, 0)]
                        d.append('opp%d%s%s%s%s' % (k, (' -' + ','.join(lost))[:50] if lost else '', (' +' + ','.join(got))[:40] if got else '', ' tok %d->%d' % (x[1], y[1]) if x[1] != y[1] else '', ' cmd off' if x[3] and not y[3] else ''))
            if after.get('podhand') != before.get('podhand'): d.append('their answers used')
            ns = sorted(set(k for k, _ in after['stats']) - set(k for k, _ in before['stats']))
            print('EFF %-34s | %s || %s' % (c[:34], ('; '.join(d) or 'NOTHING')[:200], ' '.join(ns)[:80]))
            print('    oracle: %s' % (u['text'] or '').replace('\n', ' / ')[:260])
        if os.environ.get('DBG') == c: print('DBG', c, changed, [(k, before[k], after[k]) for k in changed if k != 'stats'][:3], set(after['stats']) - set(before['stats']))
        perm = not any(t in u['type'] for t in ('Instant', 'Sorcery'))
        only_entered = changed in ([], ['bf'], ['bf', 'stats']) and perm and sorted(set(n for n, *_ in after['bf']) - set(n for n, *_ in before['bf'])) == [c]
        txt = u['text'] or ''
        if not perm and not changed: inert.append(c)
        elif perm and (only_entered or not changed):
            if re.search(r'(When|Whenever) [^.]*? enters', txt) and re.search(r'When (this|' + re.escape(c.split(',')[0]) + r')[^.]*enters', txt): etb.append(c)
            else: static += 1
    print('== %s: %d INERT, %d ETB-NONE, %d static-only, %d errors' % (deck, len(inert), len(etb), static, len(err)))
    for c in inert: print('   INERT    ', c, '|', (card(c)['text'] or '')[:110].replace('\n', ' / '))
    for c in etb: print('   ETB-NONE ', c, '|', (card(c)['text'] or '')[:110].replace('\n', ' / '))
    for c, e in err: print('   ERROR    ', c, e)
