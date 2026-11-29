"""Infinite combos (owner, 26 Nov 17:16 SGT: 3+ card infinites allowed at honest Bracket 3; 2-card infinites stay banned).

A LINE is a list of slots; each slot is a set of interchangeable cards (or 'CMD' for our commander). The line is LIVE when
every slot has a card on our battlefield, we can pay the start cost (the first blink - an activated ability, so Vibranium pays it),
and we hold a kill outlet (Walking Ballista on the battlefield, or in hand: castable with the infinite colourless mana).
A live line kills the whole table at once (infinite mana -> Ballista pings everyone) - a definite kill - but only when the
turn-6 house rule allows an elimination (core.early() is False). Before that the pilot waits with the pieces on the table.

What can stop it (each a rule, not a flat chance):
  - removal on any piece before we go (every piece is an ordinary card: targeted removal, wipes, artifact wipes, edicts all hit it),
    and once a line is one card short or live-and-waiting the table treats the pieces as the threat (target()).
  - instant removal in response when we start: an opponent holding an instant that can hit a piece breaks the loop
    (activated abilities can't be countered; a held counterspell can counter the Ballista if it has to be cast).
    Our protection (Deflecting Swat, Teferi's Protection...) and our locks (Grand Abolisher...) apply as for any other answer.
Pieces are cast at high priority once they advance a line; tutors fetch the missing piece first (missing()).
"""
import re
from core import card

OUTLET = ('Walking Ballista',)
BLINK = {'Eldrazi Displacer': '{3}', 'Emiel the Blessed': '{3}'}          # {2}{C} / {3}: Vibranium or any colourless pays it
TOKEN_DOUBLE = {'Anointed Procession', 'Doubling Season', 'Mondrak, Glory Dominus', 'Parallel Lives', 'Primal Vigor'}
LINES = [
    # T'Challa ETB makes a Vibranium (artifact); doubled = 2 artifacts; Ironworks: 4 mana per 3-mana blink
    ('tchalla_kci', [{'CMD'}, set(BLINK), {'Krark-Clan Ironworks'}, {'Panharmonicon', 'Roaming Throne'} | TOKEN_DOUBLE]),
    # Battlesphere ETB: 4 Myr (artifact creatures) = 8 mana from either outlet per 3-mana blink. No commander needed.
    ('battlesphere', [{'Myr Battlesphere'}, set(BLINK), {"Ashnod's Altar", 'Krark-Clan Ironworks'}]),
    # Kozilek's Predator: 2 Spawn ({C} each) - doubled 4 mana, or Ashnod's Altar 2 each = 4 mana per 3-mana blink
    ('spawn', [{"Kozilek's Predator", 'Eyeless Watcher'}, set(BLINK), {"Ashnod's Altar"} | TOKEN_DOUBLE]),
]
def _have(g, n): return g.on(g.cmd) if n == 'CMD' else g.on(n)
def pieces(g):
    """Every card name any line uses (for priority / tutoring)."""
    out = set()
    for _, slots in LINES:
        for sl in slots: out |= {n for n in sl if n != 'CMD'}
    return out | set(OUTLET)
def status(g):
    """For each line: (name, slots filled, missing slots) - only lines whose pieces the deck actually holds somewhere."""
    zones = set(g.hand) | set(g.lib) | {p.name for p in g.bf} | set(g.gy)
    res = []
    for nm, slots in LINES:
        if not all(any(n == 'CMD' or n in zones for n in sl) for sl in slots): continue
        miss = [sl for sl in slots if not any(_have(g, n) for n in sl)]
        res.append((nm, len(slots) - len(miss), miss))
    return res
def outlet(g):
    if any(g.on(n) for n in OUTLET): return 'bf'
    if any(n in g.hand for n in OUTLET): return 'hand'
    return None
def near(g):
    """A line is assembled or one piece short (with its outlet findable): the table sees a combo coming."""
    return any(len(m) <= 1 for _, _, m in status(g)) and (outlet(g) or any(n in g.lib for n in OUTLET))
def missing(g, pool, ok=lambda n: True):
    """The card from pool (a library / zone) that best advances a line: a missing piece of the closest line, then the outlet."""
    best = None
    for nm, have, miss in status(g):
        if len(miss) > 2: continue
        for sl in miss:
            for n in sorted(sl):
                if n != 'CMD' and n in pool and ok(n):
                    key = (len(miss), card(n)['mv'])
                    if best is None or key < best[0]: best = (key, n)
    if not outlet(g) and any(len(m) <= 1 for _, _, m in status(g)):   # the kill outlet counts as a missing piece once a line is close
        o = next((n for n in OUTLET if n in pool and ok(n)), None)
        if o and (best is None or best[0][0] >= 1): return o
    return best[1] if best else None
def advances(g, c):
    """Casting c fills a missing slot of a line that is then at most one short (or c is the outlet of an assembled line)."""
    for nm, have, miss in status(g):
        for sl in miss:
            if c in sl and len(miss) <= 2: return True
    return False
def live(g):
    for nm, slots in LINES:
        if all(any(_have(g, n) for n in sl) for sl in slots):
            blink = next(n for n in BLINK if g.on(n))
            if g.can_pay(BLINK[blink]) and outlet(g): return nm, blink
    return None
def target(g, kind):
    """The piece the table aims at once a combo is near: 'creature' or 'noncreature'. None when no combo is near."""
    if not getattr(g.mod, 'COMBOS', False) or not near(g): return None
    best = None
    for nm, have, miss in status(g):
        if len(miss) > 1: continue
        for _, slots in [l for l in LINES if l[0] == nm]:
            for sl in slots:
                on = [p for p in g.bf if (p.name in sl or (sl == {'CMD'} and p.name == g.cmd)) and not p.token]
                if len(on) != 1: continue                                 # a doubled slot is not a single point of failure
                p = on[0]; cre = g.is_cre_perm(p)
                if (kind == 'creature') != cre: continue
                sc = (len(slots), -card(p.name)['mv'])
                if best is None or sc > best[0]: best = (sc, p)
    return best[1] if best else None
def respond(g, line):
    """Opponents with an instant that can hit a single-copy piece answer when we start. True if the loop is broken."""
    pod = g.pod
    if pod is None or pod.our_lock() or pod.teferi(): return False
    import pod as P
    slots = dict(LINES)[line]
    single = []
    for sl in slots:
        on = [p for p in g.bf if (p.name in sl or (sl == {'CMD'} and p.name == g.cmd))]
        if len(on) == 1: single.append(on[0])
    for k in range(3):
        if g.life[k] <= 0: continue
        for c in list(pod.hand[k]):
            _, kind, prm, mv, sp, cols = P.CARDS[c]
            if sp != 'i' or not pod.can_cast(k, c): continue
            if kind == 'kill': hits = [p for p in single if g.is_cre_perm(p) or prm.get('nonland')]
            elif kind == 'abrade': hits = [p for p in single if 'Artifact' in card(p.name)['type'] or g.is_cre_perm(p)]
            else: continue
            if prm.get('how') == 'dmg': hits = [p for p in hits if not g.is_cre_perm(p) or p.t + p.ctr <= prm['n']]
            if prm.get('how') in ('destroy', 'dmg'): hits = [p for p in hits if not pod.indestructible(p)]
            hits = [p for p in hits if not (g.is_cre_perm(p) and pod.shielded(p, cols))]
            if not hits: continue
            if not pod.arch and pod.rng.random() < 0.5: continue          # tapped out / not watching this time
            pod.spend(k, c); g.stats['combo_answered'] += 1
            if pod.respond(prm.get('how', 'destroy') if kind == 'kill' else 'destroy', cols, 'target', prm.get('uncounterable')):
                g.stats['combo_answer_stopped'] += 1; continue
            pod.remove_perm(hits[0], exile=(prm.get('how') == 'exile')); g.stats['combo_piece_lost'] += 1
            return True
    return False
def go(g):
    """Called in our main phases: run a live line if the house rule allows a kill. True if the table died."""
    if not getattr(g.mod, 'COMBOS', False) or g.dead(): return False
    for _ in range(3):
        L = live(g)
        if not L:
            for nm, have, miss in status(g):
                if not miss: g.stats['combo_assembled_no_' + ('outlet' if not outlet(g) else 'mana')] += 1
                elif len(miss) == 1: g.stats['combo_one_short'] += 1
            return False
        if g.early(): g.stats['combo_waiting'] += 1; g.ready_T = min(g.ready_T, g.T); return False
        line, blink = L
        g.stats['combo_try'] += 1
        if respond(g, line): continue
        if outlet(g) == 'hand':
            b = next(n for n in OUTLET if n in g.hand)
            g.hand.remove(b)
            if g.pod and g.pod.counters(b, force=True): g.gy.append(b); g.stats['combo_outlet_countered'] += 1; return False
            g.enter(b, ctr=60)                                                # cast with the infinite mana: X is as large as needed
        for k in g.alive(): g.lost_turn[k] += g.life[k]; g.life[k] = 0
        g.stats['combo_kill'] += 1; g.stats['combo_kill_' + line] += 1
        return True
    return False
