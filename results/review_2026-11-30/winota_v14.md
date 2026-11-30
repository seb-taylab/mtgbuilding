## Winota, Joiner of Forces {2}{R}{W} | Legendary Creature — Human Warrior 4/4
O: Whenever a non-Human creature you control attacks, look at the top six cards of your library. You may put a Human creature card from among them onto the battlefield tapped and attacking. It gains indestructible until end of turn. Put the rest of the cards on the bottom of your library in a random order.
E: [HA] sim_winota.one_combat: each declared non-Human attacker (tokens included) -> winota_trigger: top six, best Human (HIT_RANK) onto the battlefield tapped, attacking, indestructible; rest to the bottom in random order; put-in Humans never "attack"

## Alseid of Life's Bounty {W} | Enchantment Creature — Nymph 1/1
O: Lifelink
{1}, Sacrifice this creature: Target creature or enchantment you control gains protection from the color of your choice until end of turn.
E: [HA] lifelink: sim_winota.v2_damage gains life when a lifelink creature connects | [HA] sim_winota.cmd_shield: sacrificed for protection once ~70%

## Angrath's Marauders {5}{R}{R} | Creature — Human Pirate 4/4
O: If a source you control would deal damage to a permanent or player, it deals double that damage to that permanent or player instead.
E: [HA] sim_winota.one_combat: combat damage x2 (mult)

## Archivist of Oghma {1}{W} | Creature — Halfling Cleric 2/2
O: Flash
Whenever an opponent searches their library, you gain 1 life and draw a card.
E: [IN]  flash: cast in our main phase | [HA] core.opponents_turns: opponents search about one round in two -> draw (abstract rate) rate assumed, not counted from their boards

## Archon of Emeria {2}{W} | Creature — Archon 2/3
O: Flying
Each player can't cast more than one spell each turn.
Nonbasic lands your opponents control enter tapped.
E: [HA] kws flying | [HA] pod.can_cast / threats.develop: each opponent one spell a turn; core.one_spell binds us | [HA] threats.land_drop: a nonbasic land they play enters tapped - one less mana that turn

## Arena of Glory  | Land /
O: This land enters tapped unless you control a Mountain.
{T}: Add {R}.
{R}, {T}, Exert this land: Add {R}{R}. If any of that mana is spent on a creature spell, it gains haste until end of turn. (An exerted permanent won't untap during your next untap step.)
E: [HA] core.enters_tapped: unless we control a Mountain | [HA] core.sources: {R} | [IN]  exert for {R}{R} with haste: the pilot does not exert (legal choice; slightly conservative). Reopen if a key hasty creature is ever short of mana

## Arid Mesa  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Mountain or Plains card, put it onto the battlefield, then shuffle.
E: [HA] core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise

## Battlefield Forge  | Land /
O: {T}: Add {C}.
{T}: Add {R} or {W}. This land deals 1 damage to you.
E: [HA] core.sources {C} | [HA] core.pain: 1 only for coloured mana; painless sources preferred

## Blade Historian {R/W}{R/W}{R/W}{R/W} | Creature — Human Cleric 2/3
O: Attacking creatures you control have double strike.
E: [HA] sim_winota: attacking creatures deal double (double strike)

## Bloodstained Mire  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Swamp or Mountain card, put it onto the battlefield, then shuffle.
E: [HA] core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise

## Boromir, Warden of the Tower {2}{W} | Legendary Creature — Human Soldier 3/3
O: Vigilance
Whenever an opponent casts a spell, if no mana was spent to cast it, counter that spell.
Sacrifice Boromir: Creatures you control gain indestructible until end of turn. The Ring tempts you.
E: [HA] vigilance: no tap on attack in the model (it never needs to block) | [HA] pod.counters: a free spell (Fierce Guardianship...) is countered | [HA] pod.respond: sacrificed - creatures gain indestructible (destroy wipes / removal); pod.respond: the Ring tempts us - Winota becomes Ring-bearer (legendary already; can't be blocked by greater power: their blockers are 1/1 tokens, so it rarely matters) HANDLED: pod.respond: sacrificed - creatures gain indestructible (destroy wipes / removal) | HANDLED: pod.respond: the Ring tempts us - Winota becomes Ring-bearer (legendary already; can't be blocked by greater power: their blockers are 1/1 tokens, so it rarely matters)

## Boros Signet {2} | Artifact /
O: {1}, {T}: Add {R}{W}.
E: [HA] core.producer: {1},T -> {R}{W} (net +1)

## Captain Jean-Luc Picard {2}{W} | Legendary Creature — Human Officer 2/3
O: Other creatures you control get +1/+1.
Whenever you cast a creature or Spacecraft spell, create a 1/1 red Officer creature token.
Tap seven untapped Officers you control: Search your library for a Spacecraft card, put it onto the battlefield with seven charge counters on it, then shuffle.
E: [HA] sim_winota.power: other creatures +1/+1 | [HA] sim_winota.resolve: casting a creature spell -> 1/1 Officer | [IN]  tap seven Officers for a Spacecraft: the deck has no Spacecraft card

## Captain of the Watch {4}{W}{W} | Creature — Human Soldier 3/3
O: Vigilance (Attacking doesn't cause this creature to tap.)
Other Soldier creatures you control get +1/+1 and have vigilance.
When this creature enters, create three 1/1 white Soldier creature tokens.
E: [HA] vigilance | [HA] sim_winota.power: other Soldiers +1/+1 | [HA] sim_winota.on_enter: three 1/1 Soldiers

## Cathar Commando {1}{W} | Creature — Human Soldier 3/1
O: Flash
{1}, Sacrifice this creature: Destroy target artifact or enchantment.
E: [IN]  flash: cast in our main phase (legal) | [HA] pod.window: {1}, sacrifice - destroy their best artifact/enchantment at instant speed (Impact Tremors, Coat of Arms, Altars, Propaganda)

## Cavern of Souls  | Land /
O: As this land enters, choose a creature type.
{T}: Add {C}.
{T}: Add one mana of any color. Spend this mana only to cast a creature spell of the chosen type, and that spell can't be countered.
E: [HA] Human chosen (sim_winota.CAVERN_TYPE) | [HA] core.land_colours: {C} | [HA] core.land_colours: any colour only while paying for a Human creature spell (base.main sets paying_for); base.countered: a Human creature spell can't be countered while Cavern of Souls is on the battlefield HANDLED: core.land_colours: any colour only while paying for a Human creature spell (base.main sets paying_for) | HANDLED: base.countered: a Human creature spell can't be countered while Cavern of Souls is on the battlefield

## Chrome Mox {0} | Artifact /
O: Imprint — When this artifact enters, you may exile a nonartifact, nonland card from your hand.
{T}: Add one mana of any of the exiled card's colors.
E: [HA] core: imprint the least useful nonartifact nonland card on entering (shared engine) | [HA] core.sources: that card's colours

## City of Brass  | Land /
O: Whenever this land becomes tapped, it deals 1 damage to you.
{T}: Add one mana of any color.
E: [HA] core.pain: 1 damage whenever tapped | [HA] core.sources: any colour

## City of Traitors  | Land /
O: When you play another land, sacrifice this land.
{T}: Add {C}{C}.
E: [HA] core.play_land: sacrificed when we play another land | [HA] core.sources {C}{C}

## Clifftop Retreat  | Land /
O: This land enters tapped unless you control a Mountain or a Plains.
{T}: Add {R} or {W}.
E: [HA] core.enters_tapped: unless a Mountain or a Plains | [HA] core.sources: R or W

## Combat Celebrant {2}{R} | Creature — Human Warrior 4/1
O: If this creature hasn't been exerted this turn, you may exert it as it attacks. When you do, untap all other creatures you control and after this phase, there is an additional combat phase. (An exerted creature won't untap during your next untap step.)
E: [HA] sim_winota.one_combat: only when declared, once a turn - untap all others and one more combat

## Command Tower  | Land /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.land_colours: commander identity R/W only

## Crookshank Kobolds {0} | Creature — Kobold 0/1
O: 
E: 

## Eidolon of Rhetoric {2}{W} | Enchantment Creature — Spirit 1/4
O: Each player can't cast more than one spell each turn.
E: [HA] pod.archon: each player one spell a turn (core.one_spell binds us)

## Eiganjo, Seat of the Empire  | Legendary Land /
O: {T}: Add {W}.
Channel — {2}{W}, Discard this card: It deals 4 damage to target attacking or blocking creature. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.sources: {W} | [IN]  channel (4 damage to an attacking or blocking creature): the pilot keeps Eiganjo as a land (legal choice). Reopen if their blockers become the bottleneck

## Esper Sentinel {W} | Artifact Creature — Human Soldier 1/1
O: Whenever an opponent casts their first noncreature spell each turn, draw a card unless that player pays {X}, where X is this creature's power.
E: [HA] pod.sentinel: their first noncreature spell each turn - we draw unless they pay {1} (about half the time)

## Flooded Strand  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Plains or Island card, put it onto the battlefield, then shuffle.
E: [HA] core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise

## Fíli and Kíli, Joyous {2}{R} | Legendary Creature — Dwarf Bard 3/3
O: Haste
{T}: Add {R}{R}. Spend this mana only to cast Dwarf, Equipment, and Saga spells.
E: [HA] core.enter: haste | [IN]  {T}: {R}{R} only for Dwarf / Equipment / Saga spells - the deck casts none (Urza's Saga is played as a land)

## Geist-Honored Monk {3}{W}{W} | Creature — Human Monk */*
O: Vigilance
Geist-Honored Monk's power and toughness are each equal to the number of creatures you control.
When this creature enters, create two 1/1 white Spirit creature tokens with flying.
E: [HA] vigilance: it never needs to block | [HA] sim_winota.power: power = creatures we control | [HA] sim_winota.on_enter: two 1/1 flying Spirits (non-Human attackers)

## Gemstone Caverns  | Legendary Land /
O: If this card is in your opening hand and you're not the starting player, you may begin the game with Gemstone Caverns on the battlefield with a luck counter on it. If you do, exile a card from your hand.
{T}: Add {C}. If Gemstone Caverns has a luck counter on it, instead add one mana of any color.
E: [HA] core.Game.__init__: in the opening hand and not the starting player (seat 2-4): starts on the battlefield with a luck counter, a card from hand exiled | [HA] core.land_colours: {C}; any colour only with the luck counter

## Gingerbrute {1} | Artifact Creature — Food Golem 1/1
O: Haste (This creature can attack and {T} as soon as it comes under your control.)
{1}: This creature can't be blocked this turn except by creatures with haste.
{2}, {T}, Sacrifice this creature: You gain 3 life.
E: [HA] core.enter: haste | [HA] sim_winota.kws: treated as unblockable ({1}: only haste creatures block it) | [IN]  {2},T,sacrifice: gain 3 life - not used

## Giver of Runes {W} | Creature — Kor Cleric 1/2
O: {T}: Another target creature you control gains protection from colorless or from the color of your choice until end of turn.
E: [HA] sim_winota.cmd_shield: protects Winota ~70%

## Goblin Matron {2}{R} | Creature — Goblin 1/1
O: When this creature enters, you may search your library for a Goblin card, reveal that card, put it into your hand, then shuffle.
E: [HA] base.generic_etb -> do_tutor: a Goblin card to hand

## Goblin Rabblemaster {2}{R} | Creature — Goblin Warrior 2/2
O: Other Goblin creatures you control attack each combat if able.
At the beginning of combat on your turn, create a 1/1 red Goblin creature token with haste.
Whenever this creature attacks, it gets +1/+0 until end of turn for each other attacking Goblin.
E: [HA] base.attackers: every able creature attacks each combat - other Goblins included | [HA] sim_winota.one_combat: hasty 1/1 Goblin each combat | [HA] sim_winota.power: +1/+0 per other attacking Goblin

## Goldnight Commander {3}{W} | Creature — Human Cleric Soldier 2/2
O: Whenever another creature you control enters, creatures you control get +1/+1 until end of turn.
E: [HA] sim_winota.goldnight: another creature enters -> our creatures +1/+1 until end of turn (tokens and Winota hits too)

## Greymond, Avacyn's Stalwart {2}{W}{W} | Legendary Creature — Human Soldier 3/4
O: As Greymond, Avacyn's Stalwart enters, choose two abilities from among first strike, vigilance, and lifelink.
Humans you control have each of the chosen abilities.
As long as you control four or more Humans, Humans you control get +2/+2.
E: [IN]  the two abilities are chosen as it enters: first strike and lifelink | [HA] sim_winota.v2_damage: Humans have lifelink (first strike only matters in blocks the model abstracts) | [HA] sim_winota.power: four or more Humans -> Humans +2/+2

## Hope of Ghirapur {1} | Legendary Artifact Creature — Thopter 1/1
O: Flying
Sacrifice Hope of Ghirapur: Until your next turn, target player who was dealt combat damage by Hope of Ghirapur this turn can't cast noncreature spells.
E: [HA] kws flying | [HA] sim_winota.v2_damage: after it connects on turn 5+, sacrificed - that player casts no noncreature spells until our next turn

## Howlsquad Heavy {2}{R} | Creature — Goblin Mercenary 2/3
O: Start your engines!
Other Goblins you control have haste.
At the beginning of combat on your turn, create a 1/1 red Goblin creature token. That token attacks this combat if able.
Max speed — {T}: Add {R} for each Goblin you control.
E: [HA] sim_winota.end_step: speed +1 once a turn when an opponent lost life during our turn (max 4) | [HA] core.enter: Goblins with haste is printed on it - tokens enter unsick in sim_winota | [HA] sim_winota.one_combat: a Goblin token each combat that attacks | [HA] sim_winota.max_speed: at speed 4, {T}: {R} per Goblin (this turn only) when there is something to cast

## Inspiring Vantage  | Land /
O: This land enters tapped unless you control two or fewer other lands.
{T}: Add {R} or {W}.
E: [HA] core.enters_tapped: tapped once we control three or more other lands | [HA] core.sources: R or W

## Khan, Despot by Design {4}{R} | Legendary Creature — Human Rogue 5/4
O: Trample
When Khan enters, he deals 1 damage to each opponent and each creature your opponents control.
E: [HA] kws trample (real blocks: trample through chumps) | [HA] sim_winota.on_enter: 1 damage to each opponent; their 1/1 tokens die (v2 boards); Winota skips him before the floor if the ping would eliminate

## Kira Nerys, Firebrand {1}{R}{W} | Legendary Creature — Bajoran Soldier 4/3
O: Trample
If a creature you control would enter while you control an attacking creature, instead it enters tapped and attacking.
Whenever another creature you control enters, it gets +1/+1 until end of turn.
E: [HA] kws trample | [HA] sim_winota.one_combat: creatures entering while we attack enter tapped and attacking (Myrel's Soldiers; Winota's Humans already do) | [HA] sim_winota.on_enter / on_token: another creature entering gets +1/+1

## Kobolds of Kher Keep {0} | Creature — Kobold 0/1
O: 
E: 

## Legion Loyalist {R} | Creature — Goblin Soldier 1/1
O: Haste
Battalion — Whenever this creature and at least two other creatures attack, creatures you control gain first strike and trample until end of turn and can't be blocked by creature tokens this turn.
E: [HA] core.enter: haste | [HA] sim_winota.v2_damage: battalion - first strike, trample, creature tokens can't block

## Legion Warboss {2}{R} | Creature — Goblin Soldier 2/2
O: Mentor (Whenever this creature attacks, put a +1/+1 counter on target attacking creature with lesser power.)
At the beginning of combat on your turn, create a 1/1 red Goblin creature token. That token gains haste until end of turn and attacks this combat if able.
E: [HA] sim_winota.one_combat: mentor - +1/+1 counter on an attacker with lesser power | [HA] sim_winota.one_combat: a hasty Goblin each combat that attacks

## Lena, Selfless Champion {4}{W}{W} | Legendary Creature — Human Knight 3/3
O: When Lena enters, create a 1/1 white Soldier creature token for each nontoken creature you control.
Sacrifice Lena: Creatures you control with power less than Lena's power gain indestructible until end of turn.
E: [HA] sim_winota.on_enter: a 1/1 Soldier for each nontoken creature | [HA] pod.respond: sacrificed against a destroy wipe - creatures with power less than 3 survive (Winota does not)

## Linvala, Keeper of Silence {2}{W}{W} | Legendary Creature — Angel 3/4
O: Flying
Activated abilities of creatures your opponents control can't be activated.
E: [HA] kws flying | [HA] threats: their creatures' activated abilities can't be activated (Krenko, Kiki-Jiki, creature sac outlets)

## Loyal Apprentice {1}{R} | Creature — Human Artificer 2/1
O: Haste
Lieutenant — At the beginning of combat on your turn, if you control your commander, create a 1/1 colorless Thopter artifact creature token with flying. That token gains haste until end of turn.
E: [HA] core.enter: haste | [HA] sim_winota.one_combat: a hasty 1/1 flying Thopter each combat while Winota is on the battlefield

## Marsh Flats  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Plains or Swamp card, put it onto the battlefield, then shuffle.
E: [HA] core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise

## Memnite {0} | Artifact Creature — Construct 1/1
O: 
E: 

## Mother of Runes {W} | Creature — Human Cleric 1/1
O: {T}: Target creature you control gains protection from the color of your choice until end of turn.
E: [HA] sim_winota.cmd_shield: protects Winota from a targeted answer ~70%

## Mox Amber {0} | Legendary Artifact /
O: {T}: Add one mana of any color among legendary creatures and planeswalkers you control.
E: [HA] core.sources: colours among our legendary creatures (Winota R/W); none without one

## Mox Opal {0} | Legendary Artifact /
O: Metalcraft — {T}: Add one mana of any color. Activate only if you control three or more artifacts.
E: [HA] core.sources: only with three or more artifacts

## Myrel, Shield of Argive {3}{W} | Legendary Creature — Human Soldier 3/4
O: During your turn, your opponents can't cast spells or activate abilities of artifacts, creatures, or enchantments.
Whenever Myrel attacks, create X 1/1 colorless Soldier artifact creature tokens, where X is the number of Soldiers you control.
E: [HA] pod.our_lock: during our turn they cast no spells (counters and combat answers off); creature/artifact abilities on our turn are not used by the pod model | [HA] sim_winota.one_combat: declared -> X 1/1 Soldier artifact tokens, X = Soldiers we control

## Ocelot Pride {W} | Creature — Cat 1/1
O: First strike, lifelink
Ascend (If you control ten or more permanents, you get the city's blessing for the rest of the game.)
At the beginning of your end step, if you gained life this turn, create a 1/1 white Cat creature token. Then if you have the city's blessing, for each token you control that entered this turn, create a token that's a copy of it.
E: [HA] kws first strike; lifelink gains life on connecting | [HA] core.generic_end_step: ascend - the city's blessing is kept once we control ten permanents | [HA] core.generic_end_step: life gained this turn -> a 1/1 Cat; with the city's blessing a copy of each token that entered this turn

## Ornithopter {0} | Artifact Creature — Thopter 0/2
O: Flying
E: [HA] kws flying

## Ethersworn Canonist {1}{W} | Artifact Creature — Human Cleric 2/2
O: Each player who has cast a nonartifact spell this turn can't cast additional nonartifact spells.
E: [HA] pod.noncre_cap / threats.develop: one nonartifact spell a turn for them; base.main: us too (our artifact creatures still flow)

## Phelia, Exuberant Shepherd {1}{W} | Legendary Creature — Dog 2/2
O: Flash
Whenever Phelia attacks, exile up to one other target nonland permanent. At the beginning of the next end step, return that card to the battlefield under its owner's control. If it entered under your control, put a +1/+1 counter on Phelia.
E: [IN]  flash: cast in our main phase | [HA] sim_winota.v2_damage: attacks -> one blocker of the defending opponent is exiled until end step; sim_winota.v2_damage / combat: no blocker to remove -> blink our best ETB creature; it returns at end step with a +1/+1 counter (ETB again) HANDLED: sim_winota.v2_damage: attacks -> one blocker of the defending opponent is exiled until end step | HANDLED: sim_winota.v2_damage / combat: no blocker to remove -> blink our best ETB creature; it returns at end step with a +1/+1 counter (ETB again)

## Phoenix Chick {R} | Creature — Phoenix 1/1
O: Flying, haste
This creature can't block.
Whenever you attack with three or more creatures, you may pay {R}{R}. If you do, return this card from your graveyard to the battlefield tapped and attacking with a +1/+1 counter on it.
E: [HA] flying, haste | [HA] threats: can't block - excluded from our blockers | [HA] sim_winota.one_combat: attacking with three or more, pay {R}{R}: back tapped and attacking with a +1/+1 counter

## Phyrexian Walker {0} | Artifact Creature — Phyrexian Construct 0/3
O: 
E: 

## Pilgrim of the Ages {2}{W} | Creature — Spirit 2/1
O: When this creature enters, you may search your library for a basic Plains card, reveal it, put it into your hand, then shuffle.
{6}: Return this card from your graveyard to your hand.
E: [HA] base.do_tutor: a basic Plains card to hand (basic only) | [IN]  {6}: return from graveyard - not used

## Professional Face-Breaker {2}{R} | Creature — Human Warrior 2/3
O: Menace
Whenever one or more creatures you control deal combat damage to a player, create a Treasure token.
Sacrifice a Treasure: Exile the top card of your library. You may play that card this turn.
E: [HA] menace (two blockers needed) | [HA] sim_winota.v2_damage: combat damage to a player -> a Treasure | [HA] sim_winota.facebreaker: second main - sacrifice a Treasure, play our top card if possible

## Quicksilver, Brash Blur {R} | Legendary Creature — Mutant Hero 1/1
O: If Quicksilver, Brash Blur is in your opening hand, you may begin the game with him on the battlefield.
Haste
Power-up — {4}{R}: Put a +1/+1 counter and a double strike counter on Quicksilver. (Activate each power-up ability only once. Reduce the cost by his mana cost if he entered this turn.)
E: [HA] sim_winota.setup: begins on the battlefield from the opening hand | [HA] core.enter: haste | [HA] sim_winota.main: power-up {4}{R} once with nothing better to cast -> +1/+1 and double strike

## Ragavan, Nimble Pilferer {R} | Legendary Creature — Monkey Pirate 2/1
O: Whenever Ragavan deals combat damage to a player, create a Treasure token and exile the top card of that player's library. Until end of turn, you may cast that card.
Dash {1}{R} (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.)
E: [HA] sim_winota.v2_damage: combat damage to a player -> a Treasure; sim_winota.ragavan_exile: their top card exiled (denied); cast after combat if its colours are ours and affordable (a creature joins us, removal hits their best threat) HANDLED: sim_winota.v2_damage: combat damage to a player -> a Treasure | HANDLED: sim_winota.ragavan_exile: their top card exiled (denied); cast after combat if its colours are ours and affordable (a creature joins us, removal hits their best threat) | [HA] sim_winota.dash: Dash {1}{R} when Winota is out - haste, attacks this turn (a Winota trigger), back to hand at end step; otherwise cast for {R} and stays

## Ranger-Captain of Eos {1}{W}{W} | Creature — Human Soldier Ranger 3/3
O: When this creature enters, you may search your library for a creature card with mana value 1 or less, reveal it, put it into your hand, then shuffle.
Sacrifice this creature: Your opponents can't cast noncreature spells this turn.
E: [HA] base.generic_etb -> do_tutor: creature with mana value 1 or less to hand | [HA] sim_winota.one_combat: sacrificed on the turn-6+ swing when we are the threat -> pod.our_lock (no noncreature spells)

## Raph & Leo, Sibling Rivals {1}{R/W}{R/W} | Legendary Creature — Mutant Ninja Turtle 2/4
O: Whenever Raph & Leo attack, if it's the first combat phase of the turn, untap one or two target attacking creatures. After this phase, there is an additional combat phase.
E: [HA] sim_winota.one_combat: declared in the first combat - untap one or two attackers (Winota first), one more combat

## Rograkh, Son of Rohgahh {0} | Legendary Creature — Kobold Warrior 0/1
O: First strike, menace, trample
Partner (You can have two commanders if both have partner.)
E: [HA] sim_winota.kws: first strike, menace (two blockers), trample | [IN]  partner: commander-only rule; Rograkh is in the 99

## Sacred Foundry  | Land — Mountain Plains /
O: ({T}: Add {R} or {W}.)
As this land enters, you may pay 2 life. If you don't, it enters tapped.
E: [HA] core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped; Mountain Plains types

## Scout's Warning {W} | Instant /
O: The next creature card you play this turn can be played as though it had flash.
Draw a card.
E: [IN]  the next creature card as though it had flash: our creatures are cast in our own main phase | [HA] base.resolve: draw a card

## Aurelia, the Warleader {2}{R}{R}{W}{W} | Legendary Creature — Angel 3/4
O: Flying, vigilance, haste
Whenever Aurelia attacks for the first time each turn, untap all creatures you control. After this phase, there is an additional combat phase.
E: [HA] flying (kws); vigilance - attacks without tapping (one_combat); haste (card keyword: never sick) | [HA] sim_winota.one_combat: first attack this turn - untap all our creatures, one more combat (combat chains extra combats)

## Signal Pest {1} | Artifact Creature — Pest 0/1
O: Battle cry (Whenever this creature attacks, each other attacking creature gets +1/+0 until end of turn.)
This creature can't be blocked except by creatures with flying or reach.
E: [HA] sim_winota.power: battle cry only when it attacks | [HA] sim_winota.kws: blockable only by fliers / reach

## Skrelv, Defector Mite {W} | Legendary Artifact Creature — Phyrexian Mite 1/1
O: Toxic 1 (Players dealt combat damage by this creature also get a poison counter.)
Skrelv can't block.
{W/P}, {T}: Choose a color. Another target creature you control gains toxic 1 and hexproof from that color until end of turn. It can't be blocked by creatures of that color this turn. ({W/P} can be paid with either {W} or 2 life.)
E: [HA] sim_winota.v2_damage: toxic 1 - a poison counter when it connects | [HA] threats.Krenko: our blockers exclude a creature that can't block | [HA] sim_winota.cmd_shield: hexproof from a colour for Winota ~70%

## Sokenzan, Crucible of Defiance  | Legendary Land /
O: {T}: Add {R}.
Channel — {3}{R}, Discard this card: Create two 1/1 colorless Spirit creature tokens. They gain haste until end of turn. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.sources: {R} | [HA] sim_winota.channel: {3}{R} less 1 per legendary creature, two hasty 1/1 Spirits (non-Humans: Winota triggers); used with Winota out and 4+ lands

## Sol Ring {1} | Artifact /
O: {T}: Add {C}{C}.
E: [HA] core.producer {C}{C}

## Karlach, Fury of Avernus {4}{R} | Legendary Creature — Tiefling Barbarian 5/4
O: Whenever you attack, if it's the first combat phase of the turn, untap all attacking creatures. They gain first strike until end of turn. After this phase, there is an additional combat phase.
Choose a Background (You can have a Background as a second commander.)
E: [HA] sim_winota.one_combat: we attack in the first combat - attackers untap, first strike until end of turn (fs_t, kws), one more combat | [IN]  Choose a Background: a commander-zone rule - Karlach is not our commander

## Bomat Courier {1} | Artifact Creature — Construct 1/1
O: Haste
Whenever this creature attacks, exile the top card of your library face down. (You can't look at it.)
{R}, Discard your hand, Sacrifice this creature: Put all cards exiled with this creature into their owners' hands.
E: [HA] core.enter: Haste keyword - attacks the turn it arrives (a Winota trigger) | [HA] sim_winota.one_combat: attacks - our top card exiled face down | [HA] sim_winota.bomat: second main, two+ exiled and a hand of one card or less - {R}, discard, sacrifice: the exiled cards to hand

## Spectator Seating  | Land /
O: This land enters tapped unless you have two or more opponents.
{T}: Add {R} or {W}.
E: [HA] core.enters_tapped: untapped (always three opponents) | [HA] core.sources: R or W

## Springleaf Drum {1} | Artifact /
O: {T}, Tap an untapped creature you control: Add one mana of any color.
E: [HA] core.sources: needs an untapped creature to tap; any colour

## Sunbaked Canyon  | Land /
O: {T}, Pay 1 life: Add {R} or {W}.
{1}, {T}, Sacrifice this land: Draw a card.
E: [HA] core.pain: pay 1 life every use | [IN]  {1},T,sacrifice: draw - the pilot keeps the land (legal choice). Reopen if late card flow matters

## Sundown Pass  | Land /
O: This land enters tapped unless you control two or more other lands.
{T}: Add {R} or {W}.
E: [HA] core.enters_tapped: tapped unless two or more other lands | [HA] core.sources: R or W

## Sunset Strikemaster {1}{R} | Creature — Human Monk 3/1
O: {T}: Add {R}.
{2}{R}, {T}, Sacrifice this creature: It deals 6 damage to target creature with flying.
E: [HA] core.producer {R} | [IN]  6 damage to a flier: the pilot keeps it as a mana dork (legal choice). Reopen if Faerie blockers stop Winota

## Talisman of Conviction {2} | Artifact /
O: {T}: Add {C}.
{T}: Add {R} or {W}. This artifact deals 1 damage to you.
E: [HA] core.producer {C} | [HA] core.pain: 1 for {R}/{W}

## Test of Conviction {1}{W} | Sorcery /
O: Choose one —
• Battle Stations — Put a +1/+1 counter on each creature you control.
• Begin Negotiations — Target opponent draws a card. You draw two cards.
E: [IN]  choose one: the pilot picks | [HA] sim_winota.resolve: four or more creatures -> a +1/+1 counter on each | [HA] sim_winota.resolve: otherwise draw two (an opponent draws one)

## Thalia, Guardian of Thraben {1}{W} | Legendary Creature — Human Soldier 2/1
O: First strike
Noncreature spells cost {1} more to cast.
E: [HA] kws first strike (real blocks) | [HA] pod.tax / threats.develop: their noncreature spells cost {1} more (ours too: base cost)

## Urza's Saga  | Enchantment Land — Urza's Saga /
O: (As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I — This Saga gains "{T}: Add {C}."
II — This Saga gains "{2}, {T}: Create a 0/0 colorless Construct artifact creature token with 'This token gets +1/+1 for each artifact you control.'"
III — Search your library for an artifact card with mana cost {0} or {1}, put it onto the battlefield, then shuffle.
E: [HA] core.sources {C} (chapter I) | [HA] sim_winota.saga: chapter II from its second turn - {2},T: a Construct (+1/+1 per artifact, itself included) | [HA] sim_winota.saga: chapter III - an artifact with mana cost {0}/{1} onto the battlefield (Sol Ring / Vault early, else Signal Pest...), the Saga sacrificed

## Voice of Victory {1}{W} | Creature — Human Bard 1/3
O: Mobilize 2 (Whenever this creature attacks, create two tapped and attacking 1/1 red Warrior creature tokens. Sacrifice them at the beginning of the next end step.)
Your opponents can't cast spells during your turn.
E: [HA] sim_winota.one_combat: declared -> two 1/1 Warriors tapped and attacking, sacrificed at end of combat | [HA] pod.our_lock: they cast no spells during our turn

## White Orchid Phantom {W}{W} | Creature — Spirit Knight 2/2
O: Flying, first strike
When this creature enters, destroy up to one target nonbasic land. Its controller may search their library for a basic land card, put it onto the battlefield tapped, then shuffle.
E: [HA] kws flying, first strike | [HA] sim_winota.on_enter: their nonbasic destroyed, a basic searched that enters tapped - one less mana on their next turn

## Windswept Heath  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Forest or Plains card, put it onto the battlefield, then shuffle.
E: [HA] core.play_land -> fetch_crack: pay 1 life, a land card of either named type (nonbasics with the type included), untapped unless its own rule says otherwise

## Yuffie, Materia Hunter {2}{R} | Legendary Creature — Human Ninja 3/3
O: Ninjutsu {1}{R} ({1}{R}, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
When Yuffie enters, gain control of target noncreature artifact for as long as you control Yuffie. Then you may attach an Equipment you control to Yuffie.
E: [IN]  ninjutsu: the pilot casts Yuffie normally (legal choice) | [IN] sim_winota.on_enter: gain control of their best noncreature artifact (Coat of Arms, an Altar, a rock) - v2 boards HANDLED: sim_winota.on_enter: gain control of their best noncreature artifact (Coat of Arms, an Altar, a rock) - v2 boards | INAPPLICABLE: attach an Equipment: the deck has no Equipment
