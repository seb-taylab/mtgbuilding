"""Card-correctness audit 3 (30 Nov): what each nonland card costs in the engine on a neutral board (8 basic lands, no other permanents, our
commander in the command zone) vs its Oracle mana cost. Differences are listed with the text clue that could explain them (X, affinity,
improvise, convoke, alternative costs, cost reductions). python3 tools/cost_audit.py"""
import sys, os, random, importlib, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
import core
from core import card
DECKS = {'wakanda_v16': 'sim_wakanda', 'winota_v14': 'sim_winota', 'aesi_landfall_v11': 'sim_landfall', 'arcum_v64': 'sim_arcum'}
CLUE = re.compile(r'\{X\}|Affinity|Improvise|Convoke|rather than pay|without paying|costs? \{\d\} less|Delve|Emerge|Evoke|Dash|Ninjutsu|Escape|Harmonize|Mayhem|Cleave', re.I)
for deck, modn in DECKS.items():
    m = importlib.import_module(modn); D, C = core.load('../decks/' + deck); out = []
    for c in sorted(set(D)):
        u = card(c)
        if 'Land' in u['type']: continue
        g = core.Game(D, C, m.MOD, random.Random(3), 'gold'); g.T = 6; g.bf = []
        for i in range(8): g.enter('Wastes', sick=False, tags=('land',)).born = 1
        try: base, extra = m.MOD.cost(g, c) if hasattr(m.MOD, 'cost') else (u['cost'], 0)
        except Exception as e: out.append('  %-34s ERROR %s' % (c, repr(e)[:60])); continue
        eng = sum(v for k, v in core.pips(base or '').items()) + extra
        if eng != int(u['mv']):
            cl = CLUE.search(u['text'] or ''); out.append('  %-34s oracle %-12s mv %d  engine %-14s+%d = %d   %s' % (c, u['cost'], u['mv'], base, extra, eng, ('(' + cl.group(0) + ')') if cl else 'NO TEXT CLUE'))
    print('== %s: %d differ' % (deck, len(out))); print('\n'.join(out))
