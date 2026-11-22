"""Model coverage: which cards in a deck the sim actually understands.
usage: python3 tools/coverage.py <deck> <sim_module>
A card is 'specific' if the deck's sim module names it, 'generic' if the shared engine handles its type of effect
(land, mana rock/dork, land ramp, draw spell, tutor, held protection, creature body), else 'blind' (cast as a vanilla
permanent/spell with no effect). Blind cards are where the sim undervalues the deck - check these by hand."""
import sys, os, re, importlib, inspect
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'engine')); import core, base
deck, modname = sys.argv[1], sys.argv[2]
M = importlib.import_module(modname); src = inspect.getsource(M) + inspect.getsource(core)
D, C = core.load(deck); B = base.Base(); g = core.Game(D, C, M.MOD, __import__('random').Random(1))
out = {'specific': [], 'generic': [], 'blind': []}
for n in sorted(set(D)):
    u = core.card(n); t = core.card(n)['type']; txt = u['text'] or ''
    if n in src or n.split(' // ')[0] in src: out['specific'].append(n); continue
    if g.is_land(n) or B.is_ramp(g, n) or B.draw_n(g, n) or B.TUT.search(txt) or ('Instant' in t and g.PROTECT.search(txt)):
        out['generic'].append(n); continue
    if 'Creature' in t and not re.search(r'whenever|at the beginning|: ', txt, re.I): out['generic'].append(n); continue
    out['blind'].append(n)
for k, v in out.items(): print(f'{k} ({len(v)}): ' + ', '.join(v))
