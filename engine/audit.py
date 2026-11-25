"""Card-by-card audit: how does the model treat each card, next to what the card says.  python3 audit.py <deck> <module> [all]"""
import sys, re, random, importlib, json
import core
from core import card
deck, modname = sys.argv[1], sys.argv[2]; ALL = len(sys.argv) > 3
mod = importlib.import_module(modname); M = getattr(mod, 'MOD', mod); D, C = core.load(deck)
src = open(modname + '.py').read(); shared = open('core.py').read() + open('base.py').read()
g = core.Game(D, C, M, random.Random(1), 'gold', 14)
def treat(n):
    u = card(n); t = u['text'] or ''; T = u['type']; out = []
    if re.search(r"['\"]" + re.escape(n).replace("'", r"\\?'") + r"['\"]", src) or n.replace("'", "\\'") in src: out.append('NAMED in deck module')
    if n in shared or n.replace("'", "\\'") in shared: out.append('named in shared engine')
    if 'Land' in T:
        out.append('land ' + ''.join(sorted(g.land_colours(n)))); return out
    pr = g.producer(n)
    if pr: out.append('mana %d %s' % (pr[1], ''.join(sorted(pr[0]))))
    if re.search(r'search your library for [^.]*land card[^.]*onto the battlefield', t, re.I): out.append('land ramp')
    try:
        if M.draw_n(g, n): out.append('draw %d' % M.draw_n(g, n))
    except Exception: pass
    if M.TUT.search(t) and 'hand' in t: out.append('tutor to hand')
    c = core.ctl(n)
    if c[0] or sum(c[1]) or c[2] or sum(c[3]) or c[4]: out.append('control ' + str(tuple(round(x, 2) if not hasattr(x, '__len__') else tuple(round(y, 2) for y in x) for x in c)))
    if g.PROTECT.search(t) and ('Instant' in T or 'Flash' in t): out.append('protection (held)')
    elif g.SWAP.search(t) and 'target spell' in t and 'Instant' in T: out.append('redirect protection (held)')
    if 'Equipment' in T and 'def eqinfo' in src: out.append('equipment (parsed by deck module)')
    if re.search(r'you may play an additional land this turn', t, re.I): out.append('extra land drop')
    if re.search(r'^Harmonize', t, re.M): out.append('harmonize from graveyard')
    if core.PACT.search(t): out.append('pact upkeep charged')
    if core.OCELOT.search(t): out.append('cat token on lifelink hit')
    if core.ARCHIVIST.search(t): out.append('draws when opponents search (~1 per 2 rounds)')
    if core.HOPE.search(t): out.append('one opponent cannot stop lethal after it hits')
    if 'Instant' in T and g.REMOVAL.search(t) and 'instant removal' not in ' '.join(out): out.append('instant removal (held)')
    if core.SOFT.search(t): out.append('tax counter (often paid)')
    if core.SILENCE.search(t): out.append('silence (held for kill turn)')
    if 'Instant' in T and re.search(r'(destroy|exile) target', t, re.I): out.append('instant removal (held)')
    if 'Creature' in T: out.append('body %s/%s %s' % (u['p'], u['t'], ','.join(u.get('kw') or [])))
    try:
        if n in M.HOLD: out.append('HELD, never cast')
    except Exception: pass
    return out
rows = []
for n in dict.fromkeys(D):
    if 'Basic' in card(n)['type']: continue
    tr = treat(n); u = card(n); t = (u['text'] or '').replace('\n', ' / ')
    generic = not any(x.startswith('NAMED') or x.startswith('named') for x in tr)
    weak = generic and (not tr or all(x.startswith('body') or x.startswith('land') for x in tr)) and len(re.sub(r'\([^)]*\)', '', t)) > 40
    rows.append((n, tr, t, generic, weak))
print(deck, 'cards', len(rows), '| named handlers', sum(not r[3] for r in rows), '| generic only', sum(r[3] for r in rows), '| text the model may be ignoring', sum(r[4] for r in rows))
for n, tr, t, generic, weak in rows:
    if ALL or weak: print(('?? ' if weak else '   ') + n, '=>', '; '.join(tr) or 'NOTHING', '\n      ', t[:300])
