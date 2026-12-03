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
    p = g.enter(n, sick=False, tags=('land',)); p.tapped = tapped; p.born = g.T - 1; return p      # a land already on the battlefield (from an earlier turn)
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
def _():   # Machine God's Effigy: enters as a copy of a creature, except it's an artifact - NOT a creature (30 Nov review) - and taps for {U}
    g = AG(lib=['Island'] * 5); perm(g, 'Thought Monitor'); e = perm(g, "Machine God's Effigy")
    return 'as:Thought Monitor' in e.tags and not g.is_cre_perm(e) and len(g.hand) == 4 and MO().mana_of(g, e) == ({'U'}, 1)   # the copy's ETB draws two as well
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
# ================================================================== round 6 (29 Nov): the engine
def arcum(g, sick=False): g.cmd_zone = False; return perm(g, 'Arcum Dagsson', sick=sick)
def ncons(g): return sum(1 for p in g.bf if 'construct' in p.tags)
@fx('AR-arcum-fetch')
def _():   # Arcum: {T}: sacrifice our artifact creature (Memnite), put a noncreature artifact from the library onto the battlefield, shuffle
    g = AG(lib=['Island', 'Simulacrum Synthesizer', 'Island']); a = arcum(g); m = perm(g, 'Memnite'); MO().engine(g)
    return a.tapped and not on(g, 'Memnite') and on(g, 'Simulacrum Synthesizer') is not None and 'Memnite' in g.gy and g.stats['arcum_act'] == 1
@fx('AR-arcum-sick')
def _():   # summoning sick Arcum ({T} ability) does nothing; Lightning Greaves (haste) lets him
    g = AG(lib=['Simulacrum Synthesizer']); arcum(g, sick=True); perm(g, 'Memnite'); MO().engine(g); a = g.stats['arcum_act'] == 0
    g2 = AG(lib=['Simulacrum Synthesizer']); arcum(g2, sick=True); perm(g2, 'Memnite'); perm(g2, 'Lightning Greaves'); MO().engine(g2); return a and g2.stats['arcum_act'] == 1
@fx('AR-arcum-noncreature-only')
def _():   # only a NONcreature artifact can be fetched; no artifact creature to sacrifice - no activation
    g = AG(lib=['Blightsteel Colossus', 'Island']); arcum(g); perm(g, 'Memnite'); MO().engine(g); a = g.stats['arcum_act'] == 0 and on(g, 'Memnite')
    g2 = AG(lib=['Simulacrum Synthesizer']); arcum(g2); perm(g2, 'Sol Ring'); MO().engine(g2); return a and g2.stats['arcum_act'] == 0
@fx('AR-fodder-order')
def _():   # fodder: a Thopter token before Memnite before a mana creature; Marvin, Blightsteel never; a Construct only for a fetch that makes one back
    g = AG(lib=['Mind Stone', 'Island']); arcum(g); m = perm(g, 'Memnite'); perm(g, 'Silver Myr'); MO().thopter(g); MO().engine(g)
    a = on(g, 'Memnite') is not None and not any(p.name == 'Thopter' for p in g.bf)
    g2 = AG(lib=['Mind Stone']); arcum(g2); perm(g2, MO().__class__.__module__ and 'Marvin, Murderous Mimic'); MO().engine(g2); b = g2.stats['arcum_act'] == 0
    g3 = AG(lib=['Thran Dynamo', 'Island']); arcum(g3); perm(g3, 'Simulacrum Synthesizer'); MO().construct(g3); MO().engine(g3)
    g4 = AG(lib=['Mind Stone', 'Island']); arcum(g4); perm(g4, 'Simulacrum Synthesizer'); MO().construct(g4); MO().engine(g4)
    return a and b and ncons(g3) == 1 and on(g3, 'Thran Dynamo') and ncons(g4) == 1 and not on(g4, 'Mind Stone')
@fx('AR-synth')
def _():   # Simulacrum Synthesizer: scry 2 on entry; another artifact with mana value 3+ entering makes a 0/0 Construct (+1/+1 per artifact); a 2-drop does not
    g = AG(lib=['Island', 'Island', 'Sol Ring']); perm(g, 'Simulacrum Synthesizer'); perm(g, 'Thran Dynamo'); a = ncons(g) == 1; perm(g, 'Mind Stone')
    c = next(p for p in g.bf if 'construct' in p.tags)
    return a and ncons(g) == 1 and MO().token_power(g, c) == MO().n_art(g) == 4
@fx('AR-marvin')
def _():   # Marvin has Arcum's activated ability (Arcum ours): two activations a turn; without Arcum, none
    g = AG(lib=['Simulacrum Synthesizer', 'Thran Dynamo', 'Island']); arcum(g); perm(g, 'Marvin, Murderous Mimic'); perm(g, 'Memnite'); perm(g, 'Ornithopter'); MO().engine(g)
    a = g.stats['arcum_act'] == 2 and g.stats['marvin_act'] == 1
    g2 = AG(lib=['Simulacrum Synthesizer']); perm(g2, 'Marvin, Murderous Mimic'); perm(g2, 'Memnite'); MO().engine(g2); return a and g2.stats['arcum_act'] == 0
@fx('AR-scorpion')
def _():   # Dross Scorpion: an artifact creature dies - untap target artifact: Marvin (activates again); else a spent Basalt Monolith
    g = AG(lib=['Mind Stone', 'Arcane Signet', 'Sol Ring', 'Island']); arcum(g); perm(g, 'Marvin, Murderous Mimic'); perm(g, 'Dross Scorpion')
    for n in ('Memnite', 'Ornithopter', 'Phyrexian Walker'): perm(g, n)
    MO().engine(g); a = g.stats['arcum_act'] == 3 and g.stats['untap_scorpion'] == 2 and g.stats['marvin_act'] == 2   # three fodder: Arcum once, Marvin twice (untapped by the Scorpion)
    g2 = AG(); b = perm(g2, 'Basalt Monolith'); b.tags.add('spent'); b.tapped = True; perm(g2, 'Dross Scorpion'); m = perm(g2, 'Memnite'); g2.sacrifice(m)
    return a and not b.tapped and 'spent' not in b.tags
@fx('AR-untaps')
def _():   # Twiddle ({U}), Mind Over Matter (discard a spare land), Tezzeret Cruel Captain 0 (and a +1/+1 counter on an artifact creature): each untaps Arcum / Marvin once
    g = AG(hand=['Twiddle']); isl(g, 1); a = arcum(g); a.tapped = True; ok1 = MO().untap_one(g) and not a.tapped and 'Twiddle' in g.gy
    g2 = AG(hand=['Island', 'Island']); isl(g2, 4); perm(g2, 'Mind Over Matter'); a2 = arcum(g2); a2.tapped = True; ok2 = MO().untap_one(g2) and not a2.tapped and len(g2.hand) == 1
    g3 = AG(); arcum(g3); m = perm(g3, 'Marvin, Murderous Mimic'); m.tapped = True; perm(g3, 'Tezzeret, Cruel Captain'); ok3 = MO().untap_one(g3) and not m.tapped and m.ctr == 1
    m.tapped = True; ok4 = not MO().untap_one(g3)                                       # its 0 once a turn
    return ok1 and ok2 and ok3 and ok4
@fx('AR-monitor-cam')
def _():   # Corridor Monitor / Sewer-veillance Cam entering untap a tapped Arcum; the Cam leaving untaps again; {3}{U}, sacrifice the Cam: draw two
    g = AG(); a = arcum(g); a.tapped = True; perm(g, 'Corridor Monitor'); ok1 = not a.tapped
    a.tapped = True; c = perm(g, 'Sewer-veillance Cam'); ok2 = not a.tapped; a.tapped = True; g.sacrifice(c); ok3 = not a.tapped
    g2 = AG(lib=['Island', 'Island', 'Memnite']); perm(g2, 'Sewer-veillance Cam'); isl(g2, 4); MO().sinks(g2)
    return ok1 and ok2 and ok3 and len(g2.hand) == 2 and not on(g2, 'Sewer-veillance Cam')
@fx('AR-voltaic')
def _():   # Voltaic Servant, our end step: untap target artifact - a tapped Marvin activates once more
    g = AG(lib=['Simulacrum Synthesizer', 'Island']); arcum(g).tapped = True; m = perm(g, 'Marvin, Murderous Mimic'); m.tapped = True; perm(g, 'Voltaic Servant'); perm(g, 'Memnite')
    MO().end_step(g); return g.stats['untap_voltaic'] == 1 and g.stats['marvin_act'] == 1 and on(g, 'Simulacrum Synthesizer')
@fx('AR-seeker')
def _():   # Tezzeret the Seeker: enters with 4; -X: Synthesizer onto the battlefield (loyalty 1); +1: untap two spent mana artifacts; -5: artifacts become 5/5
    g = AG(lib=['Island', 'Simulacrum Synthesizer']); perm(g, 'Tezzeret the Seeker'); ok1 = on(g, 'Simulacrum Synthesizer') is not None and g.tzs_loy == 1
    g.T += 1; b = perm(g, 'Basalt Monolith'); b.tags.add('spent'); b.tapped = True; MO().seeker(g); ok2 = not b.tapped and g.tzs_loy == 2
    g2 = AG(T=7, lib=['Island']); perm(g2, 'Tezzeret the Seeker'); g2.tzs_loy = 5; [perm(g2, x) for x in ('Sol Ring', 'Mind Stone', 'Arcane Signet', 'Thran Dynamo')]
    MO().combat(g2); return ok1 and ok2 and 120 - sum(g2.life) == 20 and g2.tzs_loy == 0
@fx('AR-tcc')
def _():   # Tezzeret, Cruel Captain: enters with 4; an artifact entering adds loyalty; at 7, -7: emblem - combat: three +1/+1 counters on an artifact
    g = AG(); perm(g, 'Tezzeret, Cruel Captain'); a = g.tcc_loy == 4; perm(g, 'Sol Ring'); MO().thopter(g); b = g.tcc_loy == 6
    perm(g, 'Mind Stone'); MO().construct(g); MO().upkeep(g); c = g.tcc_emblem and g.tcc_loy == 1
    con = next(p for p in g.bf if 'construct' in p.tags); MO().combat(g); return a and b and c and con.ctr == 3
@fx('AR-whir')
def _():   # Whir of Invention: {X}{U}{U}{U}, improvise (untapped idle artifacts pay generic): fetch an artifact with mana value X onto the battlefield
    g = AG(lib=['Island', 'Simulacrum Synthesizer']); isl(g, 5); perm(g, 'Lightning Greaves')
    c, x = MO().cost(g, 'Whir of Invention'); idle = len(MO().improvisers(g))
    ok = c == '{U}{U}{U}' and x == 3 - idle and idle == 1; g.hand = ['Whir of Invention']; g.pay(c, x); g.hand.remove('Whir of Invention'); MO().resolve(g, 'Whir of Invention')
    return ok and on(g, 'Simulacrum Synthesizer') is not None and on(g, 'Lightning Greaves').tapped
@fx('AR-transmute')
def _():   # Transmute Artifact: sacrifice an artifact (spent Monolith, MV 3), search an artifact: pay the difference (Synthesizer 3: free)
    g = AG(lib=['Island', 'Simulacrum Synthesizer']); b = perm(g, 'Basalt Monolith'); b.tags.add('spent'); isl(g, 2)
    pl = MO().transmute_plan(g); ok = pl and pl[1] == 'Simulacrum Synthesizer' and pl[2] == 0
    MO().resolve(g, 'Transmute Artifact'); return ok and on(g, 'Simulacrum Synthesizer') and not on(g, 'Basalt Monolith')
@fx('AR-bay')
def _():   # Repurposing Bay: {2},{T}, sacrifice another artifact: an artifact with mana value one more onto the battlefield (sorcery speed: our 2nd main)
    g = AG(lib=['Island', 'Thran Dynamo']); perm(g, 'Repurposing Bay'); b = perm(g, 'Basalt Monolith'); b.tags.add('spent'); isl(g, 2); MO().sinks(g)
    return on(g, 'Thran Dynamo') is not None and not on(g, 'Basalt Monolith')
@fx('AR-urza')
def _():   # Urza: a 0/0 Construct on entry; tap an untapped idle artifact: {U}; {5}: the top card of a shuffled library, played free
    g = AG(lib=['Island']); perm(g, 'Urza, Lord High Artificer'); ok1 = ncons(g) == 1; perm(g, 'Lightning Greaves'); MO().urza(g); ok2 = g.avail() == 1 and g.can_pay('{U}')
    g2 = AG(lib=['Thran Dynamo']); perm(g2, 'Urza, Lord High Artificer'); isl(g2, 5); MO().sinks(g2); return ok1 and ok2 and on(g2, 'Thran Dynamo') is not None and g2.stats['urza_free'] == 1
@fx('AR-sai')
def _():   # Sai: whenever we cast an artifact spell, a 1/1 flying Thopter; not for an artifact put onto the battlefield
    g = AG(); perm(g, 'Sai, Master Thopterist'); MO().resolve(g, 'Sol Ring'); a = sum(1 for p in g.bf if p.name == 'Thopter') == 1
    g.lib = ['Mind Stone']; arcum(g); perm(g, 'Memnite'); MO().engine(g); return a and sum(1 for p in g.bf if p.name == 'Thopter') <= 1
@fx('AR-mycosynth')
def _():   # Encroaching Mycosynth: nonland permanents we control are artifacts (Sai is fodder); Arcum can fetch any noncreature permanent card
    g = AG(lib=['Thopter Spy Network']); arcum(g); s = perm(g, 'Sai, Master Thopterist'); a = not MO().is_art(g, s); perm(g, 'Encroaching Mycosynth')
    b = MO().is_art(g, s) and not MO().is_art(g, land(g, 'Island')); MO().engine(g); return a and b and on(g, 'Thopter Spy Network') is not None and not on(g, 'Sai, Master Thopterist')
@fx('AR-trickbind')
def _():   # Trickbind (split second): counters Krenko's activation; he can't activate again that turn. Needs its 2 mana open
    g = AP(); g.hand = ['Trickbind']; g.pool_left = 2; k = g.pod.opp[0]; k.cmd_on = True; k.tok = 6; k.engines()
    a = k.tok == 6 and 'Trickbind' in g.gy and g.stats['stifled_K'] == 1
    g2 = AP(); g2.hand = ['Trickbind']; g2.pool_left = 1; k2 = g2.pod.opp[0]; k2.cmd_on = True; k2.tok = 6; k2.engines(); return a and k2.tok > 6
@fx('AR-greaves')
def _():   # Lightning Greaves (equip {0}, always on Arcum): haste and shroud - the pod's spot removal fails
    g = AP(); a = arcum(g, sick=True); perm(g, 'Lightning Greaves'); ok = MO().hasty(g, a) and 'shroud' in MO().kws(g, a)
    r = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return ok and r and on(g, 'Arcum Dagsson') is not None
# ================================================================== round 7 (29 Nov): payoffs and bodies
def swing(g): MO().combat(g); return 120 - sum(g.life)
@fx('AR-memorial')
def _():   # Akroma's Memorial: our creatures have flying, first strike, vigilance, trample, haste, protection from black and red
    g = AG(T=7); perm(g, "Akroma's Memorial"); c = perm(g, 'Memnite', sick=True); k = MO().kws(g, c)
    dmg = swing(g); ap = AP(); perm(ap, "Akroma's Memorial"); a = arcum(ap)
    return {'flying', 'first strike', 'vigilance', 'trample', 'haste'} <= k and dmg == 1 and not c.tapped and ap.pod.shielded(a, 'B') and not ap.pod.shielded(a, 'W')
@fx('AR-blightsteel')
def _():   # Blightsteel: trample, infect (poison), indestructible; to a graveyard from anywhere - shuffled into the library instead
    g = AG(T=8, lib=['Island']); b = perm(g, 'Blightsteel Colossus'); k = MO().kws(g, b); swing(g)
    ok = {'trample', 'infect', 'indestructible'} <= k and sorted(g.poison) == [0, 1, 10] and len(g.alive()) == 2 and g.life.count(40) == 2   # 11 poison: 10 to one, 1 to the next; no life lost
    g.sacrifice(b); return ok and 'Blightsteel Colossus' in g.lib and 'Blightsteel Colossus' not in g.gy
@fx('AR-poison-floor')
def _():   # before every player has had turn 6, infect leaves everyone at 9 poison at most
    g = AG(T=3); g.seat = 1; perm(g, 'Blightsteel Colossus'); swing(g); return max(g.poison) <= 9 and len(g.alive()) == 3
@fx('AR-whale')
def _():   # Colossal Whale attacks: exile the defending player's best creature; islandwalk is not counted (blocked like any ground creature)
    g = AP(T=7); w = perm(g, 'Colossal Whale'); k = g.pod.opp[0]; k.cmd_on = True; swing(g); return not k.cmd_on and g.stats['whale_exile'] == 1 and not MO().evasive(g, w)
@fx('AR-drawbridge')
def _():   # Crashing Drawbridge: defender (never attacks); {T}: our creatures gain haste - it taps when a fresh creature attacks with it
    g = AG(T=7); d = perm(g, 'Crashing Drawbridge'); perm(g, 'Phyrexian Walker'); perm(g, 'Memnite', sick=True); dmg = swing(g)
    return dmg == 1 and d.tapped
@fx('AR-entity')
def _():   # Crystalline Entity: flying; if cast, destroy all nonartifact creatures (ours too: Arcum, Sai; theirs: the pod's boards); not if put onto the battlefield
    g = AP(T=7); arcum(g); perm(g, 'Memnite'); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 5; g.cast_entity = True; e = perm(g, 'Crystalline Entity')
    a = not on(g, 'Arcum Dagsson') and on(g, 'Memnite') and k.tok == 0 and not k.cmd_on and 'flying' in MO().kws(g, e)
    g2 = AP(T=7); arcum(g2); g2.cast_entity = False; perm(g2, 'Crystalline Entity'); return a and on(g2, 'Arcum Dagsson') is not None
@fx('AR-specialist')
def _():   # Cybernetic Specialist: surveil 1 on entry
    g = AG(lib=['Blightsteel Colossus', 'Memnite']); perm(g, 'Cybernetic Specialist'); a = g.lib == ['Memnite'] and 'Blightsteel Colossus' in g.gy   # core.surveil bins an uncastable top card
    g2 = AG(lib=['Memnite', 'Island']); perm(g2, 'Cybernetic Specialist'); return a and g2.lib[0] == 'Memnite'
@fx('AR-sculptor')
def _():   # Etherium Sculptor: artifact spells cost {1} less (not other spells, not below their coloured pips)
    g = AG(); perm(g, 'Etherium Sculptor'); a = MO().cost(g, 'Thran Dynamo') == ('{4}', -1); b = MO().cost(g, 'Twiddle')[1] == 0
    return a and b and MO().cost(g, 'Memnite')[1] == 0
@fx('AR-affinity')
def _():   # Thought Monitor / Panther Robot: affinity for artifacts; Metalwork Colossus: X less = total mana value of our noncreature artifacts
    g = AG(); [perm(g, x) for x in ('Sol Ring', 'Thran Dynamo', 'Memnite')]
    a = MO().cost(g, 'Thought Monitor')[1] == -3 and MO().cost(g, 'Panther Robot')[1] == -3 and MO().cost(g, 'Metalwork Colossus')[1] == -5
    return a
@fx('AR-thought-monitor')
def _():   # Thought Monitor: flying, draw two on entry
    g = AG(lib=['Island', 'Island']); t = perm(g, 'Thought Monitor'); return len(g.hand) == 2 and 'flying' in MO().kws(g, t)
@fx('AR-colossus-back')
def _():   # Metalwork Colossus: sacrifice two artifacts (spare tokens / 0-drops): from the graveyard back to hand
    g = AG(); g.gy = ['Metalwork Colossus']; MO().thopter(g, 2); MO().colossus_back(g); return 'Metalwork Colossus' in g.hand and not any(p.name == 'Thopter' for p in g.bf)
@fx('AR-mastermind')
def _():   # Faerie Mastermind: flying; an opponent draws their second card in a turn - we draw
    g = AP(); f = perm(g, 'Faerie Mastermind'); g.lib = ['Island']; o = g.pod.opp[2]; o.lib = ['Island'] * 3; o.draw(1); o.draw(1); MO().opp_end(g, 2)
    a = len(g.hand) == 1; g2 = AP(); perm(g2, 'Faerie Mastermind'); g2.lib = ['Island']; o2 = g2.pod.opp[2]; o2.lib = ['Island'] * 3; o2.draw(1); MO().opp_end(g2, 2)
    return a and not g2.hand and 'flying' in MO().kws(g, f)
@fx('AR-statue')
def _():   # God-Pharaoh's Statue: our end step - each opponent loses 1; their spells cost {2} more (answers and threats)
    import threats
    g = AP(); perm(g, "God-Pharaoh's Statue"); MO().end_step(g); a = g.life == [39, 39, 39]
    return a and g.pod.tax('Swords to Plowshares') == 2 and threats.statue_tax(g) == 2 and g.pod.opp[0].cmd_cost() == card(g.pod.opp[0].CMD)['mv'] + 2
@fx('AR-hangarback')
def _():   # Hangarback Walker: X counters (paid {X}{X}); {1},{T}: another counter; dies - a 1/1 flying Thopter per counter (from any cause)
    g = AG(); isl(g, 4); c, x = MO().cost(g, 'Hangarback Walker'); g.pay(c, x); h = perm(g, 'Hangarback Walker'); a = h.ctr == 2
    isl(g, 1); MO().sinks(g); b = h.ctr == 3; g.leave(h); return a and b and sum(1 for p in g.bf if p.name == 'Thopter') == 3
@fx('AR-submersible')
def _():   # Invasion Submersible: on entry, their best threat to its owner's hand; exhaust - waterbend {3} (idle artifacts help): an artifact creature with three +1/+1 counters, once
    g = AP(); k = g.pod.opp[0]; k.cmd_on = True; s_ = perm(g, 'Invasion Submersible'); a = not k.cmd_on
    isl(g, 3); MO().sinks(g); b = g.is_cre_perm(s_) and s_.ctr == 3; MO().sinks(g); return a and b and s_.ctr == 3
@fx('AR-liberator')
def _():   # Liberator: flying; a spell with more mana spent than its power - a +1/+1 counter
    g = AG(); l = perm(g, "Liberator, Urza's Battlethopter"); MO().resolve(g, 'Thran Dynamo'); a = l.ctr == 1; MO().resolve(g, 'Memnite')
    return a and l.ctr == 1 and 'flying' in MO().kws(g, l)
@fx('AR-battlesphere')
def _():   # Myr Battlesphere: four 1/1 Myr on entry; attacking, tap X untapped Myr: +X/+0 and X damage to the player
    g = AG(T=7); b = perm(g, 'Myr Battlesphere'); a = sum(1 for p in g.bf if 'myr' in p.tags) == 4
    for p in g.bf: p.sick = False
    dmg = swing(g); return a and dmg == (4 + 4) + 4
@fx('AR-nettlecyst')
def _():   # Nettlecyst: living weapon - a 0/0 Germ, +1/+1 per artifact and enchantment we control; equip {2} onto our best evasive creature once the Germ is gone
    g = AG(T=7); n = perm(g, 'Nettlecyst'); germ = g.cyst; [perm(g, x) for x in ('Sol Ring', 'Mind Stone')]
    a = germ is not None and MO().token_power(g, germ) == 4       # Nettlecyst, the Germ itself, Sol Ring, Mind Stone
    g.sacrifice(germ); o = perm(g, 'Ornithopter'); isl(g, 2); dmg = swing(g); return a and g.cyst is o and dmg == 0 + 4 + 0
@fx('AR-nexus')
def _():   # Nexus of Becoming, beginning of combat: draw, exile an artifact / creature card from hand - a 3/3 Golem token copy (its ETB fires, it is an artifact)
    g = AG(T=7, lib=['Island'], hand=['Myr Battlesphere']); perm(g, 'Nexus of Becoming'); MO().nexus(g)
    t = next((p for p in g.bf if 'as:Myr Battlesphere' in p.tags), None)
    return t is not None and t.p == 3 and sum(1 for p in g.bf if 'myr' in p.tags) == 4 and 'Island' in g.hand and MO().is_art(g, t)
@fx('AR-padeem')
def _():   # Padeem: our artifacts have hexproof (the pod's artifact removal fails); upkeep: draw if we control the greatest-mana-value artifact
    g = AP(); perm(g, 'Padeem, Consul of Innovation'); perm(g, 'Simulacrum Synthesizer'); r = g.pod.kill_noncreature(2, 'Vindicate', 'WB')
    g.lib = ['Island']; MO().upkeep(g); return r and on(g, 'Simulacrum Synthesizer') is not None and g.hand == ['Island']
@fx('AR-metamorph-steel')
def _():   # Phyrexian Metamorph copies our best artifact or creature (Battlesphere: four more Myr); Sculpting Steel copies an artifact (a second Synthesizer: two Constructs per trigger)
    g = AG(); perm(g, 'Myr Battlesphere'); m = perm(g, 'Phyrexian Metamorph'); a = 'as:Myr Battlesphere' in m.tags and sum(1 for p in g.bf if 'myr' in p.tags) == 8
    g2 = AG(); perm(g2, 'Simulacrum Synthesizer'); st = perm(g2, 'Sculpting Steel'); b = 'as:Simulacrum Synthesizer' in st.tags and ncons(g2) == 1
    perm(g2, 'Thran Dynamo'); return a and b and ncons(g2) == 3
@fx('AR-portal')
def _():   # Portal to Phyrexia: each opponent sacrifices three creatures (once); our upkeep - a creature card from our graveyard onto the battlefield
    g = AP(); k = g.pod.opp[0]; k.tok = 5; perm(g, 'Portal to Phyrexia'); a = k.tok == 2 and g.stats['our_edict'] == 1
    g.gy = ['Thought Monitor']; g.lib = ['Island'] * 3; MO().upkeep(g); return a and on(g, 'Thought Monitor') is not None
@fx('AR-sphere')
def _():   # Shield Sphere: defender (never attacks); each block - a -0/-1 counter (toughness 6, 5, ...)
    g = AG(T=7); s_ = perm(g, 'Shield Sphere'); dmg = swing(g); MO().on_block(g, s_); return dmg == 0 and s_.t == 5
@fx('AR-spellskite')
def _():   # Spellskite: {U/P} - the pod's spot removal at Arcum is redirected to it (it dies); paid {U} if open, else 2 life
    g = AP(); a = arcum(g); sk = perm(g, 'Spellskite'); g.pool_left = 0; r = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W')
    return r and on(g, 'Arcum Dagsson') is not None and not on(g, 'Spellskite') and g.mylife == 38
@fx('AR-spy-network')
def _():   # Thopter Spy Network: upkeep with an artifact - a 1/1 flying Thopter; our artifact creatures connect - draw a card
    g = AG(T=7, lib=['Island']); perm(g, 'Thopter Spy Network'); perm(g, 'Sol Ring'); MO().upkeep(g); a = sum(1 for p in g.bf if p.name == 'Thopter') == 1
    perm(g, 'Memnite'); swing(g); g2 = AG(); perm(g2, 'Thopter Spy Network'); MO().upkeep(g2)
    return a and g.hand == ['Island'] and not any(p.name == 'Thopter' for p in g2.bf)
@fx('AR-whirler')
def _():   # Whirler Rogue: two 1/1 flying Thopters on entry; tap two idle artifacts - a ground creature can't be blocked
    g = AP(T=7); perm(g, 'Whirler Rogue'); a = sum(1 for p in g.bf if p.name == 'Thopter') == 2
    for p in g.bf: p.sick = False
    k = g.pod.opp[0]; k.tok = 10; [perm(g, x) for x in ('Lightning Greaves', 'Repurposing Bay')]; dmg = swing(g); return a and dmg == 2 + 2 and g.stats['whirler'] == 1
@fx('AR-bodies')
def _():   # Memnite 1/1, Phyrexian Walker 0/3 (no attack: 0 power), Ornithopter 0/2 flying, Tomb Trawler 0/4, Barkform Harvester 2/3 changeling reach: bodies and fodder
    g = AG(T=7); [perm(g, x) for x in ('Memnite', 'Phyrexian Walker', 'Ornithopter', 'Tomb Trawler', 'Barkform Harvester')]
    k = {p.name: MO().kws(g, p) for p in g.bf}; dmg = swing(g)
    return dmg == 1 + 2 and 'flying' in k['Ornithopter'] and 'reach' in k['Barkform Harvester'] and all(MO().art_cre(g, p) for p in g.bf)

# ================================================================== round 9 (29 Nov): Swiftfoot Boots (owned) for the gate
@fx('AR-boots')
def _():   # Swiftfoot Boots: equip {1} onto Arcum (our main phase); then hexproof and haste - the pod's spot removal fails, he activates at once
    g = AP(); a = arcum(g, sick=True); perm(g, 'Swiftfoot Boots'); ok0 = not MO().hasty(g, a); isl(g, 1); MO().equip_boots(g)
    ok = MO().hasty(g, a) and 'hexproof' in MO().kws(g, a) and g.avail() == 0
    r = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return ok0 and ok and r and on(g, 'Arcum Dagsson') is not None
@fx('AR-boots-unequipped')
def _():   # no mana for the equip: Boots on the battlefield but not on Arcum - no protection
    g = AP(); a = arcum(g); perm(g, 'Swiftfoot Boots'); MO().equip_boots(g)
    r = g.pod.kill_creature(1, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return r and on(g, 'Arcum Dagsson') is None
# ================================================================== round 3 of the second ten (29 Nov): Raise the Palisade (owned) - a Krenko answer
@fx('AR-palisade')
def _():   # naming Construct: their tokens vanish, creature cards and Krenko to hand; our Constructs stay, our other creatures go to hand (tokens vanish)
    g = AP(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 12; k.bf['Goblin King'] = 1
    arcum(g); perm(g, 'Thought Monitor'); MO().construct(g); MO().thopter(g); perm(g, 'Silver Myr')
    MO().resolve(g, 'Raise the Palisade')
    ours = {p.name for p in g.bf}
    return (k.tok == 0 and not k.cmd_on and k.bf['Goblin King'] == 0 and 'Goblin King' in k.hand and 'Thought Monitor' in ours and 'Construct' in ours
            and 'Thopter' not in ours and 'Silver Myr' in g.hand and g.cmd_zone and 'Raise the Palisade' in g.gy)
@fx('AR-palisade-when')
def _():   # cast only once an opponent has gone wide (7+ creatures)
    g = AP(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 4; a = MO().priority(g, 'Raise the Palisade') is None
    k.tok = 8; return a and MO().priority(g, 'Raise the Palisade') == 75
# ================================================================== third twenty (29 Nov): EDHREC / Spellbook candidates
@fx('AR-fierce')
def _():   # Fierce Guardianship: free while Arcum is ours (counter target noncreature spell); with Arcum gone, its 3 mana
    g = heldA('Fierce Guardianship', pool=0); a = g.pod.respond('destroy', 'B', 'wipe') == 'all'
    g2 = heldA('Fierce Guardianship', pool=0); g2.leave(on(g2, 'Arcum Dagsson')); return a and g2.pod.respond('destroy', 'B', 'wipe') is False
@fx('AR-dynamo-marvin')
def _():   # The Peregrine Dynamo ({1},{T}, haste): copies Marvin's activation of Arcum's ability - a second sacrifice and fetch
    g = AG(lib=['Simulacrum Synthesizer', 'Thran Dynamo', 'Island']); arcum(g).tapped = True; perm(g, 'Marvin, Murderous Mimic'); perm(g, 'The Peregrine Dynamo', sick=True)
    perm(g, 'Memnite'); perm(g, 'Ornithopter'); isl(g, 1); MO().engine(g)
    return g.stats['dynamo_copy'] == 1 and on(g, 'Simulacrum Synthesizer') and on(g, 'Thran Dynamo') and not on(g, 'Memnite') and not on(g, 'Ornithopter')
@fx('AR-dynamo-combo')
def _():   # Spellbook: Tezzeret the Seeker + The Peregrine Dynamo + Sol Ring = infinite mana; with Urza (his {5} plays the library) it kills - from turn 6 only
    import combo2
    g = AG(T=7, lib=['Island'] * 5); g.seat = 4
    for n in ('Tezzeret the Seeker', 'The Peregrine Dynamo', 'Sol Ring', 'Urza, Lord High Artificer'): perm(g, n)
    ok = combo2.go(g) and g.dead()
    g2 = AG(T=4, lib=['Island'] * 5)
    for n in ('Tezzeret the Seeker', 'The Peregrine Dynamo', 'Sol Ring', 'Urza, Lord High Artificer'): perm(g2, n)
    g3 = AG(T=7, lib=['Island'] * 5)
    for n in ('Tezzeret the Seeker', 'The Peregrine Dynamo', 'Sol Ring'): perm(g3, n)                 # no mana sink: not a kill
    return ok and not combo2.go(g2) and not g2.dead() and not combo2.go(g3) and not g3.dead()
@fx('AR-fabricate')
def _():   # Fabricate, first mode: an artifact card to hand (the Synthesizer first); the counters mode is never chosen
    g = AG(lib=['Island', 'Memnite', 'Simulacrum Synthesizer']); MO().resolve(g, 'Fabricate'); return 'Simulacrum Synthesizer' in g.hand and 'Fabricate' in g.gy
@fx('AR-chrome-diamond')
def _():   # Chrome Mox imprints a nonartifact nonland card (no card: it stays, no mana); Mox Diamond discards a land (none: to the graveyard)
    g = AG(hand=['Counterspell']); m = g.enter('Chrome Mox'); m.sick = False; a = 'Counterspell' not in g.hand and g.avail() >= 1
    g2 = AG(hand=['Memnite']); m2 = g2.enter('Chrome Mox'); m2.sick = False; b = on(g2, 'Chrome Mox') is not None and g2.avail() == 0
    g3 = AG(hand=['Island', 'Island']); isl(g3, 1); g3.enter('Mox Diamond'); c = on(g3, 'Mox Diamond') and len(g3.hand) == 1
    g4 = AG(hand=['Memnite']); g4.enter('Mox Diamond'); return a and b and c and not on(g4, 'Mox Diamond')
@fx('AR-buried-ruin')
def _():   # Buried Ruin: taps for {C}; {2},{T}, sacrifice: an artifact card from our graveyard to hand (a payoff first); without {2} spare it stays
    g = AG(lib=['Island'] * 3); land(g, 'Buried Ruin'); g.gy = ['Memnite', 'Simulacrum Synthesizer']; a = ('C' in g.land_colours('Buried Ruin'))
    MO().sinks(g); b = g.on('Buried Ruin') and 'Simulacrum Synthesizer' in g.gy          # no other mana: nothing happens
    isl(g, 2); MO().sinks(g); return a and b and not g.on('Buried Ruin') and 'Simulacrum Synthesizer' in g.hand and 'Memnite' in g.gy
@fx('AR-manland-sick')
def _():   # a manland played this turn is not animated to attack (summoning sick): no poison; one from an earlier turn attacks: 1 poison
    g = AG(T=5); m = land(g, 'Inkmoth Nexus'); m.born = 5; isl(g, 2); g.life = [40, 40, 40]; MO().combat(g); a = sum(g.poison) == 0
    g2 = AG(T=5); m2 = land(g2, 'Inkmoth Nexus'); isl(g2, 2); g2.life = [40, 40, 40]; MO().combat(g2); return a and sum(g2.poison) == 1
@fx('AR-tezzeret-five-sick')
def _():   # Tezzeret the Seeker -5: artifacts become 5/5 - one that entered this turn is summoning sick and does not attack
    g = AG(T=7); g.life = [40, 40, 40]; perm(g, 'Tezzeret the Seeker'); g.tzs_loy = 6
    olds = [perm(g, n) for n in ('Sol Ring', 'Mind Stone', 'Thran Dynamo')]
    for p in olds: p.born = 6; p.sick = False
    new = perm(g, 'Basalt Monolith', sick=True); MO().combat(g)
    return g.stats['tzs_five'] == 1 and not new.tapped and all(p.tapped for p in olds)
@fx('AR-zero-toughness-dies')
def _():   # state-based action: Hangarback Walker / Walking Ballista put onto the battlefield with X = 0 die at once (no Thopters); cast with X they live
    g = AG(T=6); g.enter('Hangarback Walker'); a = not g.on('Hangarback Walker') and g.stats['sba_zero_toughness'] == 1
    g.enter('Walking Ballista', ctr=2); return a and g.on('Walking Ballista')
@fx('AR-ballista')
def _():   # Walking Ballista: {X}{X} - cast for the largest X spare mana allows (enters with X counters); a 0-counter Ballista dies;
           # held in hand while a Spellbook mana line is close (combo2's mana sink: infinite mana + Ballista = a kill)
    g = AG(T=6); isl(g, 6); g.hand = ['Walking Ballista']; base, extra = MO().cost(g, 'Walking Ballista'); a = extra == 6 and g.ball_X == 3
    p = g.enter('Walking Ballista'); b = g.on('Walking Ballista') and p.ctr == 3
    import combo2; o = combo2.near; combo2.near = lambda g_: True; h = MO().priority(g, 'Walking Ballista') is None; combo2.near = o
    g2 = AG(T=8); g2.life = [3, 40, 40]; isl(g2, 4); q = g2.enter('Walking Ballista', ctr=1); MO().sinks(g2)        # {4}: +1 counter (2), then 2 damage... not enough for 3
    c = q.ctr == 2 and g2.life[0] == 3
    g3 = AG(T=8); g3.life = [2, 40, 40]; q3 = g3.enter('Walking Ballista', ctr=3); MO().sinks(g3)                      # 3 counters: the opponent at 2 dies, one counter stays
    return a and b and h and c and g3.life[0] == 0 and q3.ctr == 1
@fx('AR-rapid-hybridization')
def _():   # Rapid Hybridization: destroy target creature (no regeneration); its controller gets a 3/3 - on their best creature threat at instant speed,
           # and in the window of She-Ra's activation combo it destroys a creature piece
    import cert_fixtures_pod as P
    g2, sh = P.SH(T=7, arcum=True); sh.cmd_on = True; sh.cmd_sick = False
    for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'): sh.bf[n] = 1
    g2.hand = ['Rapid Hybridization']; g2.pool_left = 1; g2.mylife = 40; sh.engines()
    a = g2.mylife > 0 and g2.stats['combo_piece_answered'] == 1 and sh.tok == 1
    g = AG(T=6); import pod; g.pod = pod.Pod(g); o = g.pod.opp[1]; o.cmd_on = True
    return a and g.pod.answer('Rapid Hybridization') and not o.cmd_on and o.tok == 1

@fx('AR-greaves-shroud-our-untaps')
def _():   # Lightning Greaves gives Arcum SHROUD: our own Twiddle / Tezzeret / Corridor Monitor can't target him; a tapped Marvin can still be untapped
    g = AG(hand=['Twiddle']); isl(g, 2); a = arcum(g); perm(g, 'Lightning Greaves'); a.tapped = True
    ok1 = MO().untap_one(g) is False and a.tapped and 'Twiddle' in g.hand
    m = perm(g, 'Marvin, Murderous Mimic'); m.tapped = True; ok2 = MO().untap_one(g) and not m.tapped and a.tapped
    h = AG(hand=['Twiddle']); isl(h, 2); b = arcum(h); perm(h, 'Swiftfoot Boots'); h.boots_att = b; b.tapped = True; ok3 = MO().untap_one(h) and not b.tapped   # hexproof: only opponents
    return ok1 and ok2 and ok3

@fx('AR-greaves-moves-off-when-booted')
def _():   # Boots on Arcum and another creature out: Greaves moves to that creature, so Twiddle can untap Arcum again
    g = AG(hand=['Twiddle']); isl(g, 2); a = arcum(g); perm(g, 'Lightning Greaves'); perm(g, 'Swiftfoot Boots'); g.boots_att = a; perm(g, 'Thought Monitor'); a.tapped = True
    k = MO().kws(g, a); return 'hexproof' in k and 'shroud' not in k and MO().untap_one(g) and not a.tapped
@fx('AR-elixir')
def _():   # Thousand-Year Elixir: a summoning-sick Arcum can activate at once (not attack); {1},{T}: untap target creature - a second activation
    g = AG(); isl(g, 2); a = arcum(g, sick=True) if 'sick' in arcum.__code__.co_varnames else arcum(g); a.sick = True; perm(g, 'Thousand-Year Elixir')
    ok1 = MO().act_hasty(g, a) and not MO().hasty(g, a)
    a.tapped = True; ok2 = MO().untap_one(g) and not a.tapped and g.stats.get('untap_elixir', 0) == 1
    return ok1 and ok2

@fx('C2-edhrec-registered')
def _():   # EDHREC combo lines are in the combo registry; Galvanizer + Clock + Silver Myr is live only with two more Myr AND another mana Myr (Myr Convert), Urza as the sink
    import combo2
    g = AG(); isl(g, 3); arcum(g)
    for n in ('Myr Galvanizer', 'Clock of Omens', 'Silver Myr', 'Urza, Lord High Artificer'): perm(g, n)
    g.c2_lines = None; del g.c2_lines; g.lib = ['Island'] * 5 + ['Myr Galvanizer', 'Clock of Omens', 'Silver Myr']
    v = next((v for v in combo2.lines_for(g) if set(v['cards']) == {'Myr Galvanizer', 'Clock of Omens', 'Silver Myr'}), None)
    if v is None: return False
    a = combo2.prereq_ok(g, v)                                            # no extra Myr: not live
    for _ in range(2): g.enter('Myr', token=True, sick=False, p=1, t=1, tags=('creature', 'artifact', 'myr'))
    b = combo2.prereq_ok(g, v)                                            # two token Myr but no other mana Myr: still not live
    perm(g, 'Myr Convert'); c = combo2.prereq_ok(g, v) and combo2.payoff(g, v) == 'direct'
    return not a and not b and c

@fx('AR-sink-land')
def _():   # Sink into Stupor // Soporific Springs: played as a land - untapped for 3 life (turn 2+, 11+ life), taps for {U}
    g = AG(T=4); p = land(g, 'Sink into Stupor'); un = g.enters_tapped('Sink into Stupor') is False
    g.mylife = 8; t = g.enters_tapped('Sink into Stupor') is True
    return un and t and g.is_land('Sink into Stupor') and g.can_pay('{U}')
