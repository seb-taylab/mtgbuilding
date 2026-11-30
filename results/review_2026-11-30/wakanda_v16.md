## T'Challa, the Black Panther {1}{G}{W} | Legendary Creature — Human Noble Hero 2/2
O: Whenever T'Challa enters or attacks, create a tapped Vibranium token. (It's an artifact with indestructible and "{T}: Add {C}. This mana can't be spent to cast a nonartifact spell.")
Whenever you cast an artifact spell with mana value 4 or greater, put two +1/+1 counters on T'Challa.
E: [HA] sim_wakanda.on_enter (vib); one_combat lead attack -> vib | [HA] sim_wakanda.main: artifact spell cast with mv>=4 -> +2 counters; end_step Chimil free casts count

## Adaptive Omnitool {2} | Artifact — Equipment /
O: Equipped creature gets +1/+1 for each artifact you control.
Whenever equipped creature attacks, look at the top six cards of your library. You may reveal an artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
Equip {3}
E: [HA] eqinfo +1/+1 per artifact | [HA] sim_wakanda.one_combat: look at 6, artifact to hand, rest to the bottom at random | [HA] equip 3

## Super State {7} | Legendary Enchantment — Aura /
O: Enchant creature you control
Enchanted creature has base power and toughness 9/9 and has flying, first strike, trample, and haste.
Whenever enchanted creature deals combat damage to an opponent, it deals that much damage to each other opponent.
E: [HA] enchant creature we control: onto the carrier (or the biggest body); falls off when it leaves | [HA] base 9/9 flying, trample, haste; kws: first strike (a blocker kills its Goblin first) HANDLED: base 9/9 flying, trample, haste | HANDLED: kws: first strike (a blocker kills its Goblin first) | [HA] combat damage to an opponent spreads to each other opponent

## Akroma's Will {3}{W} | Instant /
O: Choose one. If you control a commander as you cast this spell, you may choose both instead.
• Creatures you control gain flying, vigilance, and double strike until end of turn.
• Creatures you control gain lifelink, indestructible, and protection from each color until end of turn.
E: [HA] sim_wakanda.one_combat: cast on a lethal swing; both modes with a commander out | [HA] mode 1: flying, vigilance, double strike for the swing vigilance has no effect in the model | [MO] sim_wakanda.one_combat mode 2: lifelink executed; indestructible and protection from each colour are not used: the opponents' combat answers (pod.combat_window) resolve before our combat tricks, so they never meet the protection (conservative)

## Arcane Signet {2} | Artifact /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.producer: commander identity G/W

## Federation Resupply {1}{W} | Sorcery /
O: Search your library for an Aura, Equipment, or Spacecraft card, reveal it, put it into your hand, then shuffle.
Beam me up {3}{W} (You may cast this card from your graveyard for {3}{W} if you also return a creature you control to its owner's hand. Then exile this spell.)
E: [HA] base.do_tutor: Aura, Equipment or Spacecraft -> eq_pick | [HA] sim_wakanda.beam: {3}{W} from the graveyard, return a creature (an ETB tutor creature first), exiled after

## Loran's Escape {W} | Instant /
O: Target artifact or creature gains hexproof and indestructible until end of turn. Scry 1.
E: [HA] core.try_protect single target -> keeps the carrier through a wipe; scry 1

## Rocket-Powered Goblin Glider {3} | Artifact — Equipment /
O: When this Equipment enters, if it was cast from your graveyard, attach it to target creature you control.
Equipped creature gets +2/+0 and has flying and haste.
Equip {2}
Mayhem {2}
E: [IN]  only cast from the graveyard via mayhem; the deck has no discard outlet and cleanup discards leave no window - reopen if a discard outlet is added | [HA] +2/+0 flying haste | [HA] equip 2 | [IN]  mayhem needs a discard this turn: no discard outlet in the list - reopen if one is added

## W'Kabi, Shield of the Nation {1}{G} | Legendary Creature — Human Warrior Hero 2/3
O: Vigilance
Whenever you attack with your commander, if you control an artifact with mana value 4 or greater, create a 4/4 green Rhino creature token with trample.
E: [HA] kws: printed Vigilance; one_combat: attacks without tapping, so it blocks on their turns | [HA] sim_wakanda.one_combat: commander attacks + an artifact of mana value 4+: a 4/4 trampling Rhino

## Three Dreams {4}{W} | Sorcery /
O: Search your library for up to three Aura cards with different names, reveal them, put them into your hand, then shuffle.
E: [HA] up to three Auras with different names to hand

## Boseiju, Who Endures  | Legendary Land /
O: {T}: Add {G}.
Channel — {1}{G}, Discard this card: Destroy target artifact, enchantment, or nonbasic land an opponent controls. That player may search their library for a land card with a basic land type, put it onto the battlefield, then shuffle. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.sources: G | [HA] pilot declines channel: Boseiju is always played as a land (legal choice; the opponent board is abstract so its target would be invented) reopen if opponent artifacts/enchantments are modelled

## Swordsman's Steel {4} | Artifact — Equipment /
O: When this Equipment enters, draw a card for each Equipment you control.
Equipped creature gets +2/+2 for each Equipment you control.
Equip {3}
E: [HA] enters: draw one per Equipment we control | [HA] +2/+2 per Equipment we control | [HA] equip 3

## Brushland  | Land /
O: {T}: Add {C}.
{T}: Add {G} or {W}. This land deals 1 damage to you.
E: [HA] core.sources | [HA] core.pain: 1 damage only when it pays a coloured pip; payment prefers painless sources

## Chimil, the Inner Sun {6} | Legendary Artifact /
O: Spells you control can't be countered.
At the beginning of your end step, discover 5. (Exile cards from the top of your library until you exile a nonland card with mana value 5 or less. Cast it without paying its mana cost or put it into your hand. Put the rest on the bottom in a random order.)
E: [HA] our spells can't be countered: pod.counters checks Chimil (Y'shtola's Counterspell, Fierce Guardianship, Rewind, Unwind) | [HA] sim_wakanda.end_step: discover 5 - exile until nonland mv<=5, cast it free (instants to hand), rest to the bottom

## Chord of Calling {X}{G}{G}{G} | Instant /
O: Convoke (Your creatures can help cast this spell. Each creature you tap while casting this spell pays for {1} or one mana of that creature's color.)
Search your library for a creature card with mana value X or less, put it onto the battlefield, then shuffle.
E: [HA] convoke declined (legal); pilot pays X=2 with mana | [HA] sim_wakanda.resolve: a creature of mana value 2 or less onto the battlefield

## Fellwar Stone {2} | Artifact /
O: {T}: Add one mana of any color that a land an opponent controls could produce.
E: [HA] core.producer: only colours an opponent's land could make (OPP_COLOURS from the pod file: R,B,W,U) -> W assumes the pod lists in pods/seb_pod.yaml

## Lightning Greaves {2} | Artifact — Equipment /
O: Equipped creature has haste and shroud. (It can't be the target of spells or abilities.)
Equip {0}
E: [HA] haste; shroud shields the commander only while attached (core on_cmd) | [HA] equip 0

## Command Tower  | Land /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.land_colours: commander colour identity only

## Conqueror's Flail {2} | Artifact — Equipment /
O: Equipped creature gets +1/+1 for each color among permanents you control.
As long as this Equipment is attached to a creature, your opponents can't cast spells during your turn.
Equip {2}
E: [HA] fixed +2 (T'Challa: G and W; Vibranium is colourless) | [HA] core.silence via sim_wakanda.attached: only while attached | [HA] equip 2

## Nettlecyst {3} | Artifact — Equipment /
O: Living weapon (When this Equipment enters, create a 0/0 black Phyrexian Germ creature token, then attach this to it.)
Equipped creature gets +1/+1 for each artifact and/or enchantment you control.
Equip {2}
E: [HA] living weapon Germ | [HA] +1/+1 per artifact and/or enchantment | [HA] equip 2

## Eiganjo, Seat of the Empire  | Legendary Land /
O: {T}: Add {W}.
Channel — {2}{W}, Discard this card: It deals 4 damage to target attacking or blocking creature. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.sources: W | [HA] pilot declines channel (no modelled attacking/blocking creature to target) reopen if opponent combat is modelled

## Eladamri's Call {G}{W} | Instant /
O: Search your library for a creature card, reveal that card, put it into your hand, then shuffle.
E: [HA] sim_wakanda.resolve -> cre_pick to hand

## Flawless Maneuver {2}{W} | Instant /
O: If you control a commander, you may cast this spell without paying its mana cost.
Creatures you control gain indestructible until end of turn.
E: [HA] core.try_protect: free while we control a commander | [HA] indestructible for our creatures

## Caravan Vigil {G} | Sorcery /
O: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.
Morbid — You may put that card onto the battlefield instead of putting it into your hand if a creature died this turn.
E: [HA] sim_wakanda.resolve: a basic land to hand | [HA] morbid: onto the battlefield if a creature died this turn (core.died_T)

## Brightglass Gearhulk {G}{G}{W}{W} | Artifact Creature — Construct 4/4
O: First strike, trample
When this creature enters, you may search your library for up to two artifact, creature, and/or enchantment cards with mana value 1 or less, reveal them, put them into your hand, then shuffle.
E: [HA] kws: printed First strike / Trample; threats.block: trample spills over a chump; Krenko attacking us: a first-strike blocker kills its Goblin first | [HA] sim_wakanda.on_enter: up to two cards of mana value 1 or less

## Genji Glove {5} | Artifact — Equipment /
O: Equipped creature has double strike.
Whenever equipped creature attacks, if it's the first combat phase of the turn, untap it. After this phase, there is an additional combat phase.
Equip {3}
E: [HA] eqinfo kw double strike | [HA] sim_wakanda.one_combat: first combat untap + extra combat | [HA] equip 3

## Invisible Force Field {1}{W} | Instant /
O: Up to four target permanents you control gain indestructible until end of turn.
Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.)
E: [HA] core.try_protect: up to four creatures survive a wipe (wipe_keep n=4) | [HA] rebound: exiled, cast free next upkeep -> indestructible this turn (core.shield_T)

## Grafted Exoskeleton {4} | Artifact — Equipment /
O: Equipped creature gets +2/+2 and has infect. (It deals damage to creatures in the form of -1/-1 counters and to players in the form of poison counters.)
Whenever this Equipment becomes unattached from a permanent, sacrifice that permanent.
Equip {2}
E: [HA] +2/+2 infect | [HA] sim_wakanda.attach: moving it sacrifices the creature it leaves | [HA] equip 2

## Hammer of Nazahn {4} | Legendary Artifact — Equipment /
O: Whenever Hammer of Nazahn or another Equipment you control enters, you may attach that Equipment to target creature you control.
Equipped creature gets +2/+0 and has indestructible.
Equip {4}
E: [HA] sim_wakanda.on_enter: it and later Equipment attach for free | [HA] +2/+0 indestructible | [HA] equip 4

## Harmonize {2}{G}{G} | Sorcery /
O: Draw three cards.
E: [HA] base.resolve draw 3

## Heroic Intervention {1}{G} | Instant /
O: Permanents you control gain hexproof and indestructible until end of turn.
E: [HA] core.try_protect: hexproof + indestructible -> saves all from a destroy wipe and from targeted removal

## Horizon Canopy  | Land /
O: {T}, Pay 1 life: Add {G} or {W}.
{1}, {T}, Sacrifice this land: Draw a card.
E: [HA] core.pain: Pay 1 life every use | [HA] sim_wakanda.canopy: {1},T,sac: draw with 7+ lands

## Reverent Mantra {3}{W} | Instant /
O: You may exile a white card from your hand rather than pay this spell's mana cost.
Choose a color. All creatures gain protection from the chosen color until end of turn.
E: [HA] core.try_protect: pitch a white card | [HA] protection from a colour: saves from targeted removal of that colour, NOT from destroy-all wipes colour of the removal assumed known when cast (opponent model)

## Inventors' Fair  | Legendary Land /
O: At the beginning of your upkeep, if you control three or more artifacts, you gain 1 life.
{T}: Add {C}.
{4}, {T}, Sacrifice Inventors' Fair: Search your library for an artifact card, reveal it, put it into your hand, then shuffle. Activate only if you control three or more artifacts.
E: [HA] sim_wakanda.upkeep: 3+ artifacts -> gain 1 | [HA] core.sources: C | [HA] sim_wakanda.spare: {4},T,sac with 3+ artifacts -> Genji Glove to hand from turn 5

## Stonehewer Giant {3}{W}{W} | Creature — Giant Warrior 4/4
O: Vigilance
{1}{W}, {T}: Search your library for an Equipment card, put it onto the battlefield, attach it to a creature you control, then shuffle.
E: [HA] kws: printed Vigilance; one_combat: a vigilant attacker does not tap, so it blocks Krenko on his turn | [HA] sim_wakanda.abilities: {1}{W},T: Equipment onto the battlefield attached

## Tyvar's Stand {X}{G} | Instant /
O: Target creature you control gets +X/+X and gains hexproof and indestructible until end of turn. (It can't be the target of spells or abilities your opponents control. Damage and effects that say "destroy" don't destroy it.)
E: [HA] core.try_protect single target (X=0): hexproof + indestructible on one creature

## Selesnya Signet {2} | Artifact /
O: {1}, {T}: Add {G}{W}.
E: [HA] core.producer: {1},{T}: {G}{W} = one net mana, needs another source

## Lush Portico  | Land — Forest Plains /
O: ({T}: Add {G} or {W}.)
This land enters tapped.
When this land enters, surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
E: [HA] core.enters_tapped | [HA] core.land_etb -> surveil 1 (bin a land with 6+ lands, or an uncastable card)

## Machinist's Arsenal {4}{W} | Artifact — Equipment /
O: Job select (When this Equipment enters, create a 1/1 colorless Hero creature token, then attach this to it.)
Equipped creature gets +2/+2 for each artifact you control and is an Artificer in addition to its other types.
Machina — Equip {4} ({4}: Attach to target creature you control. Equip only as a sorcery.)
E: [HA] sim_wakanda.on_enter Job select: 1/1 Hero token, attached | [HA] +2/+2 per artifact | [HA] Machina equip 4

## Mox Amber {0} | Legendary Artifact /
O: {T}: Add one mana of any color among legendary creatures and planeswalkers you control.
E: [HA] core.sources: colours among our legendary creatures/planeswalkers only; none -> no mana

## Mox Opal {0} | Legendary Artifact /
O: Metalcraft — {T}: Add one mana of any color. Activate only if you control three or more artifacts.
E: [HA] core.sources: only with 3+ artifacts

## Nature's Lore {1}{G} | Sorcery /
O: Search your library for a Forest card, put that card onto the battlefield, then shuffle.
E: [HA] core.put_lands types=Forest, untapped

## Nature's Rhythm {X}{G}{G} | Sorcery /
O: Search your library for a creature card with mana value X or less, put it onto the battlefield, then shuffle.
Harmonize {X}{G}{G}{G}{G} (You may cast this card from your graveyard for its harmonize cost. You may tap a creature you control to reduce that cost by an amount of generic mana equal to its power. Then exile this spell.)
E: [HA] sim_wakanda.resolve: X=2 creature onto the battlefield | [HA] base.harmonize from the graveyard

## Open the Armory {1}{W} | Sorcery /
O: Search your library for an Aura or Equipment card, reveal it, put it into your hand, then shuffle.
E: [HA] sim_wakanda.resolve -> eq_pick (Auras: none in the list)

## Reprieve {1}{W} | Instant /
O: Return target spell to its owner's hand.
Draw a card.
E: [HA] the wipe / removal goes back to hand: recast two turns later | [HA] draw a card

## Hero's Heirloom {2} | Artifact — Equipment /
O: Equipped creature gets +2/+1.
As long as equipped creature is legendary, it has trample and haste.
Equip {2}
E: [HA] +2/+1 | [HA] trample and haste only on a legendary creature | [HA] equip 2

## Puresteel Paladin {W}{W} | Creature — Human Knight 2/2
O: Whenever an Equipment you control enters, you may draw a card.
Metalcraft — Equipment you control have equip {0} as long as you control three or more artifacts.
E: [HA] sim_wakanda.on_enter: Equipment enters -> draw | [HA] equip {0} with 3+ artifacts

## Rogue's Passage  | Land /
O: {T}: Add {C}.
{4}, {T}: Target creature can't be blocked this turn.
E: [HA] core.sources: C | [HA] sim_wakanda.one_combat: {4},T when blockers exist and the lead is not evasive

## Shadowspear {1} | Legendary Artifact — Equipment /
O: Equipped creature gets +1/+1 and has trample and lifelink.
{1}: Permanents your opponents control lose hexproof and indestructible until end of turn.
Equip {2}
E: [HA] +1/+1 trample lifelink | [HA] pod.can_strip / best_threat / answer: {1} - Purphoros (the only indestructible opponent permanent in the model) loses indestructible so our destroy effect hits it; {1} paid; opponents have no hexproof in the model | [HA] equip 2

## Cosmic Cube {5} | Artifact /
O: Ward {2}
Whenever you attack, look at the top six cards of your library. You may cast a spell from among them with mana value less than or equal to the greatest power among attacking creatures you control without paying its mana cost. Put the rest on the bottom of your library in a random order.
E: [MO]  ward 2 is not charged: opponents' removal at it pays no ward (conservative) | [HA] whenever we attack: cast a spell from the top six (mana value <= biggest attacker power) free; rest to the bottom

## Swiftfoot Boots {2} | Artifact — Equipment /
O: Equipped creature has hexproof and haste. (It can't be the target of spells or abilities your opponents control. It can attack and {T} no matter when it came under your control.)
Equip {1} ({1}: Attach to target creature you control. Equip only as a sorcery.)
E: [HA] hexproof (commander shield, opponent-model share of targeted removal) and haste targeted share of removal is an opponent-model parameter | [HA] equip 1

## Sol Ring {1} | Artifact /
O: {T}: Add {C}{C}.
E: [HA] core.producer: {C}{C}

## Cloud, Midgar Mercenary {W}{W} | Legendary Creature — Human Soldier Mercenary 2/1
O: When Cloud enters, search your library for an Equipment card, reveal it, put it into your hand, then shuffle.
As long as Cloud is equipped, if a triggered ability of Cloud or an Equipment attached to it triggers, that ability triggers an additional time.
E: [HA] core shared ETB tutor: one Equipment | [HA] sim_wakanda.trig_n: equipped Cloud doubles Equipment/own triggers (Genji, Gauntlets, Omnitool)

## Steelshaper's Gift {W} | Sorcery /
O: Search your library for an Equipment card, reveal that card, put it into your hand, then shuffle.
E: [HA] sim_wakanda.resolve -> eq_pick (Genji first)

## Stoneforge Mystic {1}{W} | Creature — Kor Artificer 1/2
O: When this creature enters, you may search your library for an Equipment card, reveal it, put it into your hand, then shuffle.
{1}{W}, {T}: You may put an Equipment card from your hand onto the battlefield.
E: [HA] sim_wakanda.on_enter: exactly one Equipment (the shared rule is skipped) | [HA] sim_wakanda.abilities: {1}{W},T: an Equipment of mv 3+ from hand onto the battlefield

## Sigarda's Aid {W} | Enchantment /
O: You may cast Aura and Equipment spells as though they had flash.
Whenever an Equipment you control enters, you may attach it to target creature you control.
E: [HA] flash permission declined: Equipment are cast in the main phase (legal) | [HA] sim_wakanda.on_enter: attach on entering

## Flare of Fortitude {2}{W}{W} | Instant /
O: You may sacrifice a nontoken white creature rather than pay this spell's mana cost.
Until end of turn, your life total can't change, and permanents you control gain hexproof and indestructible.
E: [HA] core.try_protect: alternative cost - sacrifice a nontoken white creature | [MO] core.try_protect 'your life total can't change' is not applied (conservative: opponents do damage us in the pod model, so Flare is slightly undervalued); hexproof+indestructible part executed

## Sunpetal Grove  | Land /
O: This land enters tapped unless you control a Forest or a Plains.
{T}: Add {G} or {W}.
E: [HA] core.enters_tapped: tapped unless we control a Forest or a Plains | [HA] core.sources: G or W

## All That Glitters {1}{W} | Enchantment — Aura /
O: Enchant creature
Enchanted creature gets +1/+1 for each artifact and/or enchantment you control.
E: [HA] enchant creature we control (the carrier) | [HA] +1/+1 per artifact and/or enchantment we control

## Idyllic Tutor {2}{W} | Sorcery /
O: Search your library for an enchantment card, reveal it, put it into your hand, then shuffle.
E: [HA] an enchantment to hand: Super State, then All That Glitters, Sylvan Library, Rancor

## Sword of Light and Shadow {3} | Artifact — Equipment /
O: Equipped creature gets +2/+2 and has protection from white and from black.
Whenever equipped creature deals combat damage to a player, you gain 3 life and you may return up to one target creature card from your graveyard to your hand.
Equip {2}
E: [HA] eqinfo +2/+2; pod.shielded: protection from white and black | [HA] sim_wakanda.damage_triggers: gain 3; best creature card from graveyard to hand | [HA] sim_wakanda.equip_cost / eqinfo: printed equip cost

## Sylvan Tutor {G} | Sorcery /
O: Search your library for a creature card, reveal it, then shuffle and put that card on top.
E: [HA] sim_wakanda.resolve -> creature to the top

## Talisman of Unity {2} | Artifact /
O: {T}: Add {C}.
{T}: Add {G} or {W}. This artifact deals 1 damage to you.
E: [HA] core.producer | [HA] core.pain: 1 damage only for coloured mana

## Tamiyo's Safekeeping {G} | Instant /
O: Target permanent you control gains hexproof and indestructible until end of turn. You gain 2 life. (A permanent with hexproof and indestructible can't be the target of spells or abilities your opponents control. Damage and effects that say "destroy" don't destroy it.)
E: [HA] core.try_protect single target + gain 2 life

## Temple Garden  | Land — Forest Plains /
O: ({T}: Add {G} or {W}.)
As this land enters, you may pay 2 life. If you don't, it enters tapped.
E: [HA] core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped

## Tezzeret, Cruel Captain {3} | Legendary Planeswalker — Tezzeret /
O: Whenever an artifact you control enters, put a loyalty counter on Tezzeret.
0: Untap target artifact or creature. If it's an artifact creature, put a +1/+1 counter on it.
−3: Search your library for an artifact card with mana value 1 or less, reveal it, put it into your hand, then shuffle.
−7: You get an emblem with "At the beginning of combat on your turn, put three +1/+1 counters on target artifact you control. If it's not a creature, it becomes a 0/0 Robot artifact creature."
E: [HA] sim_wakanda.on_enter: +1 loyalty per artifact entering | [HA] sim_wakanda.tez_untap: 0 untaps our best tapped mana rock | [HA] sim_wakanda.on_enter: -3 right away (artifact of mana value 1 or less) | [HA] sim_wakanda.tez_emblem at 7 loyalty

## The Great Mound  | Land /
O: {T}: Add {C}.
{3}, {T}: Create a tapped Vibranium token. (It's an artifact with indestructible and "{T}: Add {C}. This mana can't be spent to cast a nonartifact spell.")
{6}, {T}: Draw a card.
E: [HA] core.sources: C | [HA] sim_wakanda.spare: {3},T -> tapped Vibranium with 4+ spare | [HA] pilot declines {6},T draw (always worse than the {3} Vibranium line for this deck at the mana the pilot has spare) reopen if late-game card flow becomes the bottleneck

## The One Ring {4} | Legendary Artifact /
O: Indestructible
When The One Ring enters, if you cast it, you gain protection from everything until your next turn.
At the beginning of your upkeep, you lose 1 life for each burden counter on The One Ring.
{T}: Put a burden counter on The One Ring, then draw a card for each burden counter on The One Ring.
E: [IN]  indestructible: the model has no destroy effect aimed at our artifacts (opponents remove creatures and Equipment only) - reopen if artifact removal is modelled | [HA] threats.hit_us: protection from everything until our next turn - attacks and targeted damage at us prevented; each-opponent life loss still applies | [HA] sim_wakanda.upkeep: lose 1 life per burden counter | [HA] sim_wakanda.on_enter (the turn it enters) and upkeep: tap - burden +1, draw that many; stops before it would drop us to 8

## Thran Dynamo {4} | Artifact /
O: {T}: Add {C}{C}{C}.
E: [HA] core.producer: {C}{C}{C}

## Urza's Saga  | Enchantment Land — Urza's Saga /
O: (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I — This Saga gains "{T}: Add {C}."
II — This Saga gains "{2}, {T}: Create a 0/0 colorless Construct artifact creature token with 'This token gets +1/+1 for each artifact you control.'"
III — Search your library for an artifact card with mana cost {0} or {1}, put it onto the battlefield, then shuffle.
E: [HA] core.sources: C (chapter I on entering) | [HA] sim_wakanda.saga_construct: {2},T Construct, power = artifacts | [HA] sim_wakanda.abilities: chapter III fetch (mana cost {0}/{1} artifact) then the Saga leaves

## Sram, Senior Edificer {1}{W} | Legendary Creature — Dwarf Advisor 2/2
O: Whenever you cast an Aura, Equipment, or Vehicle spell, draw a card.
E: [HA] cast an Aura, Equipment or Vehicle: draw

## Kutzil, Malamet Exemplar {1}{G}{W} | Legendary Creature — Cat Warrior 3/3
O: Your opponents can't cast spells during your turn.
Whenever one or more creatures you control each with power greater than its base power deals combat damage to a player, draw a card.
E: [HA] pod.our_lock: opponents cast nothing during our turn - no counterspells, no instant removal, no combat answers, no combo responses | [HA] sim_wakanda.damage_triggers: the carrier connects with power above its base power - draw one per damage step (the lead attacker only: others understate it)

## Sword of Feast and Famine {3} | Artifact — Equipment /
O: Equipped creature gets +2/+2 and has protection from black and from green.
Whenever equipped creature deals combat damage to a player, that player discards a card and you untap all lands you control.
Equip {2}
E: [HA] eqinfo +2/+2; pod.shielded: protection from black and green | [HA] sim_wakanda.damage_triggers: that player discards (held answer first); untap all our lands | [HA] sim_wakanda.equip_cost / eqinfo: printed equip cost

## Windswept Heath  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Forest or Plains card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: 1 life, a Forest or Plains card (type match, nonbasics included), untapped, its own enters-tapped rule applies
