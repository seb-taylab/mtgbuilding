## Aesi, Tyrant of Gyre Strait {4}{G}{U} | Legendary Creature — Serpent 5/5
O: You may play an additional land on each of your turns.
Landfall — Whenever a land you control enters, you may draw a card.
E: [HA] sim_landfall.extra_drops: +1 land a turn (stacks) | [HA] sim_landfall.on_land: draw a card on every landfall (always taken)

## Search for Tomorrow {2}{G} | Sorcery /
O: Search your library for a basic land card, put it onto the battlefield, then shuffle.
Suspend 2—{G} (Rather than cast this card from your hand, you may pay {G} and exile it with two time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, you may cast it without paying its mana cost.)
E: [HA] base.resolve: a basic land onto the battlefield untapped | [IN]  suspend 2 for {G}: the pilot always hard-casts it (legal choice; understates it on turn 1) - reopen if suspend is modelled

## Ash Barrens  | Land /
O: {T}: Add {C}.
Basic landcycling {1} ({1}, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.)
E: [HA] core.sources: {C} | [IN]  basic landcycling {1}: the pilot always plays it as a land (legal choice; understates it slightly) - reopen if cycling is modelled

## Ashaya, Soul of the Wild {3}{G}{G} | Legendary Creature — Elemental */*
O: Ashaya's power and toughness are each equal to the number of lands you control.
Nontoken creatures you control are Forest lands in addition to their other types. (They're still affected by summoning sickness.)
E: [HA] sim_landfall.refresh: P/T = lands we control | [HA] sim_landfall.on_enter: nontoken creatures are Forest lands (counted, tap for G, a landfall when one enters)

## Augur of Autumn {1}{G}{G} | Creature — Human Druid 2/3
O: You may look at the top card of your library any time.
You may play lands from the top of your library.
Coven — As long as you control three or more creatures with different powers, you may cast creature spells from the top of your library.
E: [IN]  looking at the top card: the land rule below already uses it; no other choice depends on it | [HA] sim_landfall.land_drops: a land on top of the library is played from there | [IN]  coven - casting creature spells from the top: the pilot never does (legal; understates it) - reopen if the pilot learns it

## Avenger of Zendikar {5}{G}{G} | Creature — Elemental 5/5
O: When this creature enters, create a 0/1 green Plant creature token for each land you control.
Landfall — Whenever a land you control enters, you may put a +1/+1 counter on each Plant creature you control.
E: [HA] sim_landfall.on_enter: a 0/1 green Plant per land we control | [HA] sim_landfall.on_land: a +1/+1 counter on each Plant per landfall (always taken)

## Azusa, Lost but Seeking {2}{G} | Legendary Creature — Human Monk 1/2
O: You may play two additional lands on each of your turns.
E: [HA] sim_landfall.extra_drops: +2 land a turn (stacks)

## Beast Within {2}{G} | Instant /
O: Destroy target permanent. Its controller creates a 3/3 green Beast creature token.
E: [HA] pod.answer / window: destroys the opponents' best threat of any permanent type; its controller gets a 3/3 Beast (a body)

## Boseiju, Who Endures  | Legendary Land /
O: {T}: Add {G}.
Channel — {1}{G}, Discard this card: Destroy target artifact, enchantment, or nonbasic land an opponent controls. That player may search their library for a land card with a basic land type, put it onto the battlefield, then shuffle. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.land_colours: G | [IN]  channel: the pilot always plays it as a land (legal choice) - reopen: the pod model now has opponent artifacts / enchantments / nonbasic lands to target

## Botanical Sanctum  | Land /
O: This land enters tapped unless you control two or fewer other lands.
{T}: Add {G} or {U}.
E: [HA] core.enters_tapped: untapped with two or fewer other lands | [HA] core.land_colours: G or U

## Breeding Pool  | Land — Forest Island /
O: ({T}: Add {G} or {U}.)
As this land enters, you may pay 2 life. If you don't, it enters tapped.
E: [HA] core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped

## Burgeoning {G} | Enchantment /
O: Whenever an opponent plays a land, you may put a land card from your hand onto the battlefield.
E: [HA] sim_landfall.opp_land (pod.their_turns): each land an opponent plays, a land from our hand onto the battlefield, on their turn

## Castle Garenbrig  | Land /
O: This land enters tapped unless you control a Forest.
{T}: Add {G}.
{2}{G}{G}, {T}: Add six {G}. Spend this mana only to cast creature spells or activate abilities of creatures.
E: [HA] core.enters_tapped: untapped with a Forest | [HA] core.land_colours: G | [IN]  {2}{G}{G}, {T}: six {G} for creature spells / creature abilities: the pilot never activates it (understates it) - reopen if creature-only mana is modelled

## Coiling Oracle {G}{U} | Creature — Snake Elf Druid 1/1
O: When this creature enters, reveal the top card of your library. If it's a land card, put it onto the battlefield. Otherwise, put that card into your hand.
E: [HA] sim_landfall.on_enter: reveal the top card - a land onto the battlefield (landfall), anything else into hand

## Command Tower  | Land /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.land_colours: the commander's identity (G, U)

## Conduit of Worlds {2}{G}{G} | Artifact /
O: You may play lands from your graveyard.
{T}: Choose target nonland permanent card in your graveyard. If you haven't cast a spell this turn, you may cast that card. If you do, you can't cast additional spells this turn. Activate only as a sorcery.
E: [HA] sim_landfall.land_drops: with no land in hand, a fetch is played from the graveyard (two landfalls again); other graveyard lands are not replayed (understates it) | [IN]  {T}: cast a nonland permanent card from the graveyard: the pilot never activates it (understates it) - reopen if graveyard recasting is modelled

## See Beyond {1}{U} | Sorcery /
O: Draw two cards, then shuffle a card from your hand into your library.
E: [HA] sim_landfall.resolve: draw two, then our least useful card shuffled back (one card net)

## Craterhoof Behemoth {5}{G}{G}{G} | Creature — Beast 5/5
O: Haste
When this creature enters, creatures you control gain trample and get +X/+X until end of turn, where X is the number of creatures you control.
E: [HA] sim_landfall.on_enter: not summoning sick (haste) | [HA] sim_landfall.on_enter: +X/+X to our creatures (X = creatures we control) and trample (sim_landfall.kws; combat pushes trample damage past blockers)

## Crucible of Worlds {3} | Artifact /
O: You may play lands from your graveyard.
E: [HA] sim_landfall.land_drops: with no land in hand, a fetch is played from the graveyard (two landfalls again); other graveyard lands are not replayed (understates it)

## Cultivate {2}{G} | Sorcery /
O: Search your library for up to two basic land cards, reveal those cards, put one onto the battlefield tapped and the other into your hand, then shuffle.
E: [HA] base.resolve: one basic onto the battlefield tapped, the other into hand

## Dreamroot Cascade  | Land /
O: This land enters tapped unless you control two or more other lands.
{T}: Add {G} or {U}.
E: [HA] core.enters_tapped: untapped with two or more other lands | [HA] core.land_colours: G or U

## Dryad Arbor  | Land Creature — Forest Dryad 1/1
O: (This land isn't a spell, it's affected by summoning sickness, and it has "{T}: Add {G}.")
E: 

## Birds of Paradise {G} | Creature — Bird 0/1
O: Flying
{T}: Add one mana of any color.
E: [HA] base.evasive: flying | [HA] core.producer: any colour (here G or U), not while summoning sick

## Inspired Idea {2}{U} | Sorcery /
O: Cleave {3}{U}{U} (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Draw three cards. [Your maximum hand size is reduced by three for the rest of the game.]
E: [HA] sim_landfall.cost: cleaved for {3}{U}{U} when 5 mana is open and we have no Reliquary Tower | [HA] sim_landfall.resolve / core.cleanup: draw three; uncleaved, our maximum hand size is 3 lower for the rest of the game

## Evolving Wilds  | Land /
O: {T}, Sacrifice this land: Search your library for a basic land card, put it onto the battlefield tapped, then shuffle.
E: [HA] core.fetch_crack: a basic land onto the battlefield tapped, no life; two landfalls

## Exploration {G} | Enchantment /
O: You may play an additional land on each of your turns.
E: [HA] sim_landfall.extra_drops: +1 land a turn (stacks)

## Field of the Dead  | Land /
O: This land enters tapped.
{T}: Add {C}.
Whenever this land or another land you control enters, if you control seven or more lands with different names, create a 2/2 black Zombie creature token.
E: [HA] core.enters_tapped: always tapped | [HA] core.sources: {C} | [HA] sim_landfall.on_land: a 2/2 Zombie per land entering once we control seven or more lands with different names

## Finale of Devastation {X}{G}{G} | Sorcery /
O: Search your library and/or graveyard for a creature card with mana value X or less and put it onto the battlefield. If you search your library this way, shuffle. If X is 10 or more, creatures you control get +X/+X and gain haste until end of turn.
E: [HA] sim_landfall.cost / resolve: X = 7 or 8 paid, from the library; the X 10+ pump is never reached (understates it)

## Flooded Strand  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Plains or Island card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Genesis Wave {X}{G}{G}{G} | Sorcery /
O: Reveal the top X cards of your library. You may put any number of permanent cards with mana value X or less from among them onto the battlefield. Then put all cards revealed this way that weren't put onto the battlefield into your graveyard.
E: [HA] sim_landfall.cost / resolve: X paid from our mana; of the top X, every permanent with mana value X or less onto the battlefield (lands give landfall), the rest to the graveyard

## Green Sun's Zenith {X}{G} | Sorcery /
O: Search your library for a green creature card with mana value X or less, put it onto the battlefield, then shuffle. Shuffle Green Sun's Zenith into its owner's library.
E: [HA] sim_landfall.cost / resolve: X = 7 (Avenger) or 8 (Craterhoof) paid; the creature onto the battlefield. It goes to the graveyard instead of shuffling back (understates it)

## Growth Spiral {G}{U} | Instant /
O: Draw a card. You may put a land card from your hand onto the battlefield.
E: [HA] sim_landfall.resolve: draw a card, then a land from hand onto the battlefield

## Harrow {2}{G} | Instant /
O: As an additional cost to cast this spell, sacrifice a land.
Search your library for up to two basic land cards, put them onto the battlefield, then shuffle.
E: [HA] base.resolve: a land is sacrificed first (a tapped one, the least useful) | [HA] base.resolve: two basics onto the battlefield untapped (two landfalls)

## Heroic Intervention {1}{G} | Instant /
O: Permanents you control gain hexproof and indestructible until end of turn.
E: [HA] pod.respond: hexproof + indestructible - stops targeted removal (exile too, via hexproof) and destroy wipes; not exile / -X/-X wipes

## Hinterland Harbor  | Land /
O: This land enters tapped unless you control a Forest or an Island.
{T}: Add {G} or {U}.
E: [HA] core.enters_tapped: untapped if we control a land with the Forest or Island type | [HA] core.land_colours: G or U

## Manglehorn {2}{G} | Creature — Beast 2/2
O: When this creature enters, you may destroy target artifact.
Artifacts your opponents control enter tapped.
E: [HA] sim_landfall.on_enter -> core.control_shot: destroys their best artifact threat if there is one ('may') | [HA] threats.Opp.resolve / mana: their artifacts enter tapped - a new rock gives no mana that turn

## Simic Charm {G}{U} | Instant /
O: Choose one —
• Target creature gets +3/+3 until end of turn.
• Permanents you control gain hexproof until end of turn.
• Return target creature to its owner's hand.
E: [IN]  choose one: the pilot only ever chooses the hexproof mode | [IN]  +3/+3 mode never chosen (understates it) | [HA] pod.respond: permanents we control gain hexproof - stops targeted removal, not wipes | [IN]  bounce mode never chosen (understates it)

## Kodama's Reach {2}{G} | Sorcery — Arcane /
O: Search your library for up to two basic land cards, reveal those cards, put one onto the battlefield tapped and the other into your hand, then shuffle.
E: [HA] base.resolve: one basic onto the battlefield tapped, the other into hand

## Arcane Signet {2} | Artifact /
O: {T}: Add one mana of any color in your commander's color identity.
E: [HA] core.producer: any colour of the commander's identity (G, U)

## Otawara, Soaring City  | Legendary Land /
O: {T}: Add {U}.
Channel — {3}{U}, Discard this card: Return target artifact, creature, enchantment, or planeswalker to its owner's hand. This ability costs {1} less to activate for each legendary creature you control.
E: [HA] core.land_colours: U | [IN]  channel: the pilot always plays it as a land (legal choice) - reopen if bounce of an opponent piece is modelled for this deck

## Lotus Cobra {1}{G} | Creature — Snake 2/1
O: Landfall — Whenever a land you control enters, add one mana of any color.
E: [HA] sim_landfall.on_land: one mana of any colour per landfall (a temporary Treasure that is gone at the end of the turn - ours or theirs)

## Lumra, Bellow of the Woods {4}{G}{G} | Legendary Creature — Elemental Bear */*
O: Reach, vigilance
Lumra's power and toughness are each equal to the number of lands you control.
When Lumra enters, mill four cards. Then return all land cards from your graveyard to the battlefield tapped.
E: [HA] sim_landfall.kws: reach (blocks fliers in pod.swing_us), vigilance (does not tap to attack) | [HA] sim_landfall.refresh: P/T = lands we control | [HA] sim_landfall.on_enter: mill four, then every land card in the graveyard onto the battlefield tapped (a landfall each)

## Lórien Revealed {3}{U}{U} | Sorcery /
O: Draw three cards.
Islandcycling {1} ({1}, Discard this card: Search your library for an Island card, reveal it, put it into your hand, then shuffle.)
E: [HA] base.draw_n: draw three | [IN]  islandcycling {1}: the pilot always hard-casts it (legal; understates it early) - reopen if cycling is modelled

## Misty Rainforest  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Forest or Island card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Natural Order {2}{G}{G} | Sorcery /
O: As an additional cost to cast this spell, sacrifice a green creature.
Search your library for a green creature card, put it onto the battlefield, then shuffle.
E: [HA] sim_landfall.resolve: sacrifices our least useful green creature (a token first); not cast without one | [HA] sim_landfall.resolve: Craterhoof when it kills, else Avenger, onto the battlefield

## Nissa, Resurgent Animist {2}{G} | Legendary Creature — Elf Scout 3/3
O: Landfall — Whenever a land you control enters, add one mana of any color. Then if this is the second time this ability has resolved this turn, reveal cards from the top of your library until you reveal an Elf or Elemental card. Put that card into your hand and the rest on the bottom of your library in a random order.
E: [HA] sim_landfall.on_land: one mana per landfall; on the second this turn, reveal until an Elf or Elemental, it to hand, the rest to the bottom

## Oracle of Mul Daya {3}{G} | Creature — Elf Shaman 2/2
O: You may play an additional land on each of your turns.
Play with the top card of your library revealed.
You may play lands from the top of your library.
E: [HA] sim_landfall.extra_drops: +1 land a turn (stacks) | [IN]  revealing the top card only informs the opponents - the pod model has no hidden-information play | [HA] sim_landfall.land_drops: a land on top of the library is played from there

## Polluted Delta  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for an Island or Swamp card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Rampant Growth {1}{G} | Sorcery /
O: Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle.
E: [HA] base.resolve: a basic land onto the battlefield tapped (one landfall)

## Ramunap Excavator {2}{G} | Creature — Snake Cleric 2/3
O: You may play lands from your graveyard.
E: [HA] sim_landfall.land_drops: with no land in hand, a fetch is played from the graveyard (two landfalls again); other graveyard lands are not replayed (understates it)

## Caravan Vigil {G} | Sorcery /
O: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.
Morbid — You may put that card onto the battlefield instead of putting it into your hand if a creature died this turn.
E: [HA] base.resolve: a basic land into hand | [HA] base.resolve: onto the battlefield instead if a creature died this turn (core.died_T)

## Rejuvenating Springs  | Land /
O: This land enters tapped unless you have two or more opponents.
{T}: Add {G} or {U}.
E: [HA] core.enters_tapped: three opponents here - always untapped | [HA] core.land_colours: G or U

## Scourge of Fleets {5}{U}{U} | Creature — Kraken 6/6
O: When this creature enters, return each creature your opponents control with toughness X or less to its owner's hand, where X is the number of Islands you control.
E: [HA] sim_landfall.on_enter: every opponent creature with toughness <= our Islands back to hand (commanders too, recast at the same cost); their tokens vanish

## Roiling Regrowth {2}{G} | Instant /
O: Sacrifice a land. Search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle.
E: [HA] base.resolve: sacrifice a land, then two basics onto the battlefield tapped

## Sakura-Tribe Elder {1}{G} | Creature — Snake Shaman 1/1
O: Sacrifice this creature: Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle.
E: [HA] sim_landfall.on_enter: sacrificed at once for a basic land, tapped (legal; it never chump-blocks first - understates it)

## Scalding Tarn  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for an Island or Mountain card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Scute Swarm {2}{G} | Creature — Insect 1/1
O: Landfall — Whenever a land you control enters, create a 1/1 green Insect creature token. If you control six or more lands, create a token that's a copy of this creature instead.
E: [HA] sim_landfall.on_land: a 1/1 Insect per landfall; with six or more lands a copy of Scute Swarm instead (copies trigger too; capped at 400 for run time)

## Shifting Woodland  | Land /
O: This land enters tapped unless you control a Forest.
{T}: Add {G}.
Delirium — {2}{G}{G}: This land becomes a copy of target permanent card in your graveyard until end of turn. Activate only if there are four or more card types among cards in your graveyard.
E: [HA] core.enters_tapped: untapped with a Forest | [HA] core.land_colours: G | [IN]  delirium copy ability: the pilot never activates it (understates it) - reopen if graveyard card types are tracked

## Simic Growth Chamber  | Land /
O: This land enters tapped.
When this land enters, return a land you control to its owner's hand.
{T}: Add {G}{U}.
E: [HA] core.enters_tapped: always tapped | [HA] core.land_etb: returns a land we control to hand - a tapped one first, else itself | [HA] core.sources: {G}{U} (two mana)

## Simic Signet {2} | Artifact /
O: {1}, {T}: Add {G}{U}.
E: [HA] core.producer / core.sources: {1}, {T}: {G}{U} - needs mana from another source, one net mana

## Sink into Stupor // Soporific Springs {1}{U}{U} | Instant // Land /
O: Return target spell or nonland permanent an opponent controls to its owner's hand.
//
As this land enters, you may pay 3 life. If you don't, it enters tapped.
{T}: Add {U}.
E: [IN]  the spell face is never cast: the pilot always plays this card as its land face (legal choice; understates it) - reopen if MDFC choice is modelled | [IN]  the face separator | [HA] core.enters_tapped: pay 3 life (turn 2+, 11+ life) or tapped | [HA] core.land_colours: {U}

## Sol Ring {1} | Artifact /
O: {T}: Add {C}{C}.
E: [HA] core.producer: {C}{C}

## Splendid Reclamation {3}{G} | Sorcery /
O: Return all land cards from your graveyard to the battlefield tapped.
E: [HA] sim_landfall.resolve: every land card in the graveyard onto the battlefield tapped, a landfall each

## Urban Evolution {3}{G}{U} | Sorcery /
O: Draw three cards. You may play an additional land this turn.
E: [HA] base.draw_n: draw three; base EXTRA_LAND: one more land drop this turn

## Sylvan Library {1}{G} | Enchantment /
O: At the beginning of your draw step, you may draw two additional cards. If you do, choose two cards in your hand drawn this turn. For each of those cards, pay 4 life or put the card on top of your library.
E: [HA] sim_landfall.upkeep: one extra card a turn for 4 life (the other one goes back) while life is above 20, up to turn 8

## Tatyova, Benthic Druid {3}{G}{U} | Legendary Creature — Merfolk Druid 3/3
O: Landfall — Whenever a land you control enters, you gain 1 life and draw a card.
E: [HA] sim_landfall.on_land: gain 1 life and draw a card per landfall

## Entish Restoration {2}{G} | Instant /
O: Sacrifice a land. Search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle. If you control a creature with power 4 or greater, instead search your library for up to three basic land cards, put them onto the battlefield tapped, then shuffle.
E: [HA] base.resolve: sacrifice a land, two basics tapped - three if we control a creature with power 4+

## Terramorphic Expanse  | Land /
O: {T}, Sacrifice this land: Search your library for a basic land card, put it onto the battlefield tapped, then shuffle.
E: [HA] core.fetch_crack: a basic land onto the battlefield tapped, no life; two landfalls

## Prismatic Vista  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a basic land card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, a basic land untapped; two landfalls

## Three Visits {1}{G} | Sorcery /
O: Search your library for a Forest card, put it onto the battlefield, then shuffle.
E: [HA] sim_landfall.resolve: a Forest card onto the battlefield untapped

## Tireless Provisioner {2}{G} | Creature — Elf Scout 3/2
O: Landfall — Whenever a land you control enters, create a Food token or a Treasure token. (Food is an artifact with "{2}, {T}, Sacrifice this token: You gain 3 life." Treasure is an artifact with "{T}, Sacrifice this token: Add one mana of any color.")
E: [HA] sim_landfall.on_land: a Treasure per landfall (Food never chosen)

## Mistrise Village  | Land /
O: This land enters tapped unless you control a Mountain or a Forest.
{T}: Add {U}.
{U}, {T}: The next spell you cast this turn can't be countered.
E: [HA] core.enters_tapped: untapped with a Mountain or a Forest | [HA] core.land_colours: U | [IN]  {U}, {T}: the next spell can't be countered: the pilot never activates it (understates it against Y'shtola's counters) - reopen if the pilot learns to protect key spells

## Uro, Titan of Nature's Wrath {1}{G}{U} | Legendary Creature — Elder Giant 6/6
O: When Uro enters, sacrifice it unless it escaped.
Whenever Uro enters or attacks, you gain 3 life and draw a card, then you may put a land card from your hand onto the battlefield.
Escape—{G}{G}{U}{U}, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
E: [HA] sim_landfall.on_enter: sacrificed unless it escaped | [HA] sim_landfall.uro_trigger: on entering and on attacking - gain 3, draw a card (mandatory: it does not attack into an empty library), a land from hand onto the battlefield | [HA] sim_landfall.uro_escape: {G}{G}{U}{U}, exile five other graveyard cards (nonlands first) - cast from the graveyard after the main phase, it stays

## Predict {1}{U} | Instant /
O: Choose a card name, then target player mills a card. If a card with the chosen name was milled this way, you draw two cards. Otherwise, you draw a card.
E: [HA] sim_landfall.resolve: we target ourselves and mill our top card; with the top card visible (Oracle of Mul Daya / Augur) we named it - draw two; blind, draw one

## Verdant Catacombs  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Swamp or Forest card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Vineglimmer Snarl  | Land /
O: As this land enters, you may reveal a Forest or Island card from your hand. If you don't, this land enters tapped.
{T}: Add {G} or {U}.
E: [HA] core.enters_tapped: untapped if a Forest or Island card is in hand to reveal | [HA] core.land_colours: G or U

## Windswept Heath  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Forest or Plains card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls

## Wooded Foothills  | Land /
O: {T}, Pay 1 life, Sacrifice this land: Search your library for a Mountain or Forest card, put it onto the battlefield, then shuffle.
E: [HA] core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls
