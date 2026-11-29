"""Arcum Dagsson certification ledger - one ruling per Oracle clause, the code that runs it, the fixtures that prove it.
Started 29 Nov 2026 (0/90 cards). Run: python3 cert_ledger_arcum.py -> ../cert/ledger_arcum_v54.json
Policy: no model limits (no owner decision for Arcum - the strict default): every clause is HANDLED, or INAPPLICABLE with a written
reason and the condition that reopens it. A card is certified only if it is in here and every fixture passes; the deck only at 100/100."""
import json, os, sys
import core, cert
from core import card
DECK = '../decks/arcum_v54'
INH = ['INH-landdrop', 'INH-sick', 'INH-pool-empties']
def H(where, fx, note=''): return {'status': 'HANDLED', 'where': where, 'fixtures': fx, 'note': note}
def IN(note): return {'status': 'INAPPLICABLE', 'note': note}
L = {}
def C(name, cls, roles, pilot, ufx, inherent=None, inter=None):
    want = cert.clauses(card(name)['text'])
    assert len(want) == len(cls), (name, len(want), len(cls), want)
    e = {'oracle_hash': cert.ohash(name), 'clauses': [dict(text=t, **c) for t, c in zip(want, cls)],
         'usage': {'roles': roles, 'pilot': pilot, 'fixtures': list(ufx)}, 'interactions': inter or [], 'adjudicator': 'Claude (same author as the engine - not independent)'}
    if inherent: e['inherent'] = inherent
    L[name] = e
LAND = ['mana', 'land drop']
PILOT = 'base.land_drops: untapped lands first; one a turn'
TAP_C = H('core.sources: {C}', ['AR-colourless-lands'])
TAP_U = H('core.sources: {U}', ['AR-blue-lands'])
# ================================================================== round 4 (29 Nov): the lands
C('Island', [], LAND, PILOT, ['AR-island'], inherent={'note': 'basic Island: {T}: Add {U}', 'fixtures': ['AR-island'] + INH})
C('Ancient Tomb', [H('core.sources / pain: {C}{C}, 2 damage to us', ['AR-tomb'])], LAND, PILOT, ['AR-tomb'])
C('City of Traitors', [H('core.play_land: sacrificed when we play another land', ['AR-traitors']), H('core.sources: {C}{C}', ['AR-traitors'])], LAND, PILOT, ['AR-traitors'])
C('Crystal Vein', [TAP_C, IN('{T}, sacrifice: {C}{C} - the pilot never sacrifices it (legal; understates one burst of mana) - reopen if a one-turn mana burst is modelled')], LAND, PILOT, ['AR-colourless-lands'])
C('Seat of the Synod', [TAP_U], LAND + ['artifact count'], PILOT, ['AR-blue-lands'], inherent={'note': 'Artifact Land: counts as an artifact (Constructs, metalcraft, affinity)', 'fixtures': ['AR-blue-lands']})
C('Otawara, Soaring City', [TAP_U, IN('channel bounce: the pilot always plays it as a land (legal; understates it) - reopen if channel is modelled')], LAND, PILOT, ['AR-blue-lands'])
C("Minamo, School at Water's Edge", [TAP_U, H('sim_arcum.untap_one: {U},{T}: untap a tapped Arcum or Marvin (both legendary) for another activation', ['AR-minamo'])], LAND + ['untap'], PILOT + '; Minamo spent on an untap when the engine has fodder and a fetch', ['AR-minamo'])
C('Cavern of Souls', [H("sim_arcum.CAVERN_TYPE: always names Construct (the deck's main creature type)", ['AR-cavern']), H('core.land_colours: {C}', ['AR-cavern']),
   H('core.land_colours / base.countered: any colour for a Construct creature spell, and the pod cannot counter it', ['AR-cavern', 'AR-cavern-uncounterable'])], LAND, PILOT, ['AR-cavern'])
C('Gemstone Caverns', [H('core.Game: in the opening hand of seat 2-4: starts on the battlefield with a luck counter, one card exiled from hand', ['AR-gemstone-opening']),
   H('core.land_colours: {C}; with the luck counter any colour', ['AR-gemstone'])], LAND, 'core.Game start; base.land_drops otherwise', ['AR-gemstone-opening'])
C('Hall of the Bandit Lord', [H('core.enters_tapped', ['AR-hall-tapped']), H('core.pain: 3 life per {C}; sim_arcum.hall_arcum: Arcum is cast with its mana and gains haste (activates at once)', ['AR-hall-tapped', 'AR-hall-haste', 'AR-hall-no-haste-without'])],
  LAND + ['haste'], PILOT + '; sim_arcum.hall_arcum casts Arcum through it when it is untapped and we have more than 3 life', ['AR-hall-haste'])
C('Saprazzan Skerry', [H('sim_arcum.on_land: enters tapped with two depletion counters', ['AR-skerry']), H('sim_arcum.skerry: {T}, remove a counter: {U}{U} this turn; sacrificed with none left', ['AR-skerry'])],
  LAND, PILOT + '; tapped for {U}{U} at the start of each main phase 1', ['AR-skerry'])
C('The Mycosynth Gardens', [H('core.sources: {C}', ['AR-gardens']), H('core.land_colours: {1},{T}: one mana of any colour nets no extra mana - played as {C} (mono-blue: rarely matters; understates a colour fix)', ['AR-gardens']),
   IN('{X},{T}: become a copy of an artifact - never used (legal; understates it) - reopen if land-copy lines are modelled')], LAND, PILOT, ['AR-gardens'])
C('Academy Ruins', [TAP_C, H('sim_arcum.end_step: {1}{U},{T}: Synthesizer / Memorial / Portal / Marvin / Dynamo / Nettlecyst from our graveyard to the top of the library', ['AR-ruins'])], LAND + ['recursion'], PILOT + '; recursion at our end step with spare mana', ['AR-ruins'])
C("Inventors' Fair", [H('sim_arcum.upkeep: 3+ artifacts - gain 1 life', ['AR-fair']), TAP_C, H('sim_arcum.sinks: {4},{T}, sacrifice, 3+ artifacts: Synthesizer / Memorial / Blightsteel to hand', ['AR-fair'])], LAND + ['tutor'], PILOT + '; tutor with spare mana after combat', ['AR-fair'])
C('Inkmoth Nexus', [TAP_C, H('sim_arcum.combat (MANLAND): {1}: a 1/1 flying infect artifact creature until end of turn - attacks; its damage is poison', ['AR-manlands'])], LAND + ['infect attacker'], 'sim_arcum.combat: animated with spare mana before attacks', ['AR-manlands'])
C('Blinkmoth Nexus', [TAP_C, H('sim_arcum.combat (MANLAND): {1}: a 1/1 flying artifact creature until end of turn - attacks', ['AR-manlands']),
   IN('{1},{T}: target Blinkmoth +1/+1 - never used (it would tap a Nexus that could attack) - reopen if two Blinkmoths are played')], LAND, 'sim_arcum.combat: animated with spare mana', ['AR-manlands'])
C("Mishra's Factory", [TAP_C, H('sim_arcum.combat (MANLAND): {1}: a 2/2 artifact creature until end of turn - attacks', ['AR-manlands']),
   IN('{T}: target Assembly-Worker +1/+1 - never used (it attacks instead) - reopen if blocking with it is modelled')], LAND, 'sim_arcum.combat: animated with spare mana', ['AR-manlands'])
C("Urza's Saga", [H('core.land_colours: chapter I - {T}: {C}', ['AR-saga']), H('sim_arcum.saga: chapter II from the next turn - {2},{T}: a 0/0 Construct (+1/+1 per artifact)', ['AR-saga']),
   H('sim_arcum.saga: chapter III - an artifact with mana cost {0}/{1} onto the battlefield (Sol Ring first while lands are short), the Saga sacrificed', ['AR-saga'])], LAND + ['Constructs', 'tutor'], PILOT, ['AR-saga'])

# ================================================================== round 5 (29 Nov): mana rocks, mana creatures, counters, Remora
RAMP = ['ramp', 'artifact count']; RP = 'base.priority: ramp first (90 - mana value)'
BODY0 = lambda fx: {'note': 'artifact creature body: summoning sick, attacks with its power, Arcum / Marvin fodder', 'fixtures': fx + ['AR-dork-sick']}
C('Sol Ring', [H('core.sources: {C}{C}', ['AR-rocks'])], RAMP, RP, ['AR-rocks'])
C('Thran Dynamo', [H('core.sources: {C}{C}{C}', ['AR-rocks'])], RAMP, RP, ['AR-rocks'])
C('Arcane Signet', [H("core.producer: one mana of the commander's identity ({U})", ['AR-rocks'])], RAMP, RP, ['AR-rocks'])
C('Mind Stone', [H('core.sources: {C}', ['AR-rocks']), H('sim_arcum.sinks: {1},{T}, sacrifice: draw - once six lands are out', ['AR-mindstone-draw'])], RAMP + ['card draw'], RP, ['AR-rocks', 'AR-mindstone-draw'])
C('Basalt Monolith', [H("core.pay: stays tapped once used ('spent'); untapped only by Dross Scorpion / Corridor Monitor", ['AR-basalt']), H('core.sources: {C}{C}{C}', ['AR-basalt']),
   IN('{3}: untap - never paid (three in, three out: no gain alone) - reopen if a mana sink needs the untap')], RAMP, RP, ['AR-basalt'])
C('Command Chair', [H('sim_arcum.etb: enters tapped', ['AR-chair']), H('core.producer: three mana of one colour (several pips from one source)', ['AR-chair']),
   H("sim_arcum.mana_of: X = Arcum's mana value (4) while he is ours", ['AR-chair'])], RAMP, RP, ['AR-chair'])
C('Everflowing Chalice', [H('sim_arcum.cost: multikicker {2} - once with 2-3 spare mana, twice with 4+', ['AR-chalice']), H('sim_arcum.etb: that many charge counters', ['AR-chalice']),
   H('sim_arcum.mana_of: {C} per charge counter (none: no mana)', ['AR-chalice'])], RAMP, 'sim_arcum.priority 70 with 2+ mana; never fetched into play with no counters (Saga skips it)', ['AR-chalice'])
C('Mox Opal', [H('core.sources: metalcraft - any colour only with three or more artifacts', ['AR-opal'])], RAMP, RP, ['AR-opal'])
C('Lotus Petal', [H('core.pay: {T}, sacrifice: one mana of any colour, once', ['AR-petal'])], RAMP, RP, ['AR-petal'])
C("Machine God's Effigy", [H('sim_arcum.on_enter: a copy of our best non-legendary creature (Battlesphere, Thought Monitor, ...), an artifact; its ETB fires', ['AR-effigy']),
   H('sim_arcum.mana_of: {T}: {U}', ['AR-effigy'])], RAMP + ['copy'], RP, ['AR-effigy'])
C('Manakin', [H('core.sources: {C} once not summoning sick', ['AR-rocks', 'AR-dork-sick'])], RAMP + ['fodder'], RP + '; sacrificed to Arcum once mana is plentiful', ['AR-rocks'], inherent=BODY0(['AR-rocks']))
C('Silver Myr', [H('core.sources: {U} once not summoning sick', ['AR-rocks', 'AR-dork-sick'])], RAMP + ['fodder'], RP, ['AR-rocks'], inherent=BODY0(['AR-rocks']))
C('Ornithopter of Paradise', [H('sim_arcum.kws / base.evasive: flying', ['AR-rocks']), H('core.sources: any colour ({U}) once not summoning sick', ['AR-rocks', 'AR-dork-sick'])], RAMP + ['fodder'], RP, ['AR-rocks'], inherent=BODY0(['AR-rocks']))
C('Myr Convert', [H('sim_arcum.combat: toxic 1 - a poison counter when it connects, besides its damage', ['AR-convert']), H('core.sources / pain: {T}, pay 2 life: any colour', ['AR-convert'])], RAMP + ['fodder'], RP, ['AR-convert'], inherent=BODY0(['AR-convert']))
C('Metalworker', [H('sim_arcum.mana_of: {C}{C} per artifact card in hand', ['AR-metalworker'])], RAMP + ['fodder'], RP, ['AR-metalworker'], inherent=BODY0(['AR-metalworker']))
HELD = ['protection', 'interaction']; HP = 'held in hand: pod.respond casts it when the pod aims removal or a wipe at our board and its mana (or free cost) is there; pod.counter_threat on their key spells'
CNT = 'pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent\'s commander / key spell as it is cast'
C('Counterspell', [H(CNT, ['AR-ctr-counterspell', 'AR-ctr-threat', 'LF-ctr-threat-cmd'])], HELD, HP, ['AR-ctr-counterspell'])
C('Force of Will', [H('pod.respond: free by paying 1 life and exiling a blue card that is not a key piece; else its 5 mana', ['AR-ctr-fow']), H(CNT, ['AR-ctr-fow', 'AR-ctr-threat'])], HELD, HP, ['AR-ctr-fow'])
C('Force of Negation', [H("pod.respond: free only on an opponent's turn (exile a blue card); else 3 mana", ['AR-ctr-fon', 'LF-ctr-fon']), H(CNT + ' - noncreature spells; the countered spell is exiled', ['AR-ctr-fon'])], HELD, HP, ['AR-ctr-fon'])
C("An Offer You Can't Refuse", [H(CNT + ' - noncreature spells; its controller gets two Treasures', ['AR-ctr-swan-offer', 'LF-ctr-offer'])], HELD, HP, ['AR-ctr-swan-offer'])
C('Swan Song', [H(CNT + ' - enchantment / instant / sorcery; its controller gets a 2/2 flying Bird', ['AR-ctr-swan-offer', 'LF-ctr-swan'])], HELD, HP, ['AR-ctr-swan-offer'])
C('Flusterstorm', [H('pod.respond: counters an instant or sorcery aimed at us unless its controller pays {1} - cast only when they cannot', ['AR-ctr-fluster']),
   IN('storm: the copies are not made - each would be another {1} tax on the same spell; the pilot casts it only when the caster is tapped out, so one copy already counters (understates it against a caster with spare mana) - reopen if the pod pays taxes per copy')], HELD, HP, ['AR-ctr-fluster'])
C('Mystic Remora', [H('sim_arcum.upkeep: cumulative upkeep {1} - paid for three turns ({1}, {2}, {3}), then sacrificed', ['AR-remora']),
   H("sim_arcum.opp_end: an opponent cast a noncreature spell on their turn - we draw unless they have {4} to spare (then they pay)", ['AR-remora'])], ['card draw'], 'base.priority: cast early', ['AR-remora'])

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    print('adjudicated %d of %d distinct cards; not yet: %d' % (len(dict.fromkeys(D)) - len(miss), len(dict.fromkeys(D)), len(miss)))
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
