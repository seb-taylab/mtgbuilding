"""EDHREC combos for a deck (1 Dec, owner: 'add more EDHREC combos in'). Pulls EDHREC's combo pages for the commander AND for its colour
identity (the most-played combos across every deck in those colours), fetches each combo's full Spellbook record (steps, results,
prerequisites), and keeps those that are 1-2 cards away from the deck, inside its colour identity and Commander-legal.
Writes research/combos/<deck>.json key 'edhrec' (combo2 plays a line only once every piece is in the deck) and prints the shortlist.
python3 tools/edhrec_combos.py <deck>"""
import sys, os, json, urllib.request, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine')); sys.path.insert(0, HERE)
import core
from edhrec_pull import get, slug, slim
IDN = {'R': 'mono-red', 'W': 'mono-white', 'U': 'mono-blue', 'G': 'mono-green', 'B': 'mono-black', 'RW': 'boros', 'WU': 'azorius', 'UG': 'simic', 'GW': 'selesnya', 'UR': 'izzet', 'BG': 'golgari', 'WB': 'orzhov', 'UB': 'dimir', 'BR': 'rakdos', 'RG': 'gruul'}
def ident(ci):
    k = ''.join(c for c in 'WUBRG' if c in ci)
    return next((v for kk, v in IDN.items() if set(kk) == set(k)), None)
def page(path):
    try: d = get('https://json.edhrec.com/pages/combos/%s.json' % path)
    except Exception as e: print('  (no page', path, e, ')'); return []
    return [cl['combo'] | {'cards': [c['name'] for c in cl['cardviews']]} for cl in d['container']['json_dict']['cardlists'] if cl.get('combo')]
if __name__ == '__main__':
    deck = sys.argv[1]; D, C = core.load(deck); have = set(D) | {C}; ci = set(core.card(C)['ci'])
    have0 = {h.split(' // ')[0] for h in have}
    combos = {}
    for p in [slug(C), ident(ci)]:
        if p:
            for c in page(p): combos.setdefault(c['comboId'], c)
    keep = []
    for cid, c in combos.items():
        miss = [n for n in c['cards'] if n.split(' // ')[0] not in have0]
        if not 1 <= len(miss) <= 2: continue
        try: U = [core.card(n) for n in c['cards']]
        except Exception: continue
        if any(not set(u['ci']) <= ci for u in U) or any(u.get('legal', 'legal') not in ('legal', None) for u in U): continue
        try: v = get('https://backend.commanderspellbook.com/variants/%s/' % cid); time.sleep(0.2)
        except Exception: continue
        s = slim(v); s.update(edhrec_decks=c['count'], missing=miss, source='edhrec:' + ('commander' if cid in [x['comboId'] for x in []] else 'pages'), n_cards=len(c['cards']))
        keep.append(s)
    keep.sort(key=lambda s: -s['edhrec_decks'])
    f = os.path.join(ROOT, 'research', 'combos', deck + '.json'); R = json.load(open(f)) if os.path.exists(f) else {}
    R['edhrec'] = keep; json.dump(R, open(f, 'w'), indent=1)
    print(deck, '| EDHREC combos seen:', len(combos), '| 1-2 cards away, in colours:', len(keep))
    for s in keep[:40]: print('  %6d decks | missing %-60s | %d-card | %s' % (s['edhrec_decks'], ' + '.join(s['missing'])[:60], s['n_cards'], ', '.join(s['produces'][:3])[:90]))
