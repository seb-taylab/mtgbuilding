## Arcum Dagsson {3}{U} | Legendary Creature — Human Artificer 2/2
O: {T}: Target artifact creature's controller sacrifices it. That player may search their library for a noncreature artifact card, put it onto the battlefield, then shuffle.
E: [HA] sim_arcum.engine / activators / fodder / fetch_order: {T} (not while summoning sick unless hasty): sacrifice our cheapest artifact creature, a noncreature artifact from the library onto the battlefield, shuffle. We only ever target our own artifact creatures (legal; the pod rarely has any)

## Academy Ruins  | Legendary Land /
O: {T}: Add {C}.
{1}{U}, {T}: Put target artifact card from your graveyard on top of your library.
E: [HA] core.sources: {C} | [HA] sim_arcum.end_step: {1}{U},{T}: Synthesizer / Memorial / Portal / Marvin / Dynamo / Nettlecyst from our graveyard to the top of the library

## Akroma's Memorial {7} | Legendary Artifact /
O: Creatures you control have flying, first strike, vigilance, trample, haste, and protection from black and from red.
E: [HA] sim_arcum.kws / hasty, pod.shielded: our creatures have flying, first strike, vigilance, trample, haste and protection from black and red

## An Offer You Can't Refuse {U} | Instant /
O: Counter target noncreature spell. Its controller creates two Treasure tokens. (They're artifacts with "{T}, Sacrifice this token: Add one mana of any color.")
E: [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast - noncreature spells; its controller gets two Treasures

## Arcane Signet {2} | Artifact /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.producer: one mana of the commander's identity ({U})

## Barkform Harvester {3} | Artifact Creature — Shapeshifter 2/3
O: Changeling (This card is every creature type.)
Reach
{2}: Put target card from your graveyard on the bottom of your library.
E: [IN]  changeling: every creature type - no Myr / Construct count in the model uses it (Battlesphere taps Myr tokens and Myr cards) - reopen if a type-count card is added | [HA] sim_arcum.kws: reach (blocks fliers in the pod model) | [IN]  {2}: a graveyard card to the bottom - never used - reopen if needed

## Basalt Monolith {3} | Artifact /
O: This artifact doesn't untap during your untap step.
{T}: Add {C}{C}{C}.
{3}: Untap this artifact.
E: [HA] core.pay: stays tapped once used ('spent'); untapped only by Dross Scorpion / Corridor Monitor | [HA] core.sources: {C}{C}{C} | [IN]  {3}: untap - never paid (three in, three out: no gain alone) - reopen if a mana sink needs the untap

## Blightsteel Colossus {12} | Artifact Creature — Phyrexian Golem 11/11
O: Trample, infect, indestructible
If Blightsteel Colossus would be put into a graveyard from anywhere, reveal Blightsteel Colossus and shuffle it into its owner's library instead.
E: [HA] sim_arcum.kws / combat / poison: trample (blocked: past ~2 toughness), infect (poison counters, ten kill), indestructible (pod.indestructible) | [HA] core.leave: to a graveyard from anywhere - shuffled into the library instead

## Blinkmoth Nexus  | Land /
O: {T}: Add {C}.
{1}: This land becomes a 1/1 Blinkmoth artifact creature with flying until end of turn. It's still a land.
{1}, {T}: Target Blinkmoth creature gets +1/+1 until end of turn.
E: [HA] core.sources: {C} | [HA] sim_arcum.combat (MANLAND): {1}: a 1/1 flying artifact creature until end of turn - attacks | [IN]  {1},{T}: target Blinkmoth +1/+1 - never used (it would tap a Nexus that could attack) - reopen if two Blinkmoths are played

## Cavern of Souls  | Land /
O: As this land enters, choose a creature type.
{T}: Add {C}.
{T}: Add one mana of any color. Spend this mana only to cast a creature spell of the chosen type, and that spell can't be countered.
E: [HA] sim_arcum.CAVERN_TYPE: always names Construct (the deck's main creature type) | [HA] core.land_colours: {C} | [HA] core.land_colours / base.countered: any colour for a Construct creature spell, and the pod cannot counter it

## City of Traitors  | Land /
O: When you play another land, sacrifice this land.
{T}: Add {C}{C}.
E: [HA] core.play_land: sacrificed when we play another land | [HA] core.sources: {C}{C}

## Colossal Whale {5}{U}{U} | Creature — Whale 5/5
O: Islandwalk (This creature can't be blocked as long as defending player controls an Island.)
Whenever this creature attacks, you may exile target creature defending player controls until this creature leaves the battlefield. (That creature returns under its owner's control.)
E: [IN]  islandwalk: not counted - the Whale is blocked like any ground creature (understates it against Y'shtola, the one opponent with Islands) - reopen when our attacks choose a defending player | [HA] sim_arcum.combat: attacking, exile the pod's best creature (it would return when the Whale leaves - not tracked: overstates that rare case)

## Command Chair {6} | Artifact /
O: This artifact enters tapped.
{T}: Add three mana of any one color.
{T}: Add X mana of any one color, where X is the greatest mana value among commanders you control.
E: [HA] sim_arcum.etb: enters tapped | [HA] core.producer: three mana of one colour (several pips from one source) | [HA] sim_arcum.mana_of: X = Arcum's mana value (4) while he is ours

## Corridor Monitor {1}{U} | Artifact Creature — Construct 1/4
O: When this creature enters, untap target artifact or creature you control.
E: [HA] sim_arcum.untap_engine: entering untaps a tapped Arcum / Marvin (else a spent Monolith)

## Counterspell {U}{U} | Instant /
O: Counter target spell.
E: [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast

## Crashing Drawbridge {2} | Artifact Creature — Wall 0/4
O: Defender
{T}: Creatures you control gain haste until end of turn.
E: [HA] base.attackers / sim_arcum.combat: defender - never attacks | [HA] sim_arcum.hasty / combat: {T}: our creatures gain haste (it taps)

## Crystalline Entity {8} | Artifact Creature — Elemental 7/7
O: Flying
When this creature enters, if you cast it, destroy all nonartifact creatures.
E: [HA] sim_arcum.kws: flying | [HA] sim_arcum.etb / pod.our_wipe: cast - destroy all nonartifact creatures, ours (Arcum unless Mycosynth) and the pod's

## Cybernetic Specialist {2} | Artifact Creature — Human Scientist 2/1
O: When this creature enters, surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
{1}, {T}: Put target card from your graveyard on the bottom of your library.
E: [HA] core.surveil: surveil 1 on entry (an uncastable top card binned) | [IN]  {1},{T}: a graveyard card to the bottom - never used (no graveyard hate is modelled) - reopen if the pod recurs from graveyards we care about

## Dross Scorpion {4} | Artifact Creature — Scorpion 3/1
O: Whenever this creature or another artifact creature dies, you may untap target artifact.
E: [HA] sim_arcum.on_sac: an artifact creature of ours dies (sacrificed) - untap Marvin, else a spent Monolith

## Encroaching Mycosynth {3}{U} | Artifact /
O: Nonland permanents you control are artifacts in addition to their other types. The same is true for permanent spells you control and nonland permanent cards you own that aren't on the battlefield.
E: [HA] sim_arcum.is_art / fetchable: our nonland permanents are artifacts - every creature is fodder, Arcum fetches any noncreature permanent card

## Etherium Sculptor {1}{U} | Artifact Creature — Vedalken Artificer 1/2
O: Artifact spells you cast cost {1} less to cast.
E: [HA] sim_arcum.cost: artifact spells cost {1} less (generic only)

## Everflowing Chalice {0} | Artifact /
O: Multikicker {2} (You may pay an additional {2} any number of times as you cast this spell.)
This artifact enters with a charge counter on it for each time it was kicked.
{T}: Add {C} for each charge counter on this artifact.
E: [HA] sim_arcum.cost: multikicker {2} - once with 2-3 spare mana, twice with 4+ | [HA] sim_arcum.etb: that many charge counters | [HA] sim_arcum.mana_of: {C} per charge counter (none: no mana)

## Faerie Mastermind {1}{U} | Creature — Faerie Rogue 2/1
O: Flash
Flying
Whenever an opponent draws their second card each turn, you draw a card.
{3}{U}: Each player draws a card.
E: [IN]  flash: cast in our main phase (legal; it never ambushes) - reopen if instant-speed creatures are modelled | [HA] sim_arcum.kws: flying | [HA] sim_arcum.opp_end: an opponent drew a second card in their turn - we draw (draws on other players' turns not counted: understates it) | [IN]  {3}{U}: each player draws - never used (it feeds three opponents) - reopen if a symmetric-draw line is modelled

## Flusterstorm {U} | Instant /
O: Counter target instant or sorcery spell unless its controller pays {1}.
Storm (When you cast this spell, copy it for each spell cast before it this turn. You may choose new targets for the copies.)
E: [HA] pod.respond: counters an instant or sorcery aimed at us unless its controller pays {1} - cast only when they cannot | [IN]  storm: the copies are not made - each would be another {1} tax on the same spell; the pilot casts it only when the caster is tapped out, so one copy already counters (understates it against a caster with spare mana) - reopen if the pod pays taxes per copy

## Force of Negation {1}{U}{U} | Instant /
O: If it's not your turn, you may exile a blue card from your hand rather than pay this spell's mana cost.
Counter target noncreature spell. If that spell is countered this way, exile it instead of putting it into its owner's graveyard.
E: [HA] pod.respond: free only on an opponent's turn (exile a blue card); else 3 mana | [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast - noncreature spells; the countered spell is exiled

## Force of Will {3}{U}{U} | Instant /
O: You may pay 1 life and exile a blue card from your hand rather than pay this spell's mana cost.
Counter target spell.
E: [HA] pod.respond: free by paying 1 life and exiling a blue card that is not a key piece; else its 5 mana | [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast

## Gemstone Caverns  | Legendary Land /
O: If this card is in your opening hand and you're not the starting player, you may begin the game with Gemstone Caverns on the battlefield with a luck counter on it. If you do, exile a card from your hand.
{T}: Add {C}. If Gemstone Caverns has a luck counter on it, instead add one mana of any color.
E: [HA] core.Game: in the opening hand of seat 2-4: starts on the battlefield with a luck counter, one card exiled from hand | [HA] core.land_colours: {C}; with the luck counter any colour

## Buried Ruin  | Land /
O: {T}: Add {C}.
{2}, {T}, Sacrifice this land: Return target artifact card from your graveyard to your hand.
E: [HA] core.sources: {C} | [HA] sim_arcum.sinks: {2},{T}, sacrifice - an artifact card from our graveyard to hand: a missing Spellbook piece first, then a KEY payoff, else the biggest

## Hall of the Bandit Lord  | Legendary Land /
O: Hall of the Bandit Lord enters tapped.
{T}, Pay 3 life: Add {C}. If that mana is spent on a creature spell, it gains haste.
E: [HA] core.enters_tapped | [HA] core.pain: 3 life per {C}; sim_arcum.hall_arcum: Arcum is cast with its mana and gains haste (activates at once)

## Hangarback Walker {X}{X} | Artifact Creature — Construct 0/0
O: This creature enters with X +1/+1 counters on it.
When this creature dies, create a 1/1 colorless Thopter artifact creature token with flying for each +1/+1 counter on this creature.
{1}, {T}: Put a +1/+1 counter on this creature.
E: [HA] sim_arcum.cost / etb: X +1/+1 counters, paid {X}{X} with spare mana | [HA] sim_arcum.on_die (core.leave): dies from any cause - a 1/1 flying Thopter per counter | [HA] sim_arcum.sinks: {1},{T}: another counter with spare mana

## Inkmoth Nexus  | Land /
O: {T}: Add {C}.
{1}: This land becomes a 1/1 Phyrexian Blinkmoth artifact creature with flying and infect until end of turn. It's still a land. (It deals damage to creatures in the form of -1/-1 counters and to players in the form of poison counters.)
E: [HA] core.sources: {C} | [HA] sim_arcum.combat (MANLAND): {1}: a 1/1 flying infect artifact creature until end of turn - attacks; its damage is poison

## Invasion Submersible {2}{U} | Artifact — Vehicle 0/0
O: When this Vehicle enters, return up to one other target nonland permanent to its owner's hand.
Exhaust — Waterbend {3}: This Vehicle becomes an artifact creature. Put three +1/+1 counters on it. (While paying a waterbend cost, you can tap your artifacts and creatures to help. Each one pays for {1}. Activate each exhaust ability only once.)
E: [HA] sim_arcum.etb / pod.answer: return the pod's best nonland threat to its owner's hand | [HA] sim_arcum.sinks: exhaust - waterbend {3} (idle artifacts help pay): becomes an artifact creature with three +1/+1 counters, once

## Inventors' Fair  | Legendary Land /
O: At the beginning of your upkeep, if you control three or more artifacts, you gain 1 life.
{T}: Add {C}.
{4}, {T}, Sacrifice Inventors' Fair: Search your library for an artifact card, reveal it, put it into your hand, then shuffle. Activate only if you control three or more artifacts.
E: [HA] sim_arcum.upkeep: 3+ artifacts - gain 1 life | [HA] core.sources: {C} | [HA] sim_arcum.sinks: {4},{T}, sacrifice, 3+ artifacts: Synthesizer / Memorial / Blightsteel to hand

## Liberator, Urza's Battlethopter {3} | Legendary Artifact Creature — Thopter 1/2
O: Flash
Flying
You may cast colorless spells and artifact spells as though they had flash.
Whenever you cast a spell, if the amount of mana spent to cast that spell is greater than Liberator's power, put a +1/+1 counter on Liberator.
E: [IN]  flash: cast in our main phase - reopen if instant-speed creatures are modelled | [HA] sim_arcum.kws: flying | [IN]  artifact / colourless spells as though they had flash - never used (the pilot casts at sorcery speed) - reopen if instant-speed casting is modelled | [HA] sim_arcum.resolve: a spell with more mana spent than its power - a +1/+1 counter

## Lightning Greaves {2} | Artifact — Equipment /
O: Equipped creature has haste and shroud. (It can't be the target of spells or abilities.)
Equip {0}
E: [HA] sim_arcum.kws / hasty, pod.carried: haste and shroud on Arcum - he activates at once; the pod's spot removal fails | [HA] equip {0}: always on Arcum (moved to him for free whenever he is out)

## Lotus Petal {0} | Artifact /
O: {T}, Sacrifice this artifact: Add one mana of any color.
E: [HA] core.pay: {T}, sacrifice: one mana of any colour, once

## Machine God's Effigy {4} | Artifact /
O: You may have this artifact enter as a copy of any creature on the battlefield, except it's an artifact and it has "{T}: Add {U}." (It's not a creature.)
{T}: Add {U}.
E: [HA] sim_arcum.on_enter: a copy of our best non-legendary creature (Battlesphere, Thought Monitor, ...), an artifact; its ETB fires | [HA] sim_arcum.mana_of: {T}: {U}

## Manakin {2} | Artifact Creature — Construct 1/1
O: {T}: Add {C}.
E: [HA] core.sources: {C} once not summoning sick

## Marvin, Murderous Mimic {2} | Legendary Artifact Creature — Toy 2/2
O: Marvin has all activated abilities of creatures you control that don't have the same name as this creature.
E: [HA] sim_arcum.activators: has Arcum's activated ability while Arcum is ours - a second activation each turn (the copied mana / other abilities are never used: Marvin's tap goes to Arcum's ability, its best use)

## Memnite {0} | Artifact Creature — Construct 1/1
O: 
E: 

## Metalwork Colossus {11} | Artifact Creature — Construct 10/10
O: This spell costs {X} less to cast, where X is the total mana value of noncreature artifacts you control.
Sacrifice two artifacts: Return this card from your graveyard to your hand.
E: [HA] sim_arcum.cost: costs X less, X = total mana value of our noncreature artifacts | [HA] sim_arcum.colossus_back: sacrifice two spare artifacts - from the graveyard to hand

## Metalworker {3} | Artifact Creature — Construct 1/2
O: {T}: Reveal any number of artifact cards in your hand. Add {C}{C} for each card revealed this way.
E: [HA] sim_arcum.mana_of: {C}{C} per artifact card in hand

## The Peregrine Dynamo {3} | Legendary Artifact Creature — Construct 1/5
O: Haste
{1}, {T}: Copy target activated or triggered ability you control from another legendary source that's not a commander. You may choose new targets for the copy. (Mana abilities can't be targeted.)
E: [HA] sim_arcum.kws / hasty: haste (it copies the turn it lands) | [HA] sim_arcum.dynamo_copy: {1},{T} - copies Marvin's activation of Arcum's ability (one more fetch); combo2: Tezzeret the Seeker's +1 untap copied - infinite mana (Spellbook), a kill with Urza out

## Mind Stone {2} | Artifact /
O: {T}: Add {C}.
{1}, {T}, Sacrifice this artifact: Draw a card.
E: [HA] core.sources: {C} | [HA] sim_arcum.sinks: {1},{T}, sacrifice: draw - once six lands are out

## Mishra's Factory  | Land /
O: {T}: Add {C}.
{1}: This land becomes a 2/2 Assembly-Worker artifact creature until end of turn. It's still a land.
{T}: Target Assembly-Worker creature gets +1/+1 until end of turn.
E: [HA] core.sources: {C} | [HA] sim_arcum.combat (MANLAND): {1}: a 2/2 artifact creature until end of turn - attacks | [IN]  {T}: target Assembly-Worker +1/+1 - never used (it attacks instead) - reopen if blocking with it is modelled

## Mox Opal {0} | Legendary Artifact /
O: Metalcraft — {T}: Add one mana of any color. Activate only if you control three or more artifacts.
E: [HA] core.sources: metalcraft - any colour only with three or more artifacts

## Myr Battlesphere {7} | Artifact Creature — Myr Construct 4/7
O: When this creature enters, create four 1/1 colorless Myr artifact creature tokens.
Whenever this creature attacks, you may tap X untapped Myr you control. If you do, this creature gets +X/+0 until end of turn and deals X damage to the player or planeswalker it's attacking.
E: [HA] sim_arcum.etb: four 1/1 Myr artifact creature tokens | [HA] sim_arcum.combat: attacking, tap X untapped Myr - +X/+0 and X damage to the player

## Myr Convert {2} | Artifact Creature — Phyrexian Myr 2/1
O: Toxic 1 (Players dealt combat damage by this creature also get a poison counter.)
{T}, Pay 2 life: Add one mana of any color.
E: [HA] sim_arcum.combat: toxic 1 - a poison counter when it connects, besides its damage | [HA] core.sources / pain: {T}, pay 2 life: any colour

## Fierce Guardianship {2}{U} | Instant /
O: If you control a commander, you may cast this spell without paying its mana cost.
Counter target noncreature spell.
E: [HA] pod.respond / counter_threat: free while Arcum is ours, else its 3 mana | [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast - noncreature spells

## Swiftfoot Boots {2} | Artifact — Equipment /
O: Equipped creature has hexproof and haste. (It can't be the target of spells or abilities your opponents control. It can attack and {T} no matter when it came under your control.)
Equip {1} ({1}: Attach to target creature you control. Equip only as a sorcery.)
E: [HA] sim_arcum.kws / on_carrier, pod.shielded: equipped Arcum has hexproof and haste - the pod's spot removal fails, he activates at once | [HA] sim_arcum.equip_boots: equip {1} onto Arcum in our main phase when he is out

## Nexus of Becoming {6} | Artifact /
O: At the beginning of combat on your turn, draw a card. Then you may exile an artifact or creature card from your hand. If you do, create a token that's a copy of the exiled card, except it's a 3/3 Golem artifact creature in addition to its other types.
E: [HA] sim_arcum.nexus: beginning of combat - draw, then exile our best artifact / creature card from hand: a 3/3 Golem artifact token copy (its ETB fires)

## Ornithopter {0} | Artifact Creature — Thopter 0/2
O: Flying
E: [HA] sim_arcum.kws: flying

## Ornithopter of Paradise {2} | Artifact Creature — Thopter 0/2
O: Flying
{T}: Add one mana of any color.
E: [HA] sim_arcum.kws / base.evasive: flying | [HA] core.sources: any colour ({U}) once not summoning sick

## Otawara, Soaring City  | Legendary Land /
O: {T}: Add {U}.
Channel — {3}{U}, Discard this card: Return target artifact, creature, enchantment, or planeswalker to its owner's hand. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.sources: {U} | [IN]  channel bounce: the pilot always plays it as a land (legal; understates it) - reopen if channel is modelled

## Padeem, Consul of Innovation {3}{U} | Legendary Creature — Vedalken Artificer 1/4
O: Artifacts you control have hexproof. (They can't be the targets of spells or abilities your opponents control.)
At the beginning of your upkeep, if you control the artifact with the greatest mana value or tied for the greatest mana value, draw a card.
E: [HA] sim_arcum.kws / pod.kill_noncreature: our artifacts have hexproof - the pod's artifact removal fails | [HA] sim_arcum.upkeep: draw if our greatest-mana-value artifact is at least the pod's

## Panther Robot {10} | Artifact Creature — Cat Robot 8/8
O: Affinity for artifacts (This spell costs {1} less to cast for each artifact you control.)
Reach, trample
E: [HA] sim_arcum.cost: affinity for artifacts | [HA] sim_arcum.kws: reach, trample

## Phyrexian Metamorph {3}{U/P} | Artifact Creature — Phyrexian Shapeshifter 0/0
O: ({U/P} can be paid with either {U} or 2 life.)
You may have this creature enter as a copy of any artifact or creature on the battlefield, except it's an artifact in addition to its other types.
E: [HA] sim_arcum.on_enter: a copy of our best artifact or creature (Blightsteel, Battlesphere, Thought Monitor, Synthesizer...), an artifact; its ETB fires

## Phyrexian Walker {0} | Artifact Creature — Phyrexian Construct 0/3
O: 
E: 

## Portal to Phyrexia {9} | Artifact /
O: When this artifact enters, each opponent sacrifices three creatures of their choice.
At the beginning of your upkeep, put target creature card from a graveyard onto the battlefield under your control. It's a Phyrexian in addition to its other types.
E: [HA] core.control_shot / pod.our_edict: each opponent sacrifices three creatures (once; a Nexus copy too) | [HA] sim_arcum.upkeep: our biggest creature card from our graveyard onto the battlefield (the pod's graveyards hold no creatures in the model)

## Repurposing Bay {2}{U} | Artifact /
O: {2}, {T}, Sacrifice another artifact: Search your library for an artifact card with mana value equal to 1 plus the sacrificed artifact's mana value, put that card onto the battlefield, then shuffle. Activate only as a sorcery.
E: [HA] sim_arcum.sinks (our 2nd main: sorcery speed): {2},{T}, sacrifice another artifact - one with mana value +1 onto the battlefield

## Sai, Master Thopterist {2}{U} | Legendary Creature — Human Artificer 1/4
O: Whenever you cast an artifact spell, create a 1/1 colorless Thopter artifact creature token with flying.
{1}{U}, Sacrifice two artifacts: Draw a card.
E: [HA] sim_arcum.resolve: an artifact spell cast - a 1/1 flying Thopter (not for artifacts put onto the battlefield) | [IN]  {1}{U}, sacrifice two artifacts: draw - never used (artifacts are the engine and the Constructs' power) - reopen if a draw-for-fodder line is modelled

## Saprazzan Skerry  | Land /
O: This land enters tapped with two depletion counters on it.
{T}, Remove a depletion counter from this land: Add {U}{U}. If there are no depletion counters on this land, sacrifice it.
E: [HA] sim_arcum.on_land: enters tapped with two depletion counters | [HA] sim_arcum.skerry: {T}, remove a counter: {U}{U} this turn; sacrificed with none left

## Sculpting Steel {3} | Artifact /
O: You may have this artifact enter as a copy of any artifact on the battlefield.
E: [HA] sim_arcum.on_enter: a copy of our best artifact (a second Synthesizer: two Constructs per trigger)

## Sewer-veillance Cam {U} | Artifact /
O: Flash
When this artifact enters or leaves the battlefield, you may tap or untap target creature.
{3}{U}, Sacrifice this artifact: Draw two cards.
E: [IN]  flash: it is fetched or cast in our main phase (legal; flash never needed) - reopen if instant-speed fetches are modelled | [HA] sim_arcum.untap_engine / on_sac: entering or leaving untaps a tapped Arcum / Marvin | [HA] sim_arcum.sinks: {3}{U}, sacrifice: draw two with spare mana

## Shield Sphere {0} | Artifact Creature — Wall 0/6
O: Defender
Whenever this creature blocks, put a -0/-1 counter on it.
E: [HA] base.attackers: defender - never attacks | [HA] sim_arcum.on_block (threats block loops): each block - a -0/-1 counter

## Silver Myr {2} | Artifact Creature — Myr 1/1
O: {T}: Add {U}.
E: [HA] core.sources: {U} once not summoning sick

## Simulacrum Synthesizer {2}{U} | Artifact /
O: When this artifact enters, scry 2.
Whenever another artifact you control with mana value 3 or greater enters, create a 0/0 colorless Construct artifact creature token with "This token gets +1/+1 for each artifact you control."
E: [HA] core.scry: scry 2 on entry | [HA] sim_arcum.artifact_entered: another artifact with mana value 3+ entering - a 0/0 Construct (+1/+1 per artifact we control)

## Sol Ring {1} | Artifact /
O: {T}: Add {C}{C}.
E: [HA] core.sources: {C}{C}

## Spellskite {2} | Artifact Creature — Phyrexian Horror 0/4
O: {U/P}: Change a target of target spell or ability to this creature. ({U/P} can be paid with either {U} or 2 life.)
E: [HA] pod.skite: the pod's spot removal (creature or artifact) is redirected to Spellskite - {U} if open, else 2 life

## Swan Song {U} | Instant /
O: Counter target enchantment, instant, or sorcery spell. Its controller creates a 2/2 blue Bird creature token with flying.
E: [HA] pod.respond: counters a removal spell aimed at our board; pod.counter_threat: or an opponent's commander / key spell as it is cast - enchantment / instant / sorcery; its controller gets a 2/2 flying Bird

## Tezzeret the Seeker {3}{U}{U} | Legendary Planeswalker — Tezzeret /
O: +1: Untap up to two target artifacts.
−X: Search your library for an artifact card with mana value X or less, put it onto the battlefield, then shuffle.
−5: Artifacts you control become artifact creatures with base power and toughness 5/5 until end of turn.
E: [HA] sim_arcum.untap_one / seeker: +1 - untap Marvin (with a spent Monolith); otherwise two spent mana artifacts | [HA] sim_arcum.etb / seeker: -X - Simulacrum Synthesizer on entry (X=3); Akroma's Memorial at 7+ | [HA] sim_arcum.combat: -5 - our artifacts become 5/5 artifact creatures when that adds 10+ damage

## Tezzeret, Cruel Captain {3} | Legendary Planeswalker — Tezzeret /
O: Whenever an artifact you control enters, put a loyalty counter on Tezzeret.
0: Untap target artifact or creature. If it's an artifact creature, put a +1/+1 counter on it.
−3: Search your library for an artifact card with mana value 1 or less, reveal it, put it into your hand, then shuffle.
−7: You get an emblem with "At the beginning of combat on your turn, put three +1/+1 counters on target artifact you control. If it's not a creature, it becomes a 0/0 Robot artifact creature."
E: [HA] sim_arcum.artifact_entered / on_token: a loyalty counter for each artifact that enters (starting loyalty 4) | [HA] sim_arcum.untap_one: 0 - untap Arcum / Marvin; an artifact creature also gets a +1/+1 counter; once a turn | [IN]  -3: an artifact with mana value 1 or less to hand - never used (the 0 untap every turn and the -7 emblem are worth more) - reopen if the pilot plans loyalty | [HA] sim_arcum.upkeep / combat: -7 at 7 loyalty - the emblem: each combat three +1/+1 counters on our best Construct

## The Mycosynth Gardens  | Land — Sphere /
O: {T}: Add {C}.
{1}, {T}: Add one mana of any color.
{X}, {T}: This land becomes a copy of target nontoken artifact you control with mana value X.
E: [HA] core.sources: {C} | [HA] core.land_colours: {1},{T}: one mana of any colour nets no extra mana - played as {C} (mono-blue: rarely matters; understates a colour fix) | [IN]  {X},{T}: become a copy of an artifact - never used (legal; understates it) - reopen if land-copy lines are modelled

## Thopter Spy Network {2}{U}{U} | Enchantment /
O: At the beginning of your upkeep, if you control an artifact, create a 1/1 colorless Thopter artifact creature token with flying.
Whenever one or more artifact creatures you control deal combat damage to a player, draw a card.
E: [HA] sim_arcum.upkeep: with an artifact - a 1/1 flying Thopter | [HA] sim_arcum.combat: our artifact creatures connect - draw a card

## Thought Monitor {6}{U} | Artifact Creature — Construct 2/2
O: Affinity for artifacts (This spell costs {1} less to cast for each artifact you control.)
Flying
When this creature enters, draw two cards.
E: [HA] sim_arcum.cost: affinity for artifacts | [HA] sim_arcum.kws: flying | [HA] sim_arcum.etb: draw two

## Thran Dynamo {4} | Artifact /
O: {T}: Add {C}{C}{C}.
E: [HA] core.sources: {C}{C}{C}

## Tomb Trawler {2} | Artifact Creature — Golem 0/4
O: {2}: Put target card from your graveyard on the bottom of your library.
E: [IN]  {2}: a graveyard card to the bottom - never used (no graveyard hate is modelled) - reopen if needed

## Transmute Artifact {U}{U} | Sorcery /
O: Sacrifice an artifact. If you do, search your library for an artifact card. If that card's mana value is less than or equal to the sacrificed artifact's mana value, put it onto the battlefield. If it's greater, you may pay {X}, where X is the difference. If you do, put it onto the battlefield. If you don't, put it into its owner's graveyard. Then shuffle.
E: [HA] sim_arcum.transmute_plan / resolve: sacrifice our least useful artifact, search the best affordable artifact (Blightsteel first), pay the mana value difference

## Phyrexian Revoker {2} | Artifact Creature — Phyrexian Horror 2/1
O: As this creature enters, choose a nonland card name.
Activated abilities of sources with the chosen name can't be activated.
E: [HA] core.enter / threats.name_choice: as it enters, names a nonland card - vs She-Ra the activation piece blocking the most of her lines (Emiel / Ioreth / Marvin / Aminatou), else Krenko | [HA] threats.Shera.combo_live / Krenko.engines: activated abilities of the named card can't be activated - a line needing it is not live; Krenko makes no tokens

## Twiddle {U} | Instant /
O: You may tap or untap target artifact, creature, or land.
E: [HA] sim_arcum.untap_one: {U} - untap a tapped Arcum / Marvin for another activation

## Urza's Saga  | Enchantment Land — Urza's Saga /
O: (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I — This Saga gains "{T}: Add {C}."
II — This Saga gains "{2}, {T}: Create a 0/0 colorless Construct artifact creature token with 'This token gets +1/+1 for each artifact you control.'"
III — Search your library for an artifact card with mana cost {0} or {1}, put it onto the battlefield, then shuffle.
E: [HA] core.land_colours: chapter I - {T}: {C} | [HA] sim_arcum.saga: chapter II from the next turn - {2},{T}: a 0/0 Construct (+1/+1 per artifact) | [HA] sim_arcum.saga: chapter III - an artifact with mana cost {0}/{1} onto the battlefield (Sol Ring first while lands are short), the Saga sacrificed

## Urza, Lord High Artificer {2}{U}{U} | Legendary Creature — Human Artificer 1/4
O: When Urza enters, create a 0/0 colorless Construct artifact creature token with "This token gets +1/+1 for each artifact you control."
Tap an untapped artifact you control: Add {U}.
{5}: Shuffle your library, then exile the top card. Until end of turn, you may play that card without paying its mana cost.
E: [HA] sim_arcum.etb: a 0/0 Construct (+1/+1 per artifact) | [HA] sim_arcum.urza / mana_of: tap an untapped idle noncreature artifact: {U} | [HA] sim_arcum.sinks: {5} with spare mana - shuffle, exile the top card, play it free (a land only with a land drop left; a counterspell is wasted)

## Voltaic Servant {2} | Artifact Creature — Construct 1/3
O: At the beginning of your end step, untap target artifact.
E: [HA] sim_arcum.end_step: untap a tapped Marvin - one more activation

## Whir of Invention {X}{U}{U}{U} | Instant /
O: Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for {1}.)
Search your library for an artifact card with mana value X or less, put it onto the battlefield, then shuffle.
E: [HA] sim_arcum.cost / improvisers: improvise - idle untapped noncreature artifacts pay generic | [HA] sim_arcum.resolve: X = the chosen artifact's mana value; onto the battlefield (target fixed when cast)

## Whirler Rogue {2}{U}{U} | Creature — Human Rogue Artificer 2/2
O: When this creature enters, create two 1/1 colorless Thopter artifact creature tokens with flying.
Tap two untapped artifacts you control: Target creature can't be blocked this turn.
E: [HA] sim_arcum.etb: two 1/1 flying Thopter artifact tokens | [HA] sim_arcum.combat: tap two idle artifacts - our biggest ground attacker can't be blocked
