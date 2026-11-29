"""Certification fixtures for the Arcum Dagsson deck (29 Nov: ported to the main engine, 0/90 cards certified).
Every fixture plays the card in an Arcum game (sim_arcum) and checks the Oracle text's result.
Policy: no model limits (no owner decision for Arcum: the strict default) - a clause is HANDLED, or INAPPLICABLE with a reason and a reopen rule."""
import random
import core
from core import card
from cert_fixtures import fx
_A = None
def AG(T=4, lib=None, hand=None, seed=1):
    """An Arcum game with an empty board on turn T (no pod). lib: exact library (top first)."""
    global _A
    import sim_arcum
    if _A is None: _A = core.load('../decks/arcum_v54')
    D, C = _A
    g = core.Game(D, C, sim_arcum.MOD, random.Random(seed), 'pod')
    g.bf = []; g.gy = []; g.hand = list(hand or []); g.T = T; g.mylife = 40; g.stats.clear()
    g.life = [40, 40, 40]; g.cdmg = [0, 0, 0]; g.poison = [0, 0, 0]; g.cmd_zone = True; g.tax = 0; g.drops_used = 0; g.bonus_drops = 0; g.casts = 0
    g.pod = None; g.prof = dict(g.prof, block=0); g.saga = {}; g.cyst = None; g.untap_used = set(); g.untap_T = -1; g.one_spell = False; g.luck = False
    if lib is not None: g.lib = list(lib)
    return g
def MO(): import sim_arcum; return sim_arcum.MOD
def land(g, n, tapped=False):
    p = g.enter(n, sick=False, tags=('land',)); p.tapped = tapped; return p
def perm(g, n, sick=False): p = g.enter(n); p.sick = sick; return p
def on(g, n): return next((p for p in g.bf if p.name == n), None)
def drop(g, c):
    g.hand.append(c) if c not in g.hand else None; g.drops_used = 0; MO().land_drops(g)
def isl(g, k):
    for _ in range(k): land(g, 'Island')
# ------------------------------------------------------------------ lands
@fx('AR-island')
def _():   # a basic Island: {T}: Add {U}
    g = AG(); drop(g, 'Island'); return g.avail() == 1 and g.can_pay('{U}')
@fx('AR-colourless-lands')
def _():   # Crystal Vein, Mishra's Factory, Blinkmoth / Inkmoth Nexus, Academy Ruins, Inventors' Fair: {T}: Add {C} - not {U}
    ok = True
    for n in ('Crystal Vein', "Mishra's Factory", 'Blinkmoth Nexus', 'Inkmoth Nexus', 'Academy Ruins', "Inventors' Fair", 'City of Traitors'):
        g = AG(); land(g, n); ok &= g.avail() >= 1 and not g.can_pay('{U}')
    return ok
@fx('AR-blue-lands')
def _():   # Minamo, Otawara, Seat of the Synod: {T}: Add {U}; the Seat is an artifact
    ok = True
    for n in ("Minamo, School at Water's Edge", 'Otawara, Soaring City', 'Seat of the Synod'):
        g = AG(); land(g, n); ok &= g.can_pay('{U}')
    g = AG(); land(g, 'Seat of the Synod'); return ok and MO().n_art(g) == 1
@fx('AR-tomb')
def _():   # Ancient Tomb: {C}{C}, 2 damage to us
    g = AG(); land(g, 'Ancient Tomb'); ok = g.avail() == 2; g.pay('{2}'); return ok and g.mylife == 38
@fx('AR-traitors')
def _():   # City of Traitors: {C}{C}; when we play another land, sacrifice it
    g = AG(); land(g, 'City of Traitors'); ok = g.avail() == 2; drop(g, 'Island'); return ok and not on(g, 'City of Traitors') and g.avail() == 1
@fx('AR-cavern')
def _():   # Cavern of Souls (Construct): {C} for anything; any colour for a Construct creature spell, and that spell can't be countered
    g = AG(); land(g, 'Cavern of Souls'); a = not g.can_pay('{U}')
    g.paying_for = 'Thought Monitor'; b = g.can_pay('{U}'); g.paying_for = 'Sai, Master Thopterist'; c = not g.can_pay('{U}'); g.paying_for = None
    return a and b and c and MO().CAVERN_TYPE == 'Construct' and 'Construct' in card('Thought Monitor')['type']
@fx('AR-cavern-uncounterable')
def _():   # a Construct creature spell with Cavern out is not countered by the pod (Base.countered)
    import pod
    g = AG(); land(g, 'Cavern of Souls'); g.pod = pod.Pod(g); g.pod.counters = lambda c, force=False: True
    return MO().countered(g, 'Thought Monitor') is False and MO().countered(g, 'Sai, Master Thopterist') is True
@fx('AR-gemstone')
def _():   # Gemstone Caverns: in the opening hand when not first: begins on the battlefield with luck (any colour), a card exiled; else {C}
    g = AG(); land(g, 'Gemstone Caverns'); a = not g.can_pay('{U}'); g.luck = True; return a and g.can_pay('{U}')
@fx('AR-gemstone-opening')
def _():   # core.Game start: seat 2-4 with Caverns in hand - it starts on the battlefield, hand one smaller
    import cert_fixtures_arcum as X
    for sd in range(200):
        g = core.Game(*X._A, MO(), random.Random(sd), 'pod')
        if g.stats.get('gemstone_luck'): return on(g, 'Gemstone Caverns') is not None and g.luck and len(g.hand) <= 6
    return False
@fx('AR-hall-tapped')
def _():   # Hall of the Bandit Lord enters tapped; {T}, pay 3 life: {C}
    g = AG(); drop(g, 'Hall of the Bandit Lord'); a = on(g, 'Hall of the Bandit Lord').tapped
    on(g, 'Hall of the Bandit Lord').tapped = False; g.pay('{1}'); return a and g.mylife == 37
@fx('AR-hall-haste')
def _():   # its mana spent on Arcum: he gains haste (activates the turn he lands), 3 life paid
    g = AG(T=4, lib=['Island'] * 3 + ['Simulacrum Synthesizer']); land(g, 'Hall of the Bandit Lord'); isl(g, 3); perm(g, 'Memnite')
    MO().hall_arcum(g); a = on(g, 'Arcum Dagsson')
    return a is not None and not a.sick and g.mylife == 37 and g.stats['hall_haste'] == 1 and g.avail() == 0
@fx('AR-hall-no-haste-without')
def _():   # no Hall: Arcum is summoning sick - no activation on his first turn
    g = AG(lib=['Simulacrum Synthesizer']); isl(g, 4); perm(g, 'Memnite'); g.hand = []; MO().main(g)
    return on(g, 'Arcum Dagsson') is not None and on(g, 'Memnite') is not None and g.stats['arcum_act'] == 0
@fx('AR-skerry')
def _():   # Saprazzan Skerry: enters tapped with two depletion counters; {T}, remove one: {U}{U}; none left: sacrificed
    g = AG(); drop(g, 'Saprazzan Skerry'); p = on(g, 'Saprazzan Skerry'); a = p.tapped and p.ctr == 2
    g.T += 1; g.untap_step(); MO().skerry(g); b = g.avail() == 2 and g.can_pay('{U}{U}') and p.ctr == 1
    g.bf = [q for q in g.bf if 'temp' not in q.tags]; g.untap_step(); MO().skerry(g)
    return a and b and g.avail() == 2 and not on(g, 'Saprazzan Skerry')
@fx('AR-gardens')
def _():   # The Mycosynth Gardens: {T}: {C}; '{1},{T}: any colour' nets no extra mana - counted as {C} only
    g = AG(); land(g, 'The Mycosynth Gardens'); return g.avail() == 1 and not g.can_pay('{U}')
@fx('AR-minamo')
def _():   # Minamo: {U},{T}: untap target legendary permanent - a tapped Arcum activates again
    g = AG(); land(g, "Minamo, School at Water's Edge"); land(g, 'Island'); a = perm(g, 'Arcum Dagsson'); a.tapped = True
    ok = MO().untap_one(g); return ok and not a.tapped and on(g, "Minamo, School at Water's Edge").tapped and g.stats['untap_minamo'] == 1
@fx('AR-ruins')
def _():   # Academy Ruins: {1}{U},{T}: a key artifact from our graveyard on top of the library (end step)
    g = AG(lib=['Island']); land(g, 'Academy Ruins'); isl(g, 2); g.gy = ['Simulacrum Synthesizer']; MO().end_step(g)
    return g.lib[0] == 'Simulacrum Synthesizer' and not g.gy and on(g, 'Academy Ruins').tapped
@fx('AR-fair')
def _():   # Inventors' Fair: upkeep with 3+ artifacts gain 1; {4},{T}, sacrifice, 3+ artifacts: an artifact card to hand
    g = AG(lib=['Island', 'Simulacrum Synthesizer']); land(g, "Inventors' Fair"); [perm(g, x) for x in ('Sol Ring', 'Mind Stone', 'Memnite')]
    MO().upkeep(g); a = g.mylife == 41; isl(g, 2); MO().sinks(g)
    g2 = AG(); land(g2, "Inventors' Fair"); perm(g2, 'Sol Ring'); MO().upkeep(g2)
    return a and 'Simulacrum Synthesizer' in g.hand and not on(g, "Inventors' Fair") and g2.mylife == 40
@fx('AR-manlands')
def _():   # {1}: Inkmoth 1/1 flying infect, Blinkmoth 1/1 flying, Factory 2/2 until end of turn - they attack; infect is poison
    g = AG(T=7); land(g, 'Inkmoth Nexus'); land(g, 'Blinkmoth Nexus'); land(g, "Mishra's Factory"); isl(g, 3)
    MO().combat(g)
    return g.poison[0] + g.poison[1] + g.poison[2] == 1 and 120 - sum(g.life) == 3 and not any('animated' in p.tags for p in g.bf)
@fx('AR-saga')
def _():   # I: {T}: {C}. II (next turn): {2},{T}: a Construct. III: an artifact with mana cost {0}/{1} onto the battlefield, the Saga sacrificed
    g = AG(T=2, lib=['Sol Ring', 'Island'], hand=["Urza's Saga"]); drop(g, "Urza's Saga"); a = g.avail() == 1
    g.T = 3; isl(g, 2); g.untap_step(); MO().saga(g); b = sum(1 for p in g.bf if 'construct' in p.tags) == 1
    g.T = 4; g.untap_step(); MO().saga(g)
    return a and b and on(g, 'Sol Ring') is not None and not on(g, "Urza's Saga")
# ================================================================== round 5 (29 Nov): mana rocks, mana creatures, counters
@fx('AR-rocks')
def _():   # Sol Ring {C}{C}; Thran Dynamo {C}{C}{C}; Mind Stone {C}; Arcane Signet {U}; Manakin {C}; Silver Myr / Ornithopter of Paradise {U}
    ok = True
    for n, k, u in (('Sol Ring', 2, False), ('Thran Dynamo', 3, False), ('Mind Stone', 1, False), ('Arcane Signet', 1, True), ('Manakin', 1, False),
                    ('Silver Myr', 1, True), ('Ornithopter of Paradise', 1, True)):
        g = AG(); perm(g, n); ok &= g.avail() == k and g.can_pay('{U}') == u
    return ok
@fx('AR-dork-sick')
def _():   # a mana creature taps only once it has been under our control since the turn began
    g = AG(); perm(g, 'Silver Myr', sick=True); return g.avail() == 0
@fx('AR-basalt')
def _():   # Basalt Monolith: {C}{C}{C}, then it stays tapped (it doesn't untap in our untap step)
    g = AG(); p = perm(g, 'Basalt Monolith'); a = g.avail() == 3; g.pay('{3}'); g.untap_step(); return a and g.avail() == 0 and 'spent' in p.tags
@fx('AR-chair')
def _():   # Command Chair enters tapped; {T}: three mana of one colour - four (Arcum's mana value) while Arcum is ours
    g = AG(); p = g.enter('Command Chair'); a = p.tapped; p.tapped = False; b = g.avail() == 3 and g.can_pay('{U}{U}{U}')
    perm(g, 'Arcum Dagsson'); return a and b and g.avail() == 4
@fx('AR-chalice')
def _():   # Everflowing Chalice: multikicker {2} - kicked once with 2-3 mana, twice with 4+; taps for {C} per charge counter; none: no mana
    g = AG(); isl(g, 2); c, x = MO().cost(g, 'Everflowing Chalice'); a = x == 2
    g2 = AG(); isl(g2, 5); c2, x2 = MO().cost(g2, 'Everflowing Chalice'); g2.pay(c2, x2); p = g2.enter('Everflowing Chalice'); p.sick = False
    g3 = AG(); q = g3.enter('Everflowing Chalice'); return a and x2 == 4 and p.ctr == 2 and g2.avail() == 1 + 2 and g3.avail() == 0
@fx('AR-opal')
def _():   # Mox Opal: metalcraft - any colour only with three or more artifacts
    g = AG(); perm(g, 'Mox Opal'); a = g.avail() == 0; perm(g, 'Memnite'); perm(g, 'Ornithopter'); return a and g.avail() == 1
@fx('AR-petal')
def _():   # Lotus Petal: {T}, sacrifice: one mana of any colour - once
    g = AG(); perm(g, 'Lotus Petal'); a = g.can_pay('{U}'); g.pay('{U}'); return a and not on(g, 'Lotus Petal')
@fx('AR-convert')
def _():   # Myr Convert: {T}, pay 2 life: any colour; toxic 1: a poison counter when it connects
    g = AG(); perm(g, 'Myr Convert'); g.pay('{U}'); a = g.mylife == 38
    g2 = AG(T=7); perm(g2, 'Myr Convert'); MO().combat(g2); return a and sum(g2.poison) == 1 and sum(g2.life) == 118     # a 2/1: 2 damage and a poison counter
@fx('AR-metalworker')
def _():   # Metalworker: {T}: reveal artifact cards in hand - {C}{C} each
    g = AG(hand=['Sol Ring', 'Memnite', 'Island']); perm(g, 'Metalworker'); a = g.avail() == 4
    g2 = AG(hand=['Island']); perm(g2, 'Metalworker'); return a and g2.avail() == 0
@fx('AR-effigy')
def _():   # Machine God's Effigy: enters as a copy of a creature (an artifact), and taps for {U}
    g = AG(lib=['Island'] * 5); perm(g, 'Thought Monitor'); e = perm(g, "Machine God's Effigy")
    return 'as:Thought Monitor' in e.tags and g.is_cre_perm(e) and len(g.hand) == 4 and MO().mana_of(g, e) == ({'U'}, 1)   # the copy's ETB draws two as well
@fx('AR-mindstone-draw')
def _():   # Mind Stone: {1},{T}, sacrifice: draw a card - once six lands are out
    g = AG(lib=['Memnite']); perm(g, 'Mind Stone'); isl(g, 6); MO().sinks(g); return 'Memnite' in g.hand and not on(g, 'Mind Stone')
def AP(T=6):
    import pod as PODM
    g = AG(T=T); g.pod = PODM.Pod(g)
    for o in g.pod.opp: o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.sick_tok = 0; o.cmd_on = False; o.tax = 0; o.lands = 0; o.spent = 0
    return g
def heldA(c, pool=5, their=True, extra=(), opp_mana=0):
    g = AP(); g.hand = [c] + list(extra); g.pool_left = pool; g.pod.cur_k = 0 if their else -1; g.pod._caster = 1
    [land(g, 'Island', tapped=i >= pool) for i in range(6)]; g.cmd_zone = False; g.enter('Arcum Dagsson', sick=False)
    o = g.pod.opp[1]; o.lands = opp_mana; o.spent = 0; return g
@fx('AR-ctr-counterspell')
def _():   # Counterspell ({U}{U}): stops the removal aimed at Arcum; not with one mana open
    g = heldA('Counterspell', pool=2); a = g.pod.respond('exile', 'W', 'target') == 'all' and 'Counterspell' in g.gy
    g2 = heldA('Counterspell', pool=1); return a and g2.pod.respond('exile', 'W', 'target') is False
@fx('AR-ctr-fow')
def _():   # Force of Will: free by paying 1 life and exiling a blue card (not a key piece); else 5 mana
    g = heldA('Force of Will', pool=0, extra=['Twiddle']); a = g.pod.respond('exile', 'W', 'target') == 'all' and 'Twiddle' not in g.hand and g.mylife == 39
    g2 = heldA('Force of Will', pool=0, extra=['Simulacrum Synthesizer']); return a and g2.pod.respond('exile', 'W', 'target') is False
@fx('AR-ctr-fon')
def _():   # Force of Negation: noncreature spells; free (pitch a blue card) only on an opponent's turn
    g = heldA('Force of Negation', pool=0, extra=['Twiddle']); a = g.pod.respond('destroy', 'B', 'wipe') == 'all'
    g2 = heldA('Force of Negation', pool=0, their=False, extra=['Twiddle']); return a and g2.pod.respond('destroy', 'B', 'wipe') is False
@fx('AR-ctr-swan-offer')
def _():   # Swan Song (a Bird for them) / An Offer You Can't Refuse (two Treasures for them): counter the removal spell
    g = heldA('Swan Song', pool=1); a = g.pod.respond('destroy', 'B', 'wipe') == 'all' and g.pod.opp[1].tok == 1
    g2 = heldA("An Offer You Can't Refuse", pool=1); return a and g2.pod.respond('exile', 'W', 'target') == 'all' and g2.pod.opp[1].treasure == 2
@fx('AR-ctr-fluster')
def _():   # Flusterstorm: counter an instant or sorcery unless its controller pays {1} - cast only when the caster is tapped out
    g = heldA('Flusterstorm', pool=1, opp_mana=0); a = g.pod.respond('exile', 'W', 'target') == 'all'
    g2 = heldA('Flusterstorm', pool=1, opp_mana=3); return a and g2.pod.respond('exile', 'W', 'target') is False and 'Flusterstorm' in g2.hand
@fx('AR-ctr-threat')
def _():   # our counters also stop an opponent's key spell as it is cast (pod.counter_threat): Counterspell on Coat of Arms
    g = heldA('Counterspell', pool=2); o = g.pod.opp[0]; o.hand = ['Coat of Arms']; o.lands = 9; o.cmd_on = True; o.develop()
    return o.bf['Coat of Arms'] == 0 and 'Counterspell' in g.gy
@fx('AR-remora')
def _():   # Mystic Remora: cumulative upkeep {1} (paid 1, 2, 3 then let go); we draw when an opponent casts a noncreature spell
    g = AP(); isl(g, 4); r = perm(g, 'Mystic Remora'); g.lib = ['Memnite'] * 5
    for _ in range(3): g.untap_step(); MO().upkeep(g)
    a = r in g.bf and r.ctr == 3; g.untap_step(); MO().upkeep(g); b = r not in g.bf
    g2 = AP(); perm(g2, 'Mystic Remora'); g2.lib = ['Memnite']; g2.pod.noncre_n = [1, 0, 0]; MO().opp_end(g2, 0); c = len(g2.hand) == 1
    g2.pod.noncre_n = [0, 0, 0]; MO().opp_end(g2, 1); d = len(g2.hand) == 1
    g3 = AP(); perm(g3, 'Mystic Remora'); g3.lib = ['Memnite']; g3.pod.noncre_n = [1, 0, 0]; g3.pod.opp[0].lands = 6; MO().opp_end(g3, 0)   # 4 spare: they pay
    return a and b and c and d and not g3.hand
