"""Commander Spellbook combos for every deck (29 Nov, owner: 'not enough cards considered, not enough EDHREC combos').

Lines come from research/combos/*.json (tools/edhrec_pull.py): every Spellbook variant a deck already has, is one card from, or that uses its
commander. A line is played only if all its pieces are in this deck. It is LIVE when every permanent piece is on our battlefield (spell pieces in
hand), its prerequisites we can check hold (a land drop left, no summoning sickness, our own turn), and the loop's RESULT is a kill - judged
from what the loop produces and what else we control, never assumed:
  direct     - infinite damage / life loss / 'opponents lose' / infinite combat phases / infinite hasty tokens: the table dies now
  mana       - infinite mana: a kill only with a mana sink that kills (Walking Ballista on the battlefield or in hand, Urza (his {5} plays the
               whole library), Craterhoof in hand)
  army       - infinite landfall / creature tokens / artifact or creature ETB with a body-maker out (Baloths, Scute Swarm, Avenger, Field of
               the Dead, Sai): a huge board of tokens - it attacks next combat (summoning sick unless hasty) and can still be wiped
  anything else (infinite storm count, looting with nothing to use it, locks) is not counted as a win.
Lines whose steps need combat damage are left to the deck module's combat (it already plays them). Before turn 6 (house rule) the pilot waits.
What stops it: removal on any piece first; at the go, an opponent's instant on a single-copy piece breaks the loop (as combo.py)."""
import os, re, json, glob
from core import card

HERE = os.path.dirname(os.path.abspath(__file__))
ON = os.environ.get('COMBO2', '1') == '1'
DIRECT = ('Infinite turns', 'Infinite damage', 'loses the game', 'Win the game', 'Infinite combat phases', 'tokens with haste', 'Infinite lifeloss', 'Infinite life loss', 'Infinite combat damage')
MANA = ('Infinite colorless mana', 'Infinite colored mana', 'Infinite green mana', 'Infinite blue mana', 'Infinite red mana', 'Infinite white mana', 'Infinite black mana', 'Infinite mana')
ARMY = ('Infinite landfall triggers', 'Infinite creature tokens', 'Infinite artifact ETB', 'Infinite creature ETB', 'Infinite Forest tokens')
MANA_SINK_BF = ('Walking Ballista', 'Urza, Lord High Artificer')
MANA_SINK_HAND = ('Walking Ballista', 'Craterhoof Behemoth')
BODY_MAKER = {'Infinite landfall triggers': ('Rampaging Baloths', 'Scute Swarm', 'Avenger of Zendikar', 'Field of the Dead', 'Lotus Cobra', 'Tireless Provisioner'),
              'Infinite artifact ETB': ('Sai, Master Thopterist', 'Simulacrum Synthesizer'), 'Infinite creature ETB': (), 'Infinite creature tokens': (), 'Infinite Forest tokens': ()}
_REG = None
def registry():
    global _REG
    if _REG is None:
        seen = {}
        for f in glob.glob(os.path.join(HERE, '..', 'research', 'combos', '*.json')):
            R = json.load(open(f))
            for k in ('included', 'almostIncluded', 'with_commander', 'includedByChangingCommanders', 'edhrec'):
                for v in R.get(k, []): seen[v['id']] = v
        _REG = list(seen.values())
    return _REG
def lines_for(g):
    """Variants whose every piece is in this deck (or is our commander)."""
    if not hasattr(g, 'c2_lines'):
        names = set(g.lib) | set(g.hand) | {p.name for p in g.bf} | set(g.gy) | {g.cmd}
        g.c2_lines = [v for v in registry() if v['cards'] and all(c in names for c in v['cards']) and kind(v) and not combat_only(v)]
    return g.c2_lines
def combat_only(v):
    t = (v.get('steps') or '') + ' ' + (v.get('prereq') or '')
    return bool(re.search(r'combat damage|attacks?\b|declare', t, re.I)) and not any('combat phases' in p for p in v['produces'])
def kind(v):
    P = ' | '.join(v['produces'])
    if any(x in P for x in DIRECT): return 'direct'
    if any(x in P for x in MANA): return 'mana'
    if any(x in P for x in ARMY): return 'army'
    return None
def is_perm(n): return not any(t in card(n)['type'] for t in ('Instant', 'Sorcery'))
def have(g, n):
    if n == g.cmd: return g.on(n)
    return g.on(n) if is_perm(n) and not g.is_land(n) else (n in g.hand if not is_perm(n) else (g.on(n) or n in g.hand))
def missing(g, v): return [n for n in v['cards'] if not have(g, n)]
def prereq_ok(g, v):
    t = v.get('prereq') or ''
    if re.search(r"opponent's turn", t, re.I): return False                       # we only run loops on our own turn
    if re.search(r'able to play a land', t, re.I) and g.drops_used >= 1 + g.mod.extra_drops(g) + g.bonus_drops:
        if not any(p.born == g.T and not p.token and p.name in v['cards'] and g.is_land(p.name) for p in g.bf): return False    # the loop starts with this turn's land drop (that land entered this turn)
    m = re.search(r'at least (three|four|five) Islands between your hand, battlefield, and graveyard', t)
    if m:
        n = {'three': 3, 'four': 4, 'five': 5}[m.group(1)]
        isl = sum(1 for p in g.bf if 'land' in p.tags and not p.token and 'Island' in g.ltype(p)) + sum(1 for c in g.hand + g.gy if 'Island' in card(c)['type'])
        if isl < n: return False
    m = re.search(r'at least (two|three|four) additional ([A-Z][a-z]+)', t)        # 1 Dec: 'You control at least two additional Myr ...'
    if m:
        need = {'two': 2, 'three': 3, 'four': 4}[m.group(1)]; sub = m.group(2)
        extra = sum(1 for p in g.bf if p.name not in v['cards'] and (sub.lower() in p.tags or sub.lower() in p.name.lower() if p.token else sub in card(p.name)['type']))
        if extra < need: return False
    st = v.get('steps') or ''
    m = re.search(r'If you control another ([A-Z][a-z]+) that can tap to produce', st)    # the loop only nets mana with one more mana-making creature of that type
    if m and re.search(r'nets infinite', st):
        sub = m.group(1)
        if not any(p.name not in v['cards'] and not p.token and sub in card(p.name)['type'] and re.search(r'\{T\}[^:]*: Add', card(p.name)['text'] or '') and not p.sick for p in g.bf): return False
    for c in v['cards']:                                                   # a spell piece must be castable now (its own cost; extra costs such as buyback are not charged)
        if not is_perm(c) and not g.can_pay(card(c)['cost']): return False
    for m in re.finditer(r'([A-Z][^.]*?) does not have summoning sickness', t):
        nm = m.group(1).strip()
        p = next((p for p in g.bf if p.name.startswith(nm.split(' ')[0])), None)
        if p and p.sick: return False
    return True
def payoff(g, v):
    k = kind(v)
    if k == 'direct': return 'direct'
    P = ' | '.join(v['produces'])
    mana = k == 'mana' or ('Infinite landfall triggers' in P and any(g.on(n) for n in ('Lotus Cobra', 'Tireless Provisioner')))
    if mana and (any(g.on(n) for n in MANA_SINK_BF) or any(n in g.hand for n in MANA_SINK_HAND)): return 'direct'
    for x, makers in BODY_MAKER.items():
        if x in P and (not makers or any(g.on(n) for n in makers if n not in ('Lotus Cobra', 'Tireless Provisioner'))):
            if x in ('Infinite creature ETB',) and 'Infinite creature tokens' not in P: continue      # ETB alone makes no bodies
            if x == 'Infinite artifact ETB' and not g.on('Sai, Master Thopterist'): continue          # Synthesizer: only MV 3+ - the loops use 0-drops
            return 'army'
    return None
def status(g):
    out = []
    for v in lines_for(g):
        out.append((v, missing(g, v)))
    return out
def near(g): return any(len(m) <= 1 and payoff_possible(g, v) for v, m in status(g))
def payoff_possible(g, v): return kind(v) is not None
def advances(g, c):
    if not ON: return False
    for v, m in status(g):
        if c in m and len(m) <= 2: return True
    return False
def missing_from(g, pool, ok=lambda n: True):
    best = None
    for v, m in status(g):
        if len(m) > 2: continue
        for n in m:
            if n in pool and ok(n):
                key = (len(m), card(n)['mv'])
                if best is None or key < best[0]: best = (key, n)
    return best[1] if best else None
def target(g, kind_):
    """Once a line is one card short or live, the table aims at a single-copy permanent piece."""
    if not ON: return None
    best = None
    for v, m in status(g):
        if len(m) > 1: continue
        for n in v['cards']:
            on = [p for p in g.bf if p.name == n and not p.token]
            if len(on) != 1 or g.is_land(n): continue
            p = on[0]
            if (kind_ == 'creature') != g.is_cre_perm(p): continue
            sc = (len(v['cards']), -card(n)['mv'])
            if best is None or sc > best[0]: best = (sc, p)
    return best[1] if best else None
def respond(g, v):
    pod = g.pod
    if pod is None or not pod.v2 or pod.our_lock() or pod.teferi(): return False
    import pod as P
    single = [p for n in v['cards'] for p in [q for q in g.bf if q.name == n] if sum(1 for q in g.bf if q.name == n) == 1 and not g.is_land(n)]
    for k in range(3):
        if g.life[k] <= 0: continue
        for c in list(pod.hand[k]):
            _, kd, prm, mv, sp, cols = P.CARDS[c]
            if sp != 'i' or not pod.can_cast(k, c): continue
            if kd == 'kill': hits = [p for p in single if g.is_cre_perm(p) or prm.get('nonland')]
            elif kd == 'abrade': hits = [p for p in single if 'Artifact' in card(p.name)['type'] or g.is_cre_perm(p)]
            else: continue
            if prm.get('how') == 'dmg': hits = [p for p in hits if not g.is_cre_perm(p) or p.t + p.ctr <= prm['n']]
            if prm.get('how') in ('destroy', 'dmg'): hits = [p for p in hits if not pod.indestructible(p)]
            hits = [p for p in hits if not (g.is_cre_perm(p) and pod.shielded(p, cols))]
            if not hits: continue
            if not pod.arch and pod.rng.random() < 0.5: continue
            pod.spend(k, c); g.stats['c2_answered'] += 1
            if pod.respond(prm.get('how', 'destroy') if kd == 'kill' else 'destroy', cols, 'target', prm.get('uncounterable')): g.stats['c2_answer_stopped'] += 1; continue
            pod.remove_perm(hits[0], exile=(prm.get('how') == 'exile')); g.stats['c2_piece_lost'] += 1
            return True
    return False
def go(g):
    """Our main phase: run a live line whose result kills (or builds the army). True if the table died."""
    if not ON or g.dead() or getattr(g, 'c2_army_T', -1) >= 0: return False      # an army is built once
    for v, m in status(g):
        if m: continue
        if not prereq_ok(g, v): g.stats['c2_prereq_wait'] += 1; continue
        pay = payoff(g, v)
        if not pay: g.stats['c2_no_payoff'] += 1; continue
        if g.early(): g.stats['c2_waiting'] += 1; g.ready_T = min(g.ready_T, g.T); return False
        g.stats['c2_try'] += 1
        if respond(g, v): return False
        tag = '+'.join(sorted(v['cards']))[:80]
        if pay == 'direct':
            for k in g.alive(): g.lost_turn[k] += g.life[k]; g.life[k] = 0
            g.stats['c2_kill'] += 1; g.stats['c2_kill:' + tag] += 1
            return True
        hasty = g.on("Akroma's Memorial")
        for _ in range(60): g.enter('Combo token', token=True, sick=not hasty, p=4, t=4, tags=('creature', 'artifact') + (('flying',) if g.on('Sai, Master Thopterist') else ()))
        g.c2_army_T = g.T; g.stats['c2_army'] += 1; g.stats['c2_army:' + tag] += 1
        return False
    return False
