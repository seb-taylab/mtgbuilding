"""Commander Spellbook combos reachable with a deck plus a card pool: every combo whose cards are all in deck+pool, using at most 2 cards outside the deck.
python3 tools/pool_combos.py <deck> <pool file (| separated)> <out json>"""
import json, sys, urllib.request
sys.path.insert(0, 'tools'); import decklist as DL
deck, poolf, out = sys.argv[1:4]
L = DL.load(deck); have = {n for q, n, c in L}; cmd = [n for q, n, c in L if c]
pool = [x for x in open(poolf).read().split('|') if x and x not in have]
import time
B = int(sys.argv[4]) if len(sys.argv) > 4 else 150
seen = {}; inc = []
for i in range(0, len(pool), B):
    body = json.dumps({'commanders': [{'card': n} for n in cmd], 'main': [{'card': n} for q, n, c in L if not c] + [{'card': n} for n in pool[i:i + B]]}).encode()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://backend.commanderspellbook.com/find-my-combos', data=body, headers={'Content-Type': 'application/json', 'User-Agent': 'mtg-engine/0.1'}), timeout=180))['results']
    except Exception as e: print('batch', i, 'failed', e, flush=True); continue
    for v in r.get('included', []) + r.get('almostIncluded', []):
        if v['id'] not in seen: seen[v['id']] = 1; inc.append(v)
    time.sleep(0.5)
res = []
cardset = have | set(pool)
for v in inc:
    if any(u['card']['name'] not in cardset for u in v['uses']): continue
    cards = [u['card']['name'] for u in v['uses']]; miss = [c for c in cards if c not in have]
    if not miss or len(miss) > 2: continue
    res.append(dict(cards=cards, missing=miss, n=len(cards), uses_cmd=any(c in cmd for c in cards), produces=[p['feature']['name'] for p in v['produces']], bracket=v.get('bracketTag'),
                    desc=(v.get('description') or '')[:600], prereq=(v.get('easyPrerequisites') or '') + ' ' + (v.get('notablePrerequisites') or '')))
json.dump(res, open(out, 'w'), indent=0); print(len(res), 'combos with 1-2 cards outside the deck')
