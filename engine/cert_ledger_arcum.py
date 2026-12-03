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
C('Sink into Stupor // Soporific Springs', [IN('spell face (bounce a spell or nonland permanent): never cast - played as its land face (legal; understates it)'), IN('// (modal double-faced card)'), H('core.enters_tapped: pay 3 life to have it enter untapped from turn 2 with 11+ life, else tapped', ['AR-sink-land']), TAP_U], LAND, PILOT, ['AR-sink-land'])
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
C("Machine God's Effigy", [H('sim_arcum.on_enter: a copy of our best non-legendary creature (Battlesphere, Thought Monitor, ...), an artifact and NOT a creature (no attacks, not Arcum fodder); its ETB fires', ['AR-effigy']),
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

# ================================================================== round 6 (29 Nov): the engine
ENG = ['engine']; EP = 'sim_arcum.engine: runs at each main phase and after every spell - sacrifice the cheapest artifact creature, fetch the next artifact (fetch_order)'
BODYS = lambda fx: {'note': 'creature body: summoning sick, attacks with its power', 'fixtures': fx + ['AR-dork-sick']}
C('Arcum Dagsson', [H("sim_arcum.engine / activators / fodder / fetch_order: {T} (not while summoning sick unless hasty): sacrifice our cheapest artifact creature, a noncreature artifact from the library onto the battlefield, shuffle. "
   "We only ever target our own artifact creatures (legal; the pod rarely has any)", ['AR-arcum-fetch', 'AR-arcum-sick', 'AR-arcum-noncreature-only', 'AR-fodder-order'])],
  ['commander', 'engine'], 'base.main casts him first (CMD_EARLY); hall_arcum with Hall of the Bandit Lord', ['AR-arcum-fetch', 'AR-hall-haste'], inherent=BODYS(['AR-arcum-sick']))
C('Marvin, Murderous Mimic', [H("sim_arcum.activators: has Arcum's activated ability while Arcum is ours - a second activation each turn (the copied mana / other abilities are never used: Marvin's tap goes to Arcum's ability, its best use)", ['AR-marvin', 'AR-scorpion', 'AR-voltaic'])],
  ENG, 'sim_arcum.priority 88; never sacrificed', ['AR-marvin'], inherent=BODYS(['AR-marvin']))
C('Simulacrum Synthesizer', [H('core.scry: scry 2 on entry', ['AR-synth']), H('sim_arcum.artifact_entered: another artifact with mana value 3+ entering - a 0/0 Construct (+1/+1 per artifact we control)', ['AR-synth', 'AR-fodder-order'])],
  ENG + ['Constructs'], 'sim_arcum.fetch_order: first fetch; priority 88', ['AR-synth', 'AR-arcum-fetch'])
C('Urza, Lord High Artificer', [H('sim_arcum.etb: a 0/0 Construct (+1/+1 per artifact)', ['AR-urza']), H('sim_arcum.urza / mana_of: tap an untapped idle noncreature artifact: {U}', ['AR-urza']),
   H('sim_arcum.sinks: {5} with spare mana - shuffle, exile the top card, play it free (a land only with a land drop left; a counterspell is wasted)', ['AR-urza'])], ENG + ['mana', 'Constructs'], 'base.priority', ['AR-urza'], inherent=BODYS(['AR-urza']))
C('Twiddle', [H('sim_arcum.untap_one: {U} - untap a tapped Arcum / Marvin for another activation; it targets, so not an Arcum with shroud (Lightning Greaves)', ['AR-untaps', 'AR-greaves-shroud-our-untaps'])], ['untap'], 'HOLD: kept for the engine; cast by untap_one when fodder and a fetch are waiting', ['AR-untaps'])
C('Myr Galvanizer', [IN('other Myr get +1/+1: not applied (understates the Myr)'), H('combo2: {1},{T} untap each other Myr - the Spellbook / EDHREC loop with Clock of Omens and Silver Myr (needs two more Myr; Urza is the mana sink)', ['C2-edhrec-registered'])], ['combo piece', 'Arcum fodder (a 3-mana artifact creature)'], 'base.priority', ['C2-edhrec-registered'])
C('Clock of Omens', [H('combo2: tap two untapped artifacts: untap target artifact - the loop with Myr Galvanizer and Silver Myr; outside the loop the pilot does not use it (legal; understates it)', ['C2-edhrec-registered'])], ['combo piece', 'untap'], 'base.priority (an Arcum fetch target)', ['C2-edhrec-registered'])
C('Thousand-Year Elixir', [H('sim_arcum.act_hasty: creatures we control activate abilities as though they had haste (a fresh Arcum / Marvin activates at once; attacking is unchanged)', ['AR-elixir']), H('sim_arcum.untap_one: {1},{T}: untap target creature - a tapped Arcum / Marvin', ['AR-elixir'])], ['untap', 'haste'], 'base.priority (cast as a 3-mana artifact; an Arcum fetch target)', ['AR-elixir'])
C('Mind Over Matter', [H('sim_arcum.untap_one / discardable: discard a spare land (or the cheapest non-key card): untap Arcum / Marvin', ['AR-untaps'])], ['untap'], 'sim_arcum.priority 46', ['AR-untaps'])
C('Tezzeret the Seeker', [H('sim_arcum.untap_one / seeker: +1 - untap Marvin (with a spent Monolith); otherwise two spent mana artifacts', ['AR-seeker', 'AR-untaps']),
   H("sim_arcum.etb / seeker: -X - Simulacrum Synthesizer on entry (X=3); Akroma's Memorial at 7+", ['AR-seeker']),
   H('sim_arcum.combat: -5 - our artifacts become 5/5 artifact creatures when that adds 10+ damage', ['AR-seeker'])], ENG + ['tutor', 'finisher'], 'base.priority', ['AR-seeker'])
C('Tezzeret, Cruel Captain', [H('sim_arcum.artifact_entered / on_token: a loyalty counter for each artifact that enters (starting loyalty 4)', ['AR-tcc']),
   H('sim_arcum.untap_one: 0 - untap Arcum / Marvin; an artifact creature also gets a +1/+1 counter; once a turn', ['AR-untaps']),
   IN('-3: an artifact with mana value 1 or less to hand - never used (the 0 untap every turn and the -7 emblem are worth more) - reopen if the pilot plans loyalty'),
   H('sim_arcum.upkeep / combat: -7 at 7 loyalty - the emblem: each combat three +1/+1 counters on our best Construct', ['AR-tcc'])], ENG, 'base.priority', ['AR-tcc', 'AR-untaps'])
C('Corridor Monitor', [H('sim_arcum.untap_engine: entering untaps a tapped Arcum / Marvin (else a spent Monolith)', ['AR-monitor-cam'])], ENG + ['fodder'], 'base.priority', ['AR-monitor-cam'], inherent=BODY0(['AR-monitor-cam']))
C('Sewer-veillance Cam', [IN('flash: it is fetched or cast in our main phase (legal; flash never needed) - reopen if instant-speed fetches are modelled'),
   H('sim_arcum.untap_engine / on_sac: entering or leaving untaps a tapped Arcum / Marvin', ['AR-monitor-cam']), H('sim_arcum.sinks: {3}{U}, sacrifice: draw two with spare mana', ['AR-monitor-cam'])], ENG + ['card draw'], 'sim_arcum.fetch_order', ['AR-monitor-cam'])
C('Dross Scorpion', [H('sim_arcum.on_sac: an artifact creature of ours dies (sacrificed) - untap Marvin, else a spent Monolith', ['AR-scorpion'])], ENG, 'base.priority; not fodder while Marvin is out', ['AR-scorpion'], inherent=BODY0(['AR-scorpion']))
C('Voltaic Servant', [H('sim_arcum.end_step: untap a tapped Marvin - one more activation', ['AR-voltaic'])], ENG + ['fodder'], 'base.priority', ['AR-voltaic'], inherent=BODY0(['AR-voltaic']))
C('Whir of Invention', [H('sim_arcum.cost / improvisers: improvise - idle untapped noncreature artifacts pay generic', ['AR-whir']), H('sim_arcum.resolve: X = the chosen artifact\'s mana value; onto the battlefield (target fixed when cast)', ['AR-whir'])],
  ['tutor'], 'sim_arcum.priority 85 when fetch_order has an affordable target', ['AR-whir'])
C('Transmute Artifact', [H('sim_arcum.transmute_plan / resolve: sacrifice our least useful artifact, search the best affordable artifact (Blightsteel first), pay the mana value difference', ['AR-transmute'])], ['tutor'], 'sim_arcum.priority 80 when a plan exists', ['AR-transmute'])
C('Repurposing Bay', [H('sim_arcum.sinks (our 2nd main: sorcery speed): {2},{T}, sacrifice another artifact - one with mana value +1 onto the battlefield', ['AR-bay'])], ['tutor'], 'sim_arcum.fetch_order', ['AR-bay'])
C('Lightning Greaves', [H('sim_arcum.kws / hasty, pod.carried: haste and shroud on Arcum - he activates at once; the pod\'s spot removal fails, and so do OUR targeted untaps on him (sim_arcum.our_target_ok)', ['AR-greaves', 'AR-arcum-sick', 'POD-nocarrier-greaves', 'AR-greaves-shroud-our-untaps']),
   H('equip {0}: always on Arcum (moved to him for free whenever he is out)', ['AR-greaves'])], ['protection', 'haste'], 'base.priority', ['AR-greaves'])
C('Trickbind', [H('pod.stifle: split second - nothing responds', ['AR-trickbind']), H("pod.stifle / threats.Krenko.engines: counters Krenko's activation (4+ Goblins) with its 2 mana open; he can't activate again that turn", ['AR-trickbind'])],
  HELD, 'held in hand: pod.stifle on Krenko', ['AR-trickbind'])
C('Sai, Master Thopterist', [H('sim_arcum.resolve: an artifact spell cast - a 1/1 flying Thopter (not for artifacts put onto the battlefield)', ['AR-sai']),
   IN('{1}{U}, sacrifice two artifacts: draw - never used (artifacts are the engine and the Constructs\' power) - reopen if a draw-for-fodder line is modelled')], ENG + ['fodder'], 'base.priority', ['AR-sai'], inherent=BODYS(['AR-sai']))
C('Encroaching Mycosynth', [H('sim_arcum.is_art / fetchable: our nonland permanents are artifacts - every creature is fodder, Arcum fetches any noncreature permanent card', ['AR-mycosynth'])], ENG, 'sim_arcum.fetch_order', ['AR-mycosynth'])

# ================================================================== round 7 (29 Nov): payoffs and bodies
PAY = ['payoff']; PP = 'sim_arcum.fetch_order / base.priority'
CB = lambda fx: {'note': 'creature body: summoning sick, attacks with its power (sim_arcum.combat), blocks in the pod model; Arcum fodder when an artifact', 'fixtures': fx + ['AR-dork-sick']}
C("Akroma's Memorial", [H('sim_arcum.kws / hasty, pod.shielded: our creatures have flying, first strike, vigilance, trample, haste and protection from black and red', ['AR-memorial'])], PAY, PP + "; fetched once three creatures are out", ['AR-memorial'])
C('Blightsteel Colossus', [H('sim_arcum.kws / combat / poison: trample (blocked: past ~2 toughness), infect (poison counters, ten kill), indestructible (pod.indestructible)', ['AR-blightsteel', 'AR-poison-floor']),
   H('core.leave: to a graveyard from anywhere - shuffled into the library instead', ['AR-blightsteel'])], PAY, 'sim_arcum.priority 99 (hard cast); Transmute / Nexus / Metamorph lines', ['AR-blightsteel'], inherent=CB(['AR-blightsteel']))
C('Colossal Whale', [IN("islandwalk: not counted - the Whale is blocked like any ground creature (understates it against Y'shtola, the one opponent with Islands) - reopen when our attacks choose a defending player"),
   H("sim_arcum.combat: attacking, exile the pod's best creature (it would return when the Whale leaves - not tracked: overstates that rare case)", ['AR-whale'])], PAY, 'base.priority', ['AR-whale'], inherent=CB(['AR-whale']))
C('Crashing Drawbridge', [H('base.attackers / sim_arcum.combat: defender - never attacks', ['AR-drawbridge', 'AR-bodies']), H('sim_arcum.hasty / combat: {T}: our creatures gain haste (it taps)', ['AR-drawbridge'])], ['haste', 'fodder'], 'base.priority', ['AR-drawbridge'], inherent=CB(['AR-drawbridge']))
C('Crystalline Entity', [H('sim_arcum.kws: flying', ['AR-entity']), H("sim_arcum.etb / pod.our_wipe: cast - destroy all nonartifact creatures, ours (Arcum unless Mycosynth) and the pod's", ['AR-entity'])],
  PAY + ['wipe'], "sim_arcum.priority: only with Mycosynth out or Arcum gone, and 4+ creatures on the pod's boards", ['AR-entity'], inherent=CB(['AR-entity']))
C('Cybernetic Specialist', [H('core.surveil: surveil 1 on entry (an uncastable top card binned)', ['AR-specialist']), IN('{1},{T}: a graveyard card to the bottom - never used (no graveyard hate is modelled) - reopen if the pod recurs from graveyards we care about')],
  ['fodder'], 'base.priority', ['AR-specialist'], inherent=CB(['AR-specialist']))
C('Etherium Sculptor', [H('sim_arcum.cost: artifact spells cost {1} less (generic only)', ['AR-sculptor'])], ['cost reduction', 'fodder'], 'base.priority', ['AR-sculptor'], inherent=CB(['AR-sculptor']))
C('Faerie Mastermind', [IN('flash: cast in our main phase (legal; it never ambushes) - reopen if instant-speed creatures are modelled'), H('sim_arcum.kws: flying', ['AR-mastermind']),
   H("sim_arcum.opp_end: an opponent drew a second card in their turn - we draw (draws on other players' turns not counted: understates it)", ['AR-mastermind']),
   IN('{3}{U}: each player draws - never used (it feeds three opponents) - reopen if a symmetric-draw line is modelled')], ['card draw'], 'base.priority', ['AR-mastermind'], inherent=CB(['AR-mastermind']))
C("God-Pharaoh's Statue", [H("pod.tax / threats.statue_tax: the opponents' spells (answers, threats, commanders) cost {2} more", ['AR-statue']), H("sim_arcum.end_step: each opponent loses 1; HOLD_LIFE keeps combat from leaving anyone at 1 before the floor", ['AR-statue'])], PAY + ['stax'], PP, ['AR-statue'])
C('Hangarback Walker', [H('sim_arcum.cost / etb: X +1/+1 counters, paid {X}{X} with spare mana', ['AR-hangarback']), H('sim_arcum.on_die (core.leave): dies from any cause - a 1/1 flying Thopter per counter', ['AR-hangarback']),
   H('sim_arcum.sinks: {1},{T}: another counter with spare mana', ['AR-hangarback'])], ['fodder', 'mana sink'], 'sim_arcum.priority 20 (4+ spare mana)', ['AR-hangarback'], inherent=CB(['AR-hangarback']))
C('Invasion Submersible', [H("sim_arcum.etb / pod.answer: return the pod's best nonland threat to its owner's hand", ['AR-submersible']),
   H('sim_arcum.sinks: exhaust - waterbend {3} (idle artifacts help pay): becomes an artifact creature with three +1/+1 counters, once', ['AR-submersible'])], ['tempo', 'fodder'], PP, ['AR-submersible'])
C("Liberator, Urza's Battlethopter", [IN('flash: cast in our main phase - reopen if instant-speed creatures are modelled'), H('sim_arcum.kws: flying', ['AR-liberator']),
   IN('artifact / colourless spells as though they had flash - never used (the pilot casts at sorcery speed) - reopen if instant-speed casting is modelled'),
   H('sim_arcum.resolve: a spell with more mana spent than its power - a +1/+1 counter', ['AR-liberator'])], ['flier'], 'base.priority', ['AR-liberator'], inherent=CB(['AR-liberator']))
C('Memnite', [], ['fodder'], 'base.priority (free); first fodder', ['AR-bodies', 'AR-arcum-fetch'], inherent=CB(['AR-bodies']))
C('Phyrexian Walker', [], ['fodder'], 'base.priority (free); first fodder; 0 power - never attacks', ['AR-bodies'], inherent=CB(['AR-bodies']))
C('Ornithopter', [H('sim_arcum.kws: flying', ['AR-bodies'])], ['fodder'], 'base.priority (free)', ['AR-bodies'], inherent=CB(['AR-bodies']))
C('Tomb Trawler', [IN('{2}: a graveyard card to the bottom - never used (no graveyard hate is modelled) - reopen if needed')], ['fodder'], 'base.priority', ['AR-bodies'], inherent=CB(['AR-bodies']))
C('Barkform Harvester', [IN('changeling: every creature type - no Myr / Construct count in the model uses it (Battlesphere taps Myr tokens and Myr cards) - reopen if a type-count card is added'),
   H('sim_arcum.kws: reach (blocks fliers in the pod model)', ['AR-bodies']), IN('{2}: a graveyard card to the bottom - never used - reopen if needed')], ['fodder'], 'base.priority', ['AR-bodies'], inherent=CB(['AR-bodies']))
C('Metalwork Colossus', [H('sim_arcum.cost: costs X less, X = total mana value of our noncreature artifacts', ['AR-affinity']), H('sim_arcum.colossus_back: sacrifice two spare artifacts - from the graveyard to hand', ['AR-colossus-back'])],
  PAY, 'base.priority', ['AR-affinity', 'AR-colossus-back'], inherent=CB(['AR-affinity']))
C('Myr Battlesphere', [H('sim_arcum.etb: four 1/1 Myr artifact creature tokens', ['AR-battlesphere', 'AR-metamorph-steel']), H('sim_arcum.combat: attacking, tap X untapped Myr - +X/+0 and X damage to the player', ['AR-battlesphere'])], PAY, 'base.priority', ['AR-battlesphere'], inherent=CB(['AR-battlesphere']))
C('Nettlecyst', [H('sim_arcum.etb: living weapon - a 0/0 Germ, equipped', ['AR-nettlecyst']), H('sim_arcum.token_power / pw: +1/+1 per artifact and enchantment we control', ['AR-nettlecyst']),
   H('sim_arcum.combat: equip {2} onto our best evasive creature when the Germ is gone', ['AR-nettlecyst'])], PAY + ['fodder'], PP + '; fetched when fodder runs short', ['AR-nettlecyst'])
C('Nexus of Becoming', [H('sim_arcum.nexus: beginning of combat - draw, then exile our best artifact / creature card from hand: a 3/3 Golem artifact token copy (its ETB fires)', ['AR-nexus'])], PAY + ['card draw'], PP, ['AR-nexus'])
C('Padeem, Consul of Innovation', [H("sim_arcum.kws / pod.kill_noncreature: our artifacts have hexproof - the pod's artifact removal fails", ['AR-padeem']),
   H("sim_arcum.upkeep: draw if our greatest-mana-value artifact is at least the pod's", ['AR-padeem'])], ['protection', 'card draw'], 'base.priority', ['AR-padeem'], inherent=CB(['AR-padeem']))
C('Panther Robot', [H('sim_arcum.cost: affinity for artifacts', ['AR-affinity']), H('sim_arcum.kws: reach, trample', ['AR-bodies', 'AR-affinity'])], PAY, 'base.priority', ['AR-affinity'], inherent=CB(['AR-affinity']))
C('Phyrexian Metamorph', [H('sim_arcum.on_enter: a copy of our best artifact or creature (Blightsteel, Battlesphere, Thought Monitor, Synthesizer...), an artifact; its ETB fires', ['AR-metamorph-steel'])], ['copy'], 'base.priority', ['AR-metamorph-steel'], inherent=CB(['AR-metamorph-steel']))
C('Sculpting Steel', [H('sim_arcum.on_enter: a copy of our best artifact (a second Synthesizer: two Constructs per trigger)', ['AR-metamorph-steel'])], ['copy'], PP, ['AR-metamorph-steel'])
C('Portal to Phyrexia', [H('core.control_shot / pod.our_edict: each opponent sacrifices three creatures (once; a Nexus copy too)', ['AR-portal']),
   H("sim_arcum.upkeep: our biggest creature card from our graveyard onto the battlefield (the pod's graveyards hold no creatures in the model)", ['AR-portal'])], PAY, PP, ['AR-portal'])
C('Shield Sphere', [H('base.attackers: defender - never attacks', ['AR-sphere']), H('sim_arcum.on_block (threats block loops): each block - a -0/-1 counter', ['AR-sphere'])], ['blocker', 'fodder'], 'base.priority (free)', ['AR-sphere'], inherent=CB(['AR-sphere']))
C('Spellskite', [H("pod.skite: the pod's spot removal (creature or artifact) is redirected to Spellskite - {U} if open, else 2 life", ['AR-spellskite'])], ['protection'], 'base.priority', ['AR-spellskite'], inherent=CB(['AR-spellskite']))
C('Thopter Spy Network', [H('sim_arcum.upkeep: with an artifact - a 1/1 flying Thopter', ['AR-spy-network']), H('sim_arcum.combat: our artifact creatures connect - draw a card', ['AR-spy-network'])], ['fodder', 'card draw'], 'base.priority', ['AR-spy-network'])
C('Thought Monitor', [H('sim_arcum.cost: affinity for artifacts', ['AR-affinity']), H('sim_arcum.kws: flying', ['AR-thought-monitor']), H('sim_arcum.etb: draw two', ['AR-thought-monitor'])], ['card draw', 'flier'], 'base.priority', ['AR-thought-monitor'], inherent=CB(['AR-thought-monitor']))
C('Whirler Rogue', [H('sim_arcum.etb: two 1/1 flying Thopter artifact tokens', ['AR-whirler']), H("sim_arcum.combat: tap two idle artifacts - our biggest ground attacker can't be blocked", ['AR-whirler'])], ['fodder', 'evasion'], 'base.priority', ['AR-whirler'], inherent=CB(['AR-whirler']))

# ================================================================== round 9 (29 Nov): Swiftfoot Boots (owned; candidate for the gate)
C('Swiftfoot Boots', [H("sim_arcum.kws / on_carrier, pod.shielded: equipped Arcum has hexproof and haste - the pod's spot removal fails, he activates at once", ['AR-boots', 'AR-boots-unequipped']),
   H('sim_arcum.equip_boots: equip {1} onto Arcum in our main phase when he is out', ['AR-boots'])], ['protection', 'haste'], 'base.priority; equip_boots each main phase', ['AR-boots'])

# ================================================================== second ten, round 3 (29 Nov): Raise the Palisade (owned)
C('Raise the Palisade', [H("sim_arcum.palisade: names Construct - every other creature to its owner's hand: the pod's tokens vanish, their creature cards and commanders to hand; our Constructs stay, our other creatures to hand (Arcum to the command zone)", ['AR-palisade'])],
  ['board reset', 'Krenko answer'], 'sim_arcum.priority 75 once an opponent has 7+ creatures', ['AR-palisade-when'])

# ================================================================== third twenty (29 Nov): EDHREC / Spellbook candidates
C('Fierce Guardianship', [H('pod.respond / counter_threat: free while Arcum is ours, else its 3 mana', ['AR-fierce', 'LF-ctr-threat-fierce']), H(CNT + ' - noncreature spells', ['AR-fierce'])], HELD, HP, ['AR-fierce'])
C('The Peregrine Dynamo', [H('sim_arcum.kws / hasty: haste (it copies the turn it lands)', ['AR-dynamo-marvin']),
   H("sim_arcum.dynamo_copy: {1},{T} - copies Marvin's activation of Arcum's ability (one more fetch); combo2: Tezzeret the Seeker's +1 untap copied - infinite mana (Spellbook), a kill with Urza out", ['AR-dynamo-marvin', 'AR-dynamo-combo'])],
  ENG + ['combo'], 'base.priority / combo2.advances; never sacrificed', ['AR-dynamo-marvin', 'AR-dynamo-combo'], inherent=BODYS(['AR-dynamo-marvin']))
C('Fabricate', [H('base.do_tutor / tutor_pick: an artifact card to hand - a missing Spellbook piece first, then the deck KEY list (Synthesizer); the counters mode is never chosen (not in this printing)', ['AR-fabricate'])], ['tutor'], 'base.priority (draw/tutor spell)', ['AR-fabricate'])

C('Buried Ruin', [TAP_C, H('sim_arcum.sinks: {2},{T}, sacrifice - an artifact card from our graveyard to hand: a missing Spellbook piece first, then a KEY payoff, else the biggest', ['AR-buried-ruin'])], LAND + ['recursion'], PILOT + '; recursion with spare mana after combat', ['AR-buried-ruin'])

C('Walking Ballista', [H('sim_arcum.cost / etb: {X}{X} - X +1/+1 counters from spare mana (at least 1); core.enter: with 0 counters it dies (state-based action)', ['AR-ballista', 'AR-zero-toughness-dies']),
   H('sim_arcum.sinks: {4} - another counter with spare mana after combat', ['AR-ballista']),
   H('sim_arcum.sinks: remove counters - damage that finishes an opponent at or below its counters (never before the turn-6 floor); combo2.payoff: the mana sink of a Spellbook infinite-mana line - the table dies; held in hand while a line is close', ['AR-ballista'])],
  ['mana sink', 'fodder', 'combo'], 'sim_arcum.priority 20 (4+ spare mana) unless combo2.near', ['AR-ballista'], inherent=CB(['AR-ballista']))

C('Rapid Hybridization', [H("pod.answer / window: destroys the opponents' best creature threat (it can't be regenerated); its controller gets a 3/3; pod.answer_combo: destroys a creature piece of She-Ra's activation combo", ['AR-rapid-hybridization'])], ['removal'], 'pod.window / answer_combo: instant speed on their turn', ['AR-rapid-hybridization'])

C('Phyrexian Revoker', [H("core.enter / threats.name_choice: as it enters, names a nonland card - vs She-Ra the activation piece blocking the most of her lines (Emiel / Ioreth / Marvin / Aminatou), else Krenko", ['POD-needle-names']),
   H("threats.Shera.combo_live / Krenko.engines: activated abilities of the named card can't be activated - a line needing it is not live; Krenko makes no tokens", ['POD-needle-names'])],
  ['hate', 'fodder'], 'a 2-mana artifact creature: cast on curve; Arcum fodder', ['POD-needle-names'])

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    print('adjudicated %d of %d distinct cards; not yet: %d' % (len(dict.fromkeys(D)) - len(miss), len(dict.fromkeys(D)), len(miss)))
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
