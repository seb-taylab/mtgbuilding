"""Whole-pool candidate list for a deck: every legal card in the commander's colours that the model can actually see.
python3 mkpool.py <deck> <module> <out file> [max mana value]"""
import sys, re, random, importlib, core
from core import card
deck, modname, out = sys.argv[1], sys.argv[2], sys.argv[3]; MV = int(sys.argv[4]) if len(sys.argv) > 4 else 5
mod = importlib.import_module(modname); M = getattr(mod, 'MOD', mod); D, C = core.load(deck); ci = set(card(C)['ci'])
g = core.Game(D, C, M, random.Random(1), 'gold', 14); gc = sum(1 for n in set(D) if card(n).get('gc'))
BAD = re.compile(r'monarch|initiative|ante|conspiracy|sticker|attraction', re.I); kinds = {}
for k in core.IDX:
    u = card(k); n = u['name']; t = u['text'] or ''; T = u['type']
    if n in kinds or n in D or not set(u['ci']) <= ci or 'Land' in T or u['mv'] > MV or BAD.search(t) or (gc >= 3 and u.get('gc')): continue
    if any(x in T for x in ('Conspiracy', 'Scheme', 'Plane ', 'Phenomenon', 'Vanguard', 'Token', 'Emblem', 'Stickers', 'Dungeon', 'Attraction')) or '//' in n and 'Land' in T: continue
    if not core.offerable(n): continue
    why = []
    try:
        if g.producer(n): why.append('mana')
    except Exception: pass
    if re.search(r'search your library for [^.]*(land|forest|plains|island|mountain) card[^.]*onto the battlefield', t, re.I): why.append('ramp')
    try:
        if M.draw_n(g, n): why.append('draw')
    except Exception: pass
    if M.TUT.search(t): why.append('tutor')
    try:
        c = core.ctl(n)
        if c[0] or sum(c[1]) or c[2] or sum(c[3]) or c[4]: why.append('control')
    except Exception: pass
    if g.PROTECT.search(t) and ('Instant' in T or 'Flash' in t): why.append('protect')
    if g.REMOVAL.search(t) and 'Instant' in T: why.append('removal')
    if core.SILENCE.search(t): why.append('silence')
    if modname == 'sim_wakanda' and 'Equipment' in T: why.append('equipment')
    if modname == 'sim_winota' and 'Creature' in T and u['mv'] <= 3: why.append('body')
    if modname == 'sim_vivi' and 'Creature' not in T and u['mv'] <= 1: why.append('cheap spell')
    if why: kinds[n] = why
open(out, 'w').write('|'.join(kinds))
import collections; c = collections.Counter(w for v in kinds.values() for w in v); print(deck, 'pool', len(kinds), dict(c))
