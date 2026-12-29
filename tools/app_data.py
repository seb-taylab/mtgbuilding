"""What the web app knows about the decks: python3 tools/app_data.py  -> web/lib/decks.json and web/lib/box.json
decks.json: the lists that are legal today, their cards (kind, cost, picture) and the simulator's numbers from results/baseline_numbers.json.
box.json: inventory/collection.csv, read once when the app is set up. After that the app is right about the box, not this file.
Run it again after a list or the baseline changes. Pictures come from Scryfall: only card names are sent."""
import sys, os, json, csv, time, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, os.path.join(ROOT, 'engine')); os.chdir(os.path.join(ROOT, 'engine'))
import core
DECKS = [('wakanda', 'Wakanda', [('wakanda_v20', 'Play now'), ('wakanda_b3base', 'Full list')]),
         ('winota', 'Winota', [('winota_v17', 'Play now'), ('winota_b3base', 'Full list')]),
         ('arcum', 'Arcum', [('arcum_v66', 'Play now'), ('arcum_b3base', 'Full list')]),
         ('landfall', 'Landfall', [('aesi_landfall_v12', 'Full list')])]
KINDS = ['Land', 'Creature', 'Planeswalker', 'Instant', 'Sorcery', 'Artifact', 'Enchantment']   # first match wins
base = json.load(open('../results/baseline_numbers.json'))
def kind(t): t = t.split(' // ')[0]; return 'Basic land' if t.startswith('Basic') else next((k for k in KINDS if k in t), 'Other')
def pictures(names):
    out = {}; names = sorted(names)
    for i in range(0, len(names), 75):
        body = json.dumps({'identifiers': [{'name': n.split(' // ')[0]} for n in names[i:i + 75]]}).encode()
        r = urllib.request.Request('https://api.scryfall.com/cards/collection', data=body, headers={'User-Agent': 'mtg-engine/0.1', 'Content-Type': 'application/json', 'Accept': 'application/json'})
        for c in json.load(urllib.request.urlopen(r, timeout=60))['data']:
            face = c if 'image_uris' in c else c['card_faces'][0]
            out[c['name'].split(' // ')[0]] = (face['image_uris']['normal'], face['image_uris']['art_crop'], face.get('artist') or c.get('artist') or '')
        time.sleep(0.15)
    return out
decks, cards = [], {}
for key, label, lists in DECKS:
    L = []
    for d, name in lists:
        ok = subprocess.run([sys.executable, '../tools/check_all.py', d], capture_output=True, text=True).stdout
        if '"verdict": "PASS"' not in ok: sys.exit('%s is not legal, so it can not go in the app:\n%s' % (d, ok[-800:]))
        D, C = core.load('../decks/' + d); count = {}
        for n in D: count[n] = count.get(n, 0) + 1
        count.setdefault(C, 1); cards.update({n: core.card(n) for n in count})
        L.append({'id': d, 'label': name, 'cards': count, 'sim': {t: base['%s/%s' % (t, d)][1] for t in ('krenko', 'shera')}})
    decks.append({'id': key, 'name': label, 'commander': C, 'lists': L})
pic = pictures(cards); miss = [n for n in cards if n.split(' // ')[0] not in pic]
if miss: print('no picture:', miss)
info = {}
for n, c in sorted(cards.items()):
    p = pic.get(n.split(' // ')[0], ('', '', ''))
    info[n] = {'kind': kind(c['type']), 'mv': c['mv'], 'img': p[0], 'gc': bool(c.get('gc'))}
for d in decks: p = pic[d['commander'].split(' // ')[0]]; d['art'], d['artist'] = p[1], p[2]
json.dump({'decks': decks, 'cards': info}, open('../web/lib/decks.json', 'w', newline='\n'), indent=0, ensure_ascii=False)
box = [[r['card'], int(r['real'] or 0), int(r['proxy_printed'] or 0), int(r['proxy_pending'] or 0)] for r in csv.DictReader(open('../inventory/collection.csv'))]
json.dump([b for b in box if any(b[1:])], open('../web/lib/box.json', 'w', newline='\n'), ensure_ascii=False)
print(len(decks), 'decks,', len(info), 'cards,', sum(any(b[1:]) for b in box), 'in the box')
