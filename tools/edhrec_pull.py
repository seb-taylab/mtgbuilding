"""Pull EDHREC card lists and Commander Spellbook combos for a deck (29 Nov, owner: 'not enough cards considered, not enough EDHREC combos').
python3 tools/edhrec_pull.py <deck>   -> research/edhrec/<slug>.json (every card list on the commander page, with synergy / inclusion)
                                         research/combos/<deck>.json (Spellbook: combos the deck already has, combos one card away, and every
                                         combo that uses the commander)"""
import sys, os, json, re, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine'))
import core
UA = {'User-Agent': 'mtg-engine/0.1', 'Content-Type': 'application/json'}
def get(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=90))
def slug(n): return re.sub(r'[^a-z0-9]+', '-', re.sub(r"[',.]", '', n.lower().split(' // ')[0])).strip('-')
def edhrec(cmd, theme=''):
    d = get('https://json.edhrec.com/pages/commanders/%s%s.json' % (slug(cmd), ('/' + theme) if theme else ''))
    out = {}
    for cl in d['container']['json_dict']['cardlists']:
        for c in cl['cardviews']:
            out.setdefault(c['name'], dict(lists=[], synergy=c.get('synergy', 0), decks=c.get('num_decks', 0), potential=c.get('potential_decks', 1)))['lists'].append(cl['header'])
    return out
def spellbook_deck(names, cmd):
    r = get('https://backend.commanderspellbook.com/find-my-combos', {'commanders': [{'card': cmd}], 'main': [{'card': n} for n in names]})['results']
    return r
def spellbook_card(cmd, limit=200):
    url = 'https://backend.commanderspellbook.com/variants/?' + urllib.parse.urlencode({'q': 'card="%s"' % cmd, 'limit': limit})
    return get(url).get('results', [])
def slim(v):
    return {'id': v['id'], 'cards': [u['card']['name'] for u in v['uses']], 'produces': [p['feature']['name'] for p in v.get('produces', [])],
            'identity': v.get('identity'), 'bracket': v.get('bracketTag'), 'popularity': v.get('popularity'), 'steps': (v.get('description') or '')[:600],
            'prereq': (v.get('easyPrerequisites') or v.get('notablePrerequisites') or '')[:300]}
if __name__ == '__main__':
    deck = sys.argv[1]; D, C = core.load(deck); names = sorted(set(d for d in D if d != C))
    E = edhrec(C); json.dump(E, open(os.path.join(ROOT, 'research', 'edhrec', slug(C) + '.json'), 'w'), indent=0)
    R = spellbook_deck(names, C)
    out = {k: [slim(v) for v in R.get(k, [])] for k in ('included', 'includedByChangingCommanders', 'almostIncluded', 'almostIncludedByAddingColors')}
    out['with_commander'] = [slim(v) for v in spellbook_card(C)]
    json.dump(out, open(os.path.join(ROOT, 'research', 'combos', deck + '.json'), 'w'), indent=1)
    print(deck, C, '| EDHREC cards:', len(E), '| in deck:', sum(1 for n in E if n in names),
          '| combos in deck:', len(out['included']), '| one card away:', len(out['almostIncluded']), '| with commander:', len(out['with_commander']))
