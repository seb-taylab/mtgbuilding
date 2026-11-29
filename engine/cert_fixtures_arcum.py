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
