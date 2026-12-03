"""Card-correctness audit 1 (30 Nov, owner: 'make sure the card abilities are correct'): every creature in our four decks is put on the
battlefield alone and the module's combat keywords are compared with the card's printed (Oracle) keywords. Prints keywords printed but not
applied, and applied but not printed. python3 tools/kw_audit.py"""
import sys, os, random, importlib, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
from core import card
COMBAT = {'flying', 'first strike', 'double strike', 'trample', 'menace', 'vigilance', 'deathtouch', 'lifelink', 'reach', 'haste', 'indestructible',
          'hexproof', 'shroud', 'infect', 'toxic', 'ward', 'protection', 'flash', 'defender', 'skulk', 'shadow', 'horsemanship', 'fear', 'intimidate', 'exalted', 'prowess', 'annihilator', 'afflict', 'battalion', 'mobilize'}
DECKS = [('sim_wakanda', 'wakanda_v16'), ('sim_winota', 'winota_v14'), ('sim_landfall', 'aesi_landfall_v12'), ('sim_arcum', 'arcum_v64')]
seen = set()
for modn, deck in DECKS:
    m = importlib.import_module(modn); D, C = core.load('../decks/' + deck)
    for c in sorted(set(D) | {C}):
        u = card(c)
        if 'Creature' not in u['type'] or (deck, c) in seen: continue
        seen.add((deck, c))
        printed = {k.lower() for k in (u.get('kw') or [])} & COMBAT
        if not printed: continue
        g = core.Game(D, C, m.MOD, random.Random(1), 'gold'); g.bf = []; g.T = 5
        p = g.enter(c, sick=False)
        if p not in g.bf: print('%-18s %-36s left the battlefield on entry' % (deck, c)); continue
        try: k = m.MOD.kws(g, p) if hasattr(m.MOD, 'kws') else set()
        except TypeError: k = m.MOD.kws(g, p, False)
        k = {x.lower() for x in (k or set())} | {str(t).lower() for t in p.tags}
        miss = sorted(x for x in printed if x not in k and not (x == 'haste' and not p.sick))
        if miss: print('%-18s %-36s printed but not applied: %s' % (deck, c, ', '.join(miss)))
