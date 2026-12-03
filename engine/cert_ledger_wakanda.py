"""Wakanda v9 certification ledger: one hand-written ruling per Oracle clause, the code that executes it, and the fixtures that prove it.
Written by reading each card's Oracle text first; fixtures carry the expected outcomes. Run: python3 cert_ledger_wakanda.py  -> ../cert/ledger_wakanda_v9.json
Status: HANDLED (code + passing fixtures) | INAPPLICABLE (written reason + reopen condition) | MODEL_LIMIT (executed or irrelevant to the
abstract opponent model; the model has nothing for it to act on - an opponent-model fitness blocker, not a card defect) | GAP."""
import json, os, sys
import core, cert
from core import card
DECK = '../decks/wakanda_v9'
INH = ['INH-landdrop', 'INH-sick', 'INH-pool-empties']
def H(where, fx, note=''): return {'status': 'HANDLED', 'where': where, 'fixtures': fx, 'note': note}
def IN(note): return {'status': 'INAPPLICABLE', 'note': note}
def ML(note, where='', fx=()): return {'status': 'MODEL_LIMIT', 'note': note, 'where': where, 'fixtures': list(fx)}
L = {}
RANK = {'GAP': 0, 'MODEL_LIMIT': 1, 'INAPPLICABLE': 2, 'HANDLED': 3}
def merge(parts):
    """Several rulings for the sentences of one Oracle line: the line takes the weakest status; every part is kept."""
    st = min((p['status'] for p in parts), key=lambda x: RANK[x])
    return {'status': st, 'where': '; '.join(p.get('where', '') for p in parts if p.get('where')), 'fixtures': sorted({f for p in parts for f in p.get('fixtures', [])}),
            'note': ' | '.join('%s: %s' % (p['status'], p.get('note') or p.get('where', '')) for p in parts), 'parts': parts}
def C(name, cls, roles, pilot, ufx, inter=(), inherent=None):
    want = cert.clauses(card(name)['text'])
    cls = [merge(c) if isinstance(c, list) else c for c in cls]
    if len(want) == 1 and len(cls) > 1: cls = [merge(cls)]               # one Oracle line holding several sentences: one clause, every part ruled
    assert len(want) == len(cls), (name, len(want), len(cls), want)
    e = {'oracle_hash': cert.ohash(name), 'clauses': [dict(text=t, **c) for t, c in zip(want, cls)],
         'usage': {'roles': roles, 'pilot': pilot, 'fixtures': list(ufx)}, 'interactions': [dict(x) for x in inter], 'adjudicator': 'Claude (same author as the engine - not independent)'}
    if inherent: e['inherent'] = inherent
    L[name] = e
def I(w, fx): return {'with': w, 'status': 'HANDLED', 'fixtures': fx}
LAND_ROLE = ['mana', 'land drop']
PILOT_LAND = 'base.land_drops: untapped lands first after turn 2, basics last'
# ------------------------------------------------------------------ commander
C('Bountiful Promenade', [H('core.enters_tapped: untapped - a 4-player table always has two or more opponents', ['E-promenade']), H('core.sources: {G} or {W}', ['E-promenade'])], LAND_ROLE, PILOT_LAND, ['E-promenade'])
C("T'Challa, the Black Panther",
  [H('sim_wakanda.on_enter (vib); one_combat: T\'Challa among the attackers (lead or not) -> vib', ['R-vibranium', 'C-tchalla-attack-vib', 'E-tchalla-attacks-not-lead']),
   H('sim_wakanda.main: artifact spell cast with mv>=4 -> +2 counters; end_step Chimil free casts count', ['C-tchalla-counters', 'C-tchalla-discover-counts'])],
  ['commander', 'primary carrier', 'mana (Vibranium)'], 'cast from turn 2 when affordable (mana for nonartifact spells only); carries every Equipment', ['C-tchalla-counters'],
  [I('Vibranium mana restriction', ['R-vibranium']), I('Chimil free cast counts as cast', ['C-tchalla-discover-counts']), I('Mox Amber colours', ['R-amber-tchalla']),
   I('Hero\'s Heirloom legendary bonus', ['E-heirloom-legendary']), I('Blackblade legendary equip', ['E-blackblade']), I('turn-6 hold-back of lethal damage', ['E-exoskeleton-infect-poison'])])
# ------------------------------------------------------------------ lands
C('Plains', [], LAND_ROLE, PILOT_LAND, ['L-basic-W'], [], inherent={'note': 'basic Plains: {T}: Add {W}', 'fixtures': ['L-basic-W'] + INH})
C('Forest', [], LAND_ROLE, PILOT_LAND, ['L-basic-G'], [I('Utopia Sprawl', ['R-sprawl']), I("Nature's Lore", ['T-lore'])], inherent={'note': 'basic Forest: {T}: Add {G}', 'fixtures': ['L-basic-G'] + INH})
C('Savannah', [], LAND_ROLE, PILOT_LAND, ['U-land-Savannah'], [I('fetch / Lore (Forest Plains types)', ['L-fetch', 'T-lore'])], inherent={'note': 'Forest Plains type line gives {G}/{W}', 'fixtures': ['L-savannah'] + INH})
C('Command Tower', [H('core.land_colours: commander colour identity only', ['L-tower'])], LAND_ROLE, PILOT_LAND, ['U-land-Command Tower'])
C('Ancient Den', [H('core.sources: land W; sim_wakanda.n_art counts artifact lands', ['L-artland-den'])], LAND_ROLE + ['artifact count'], PILOT_LAND, ['U-land-Ancient Den'], [I('metalcraft (Puresteel, Opal, Dispatch)', ['L-artland-den', 'R-opal-on'])])
C('Tree of Tales', [H('core.sources: land G; counts as artifact', ['L-artland-tree'])], LAND_ROLE + ['artifact count'], PILOT_LAND, ['U-land-Tree of Tales'])
C('Ancient Tomb', [H('core.sources (2 mana) + core.pain: 2 damage every use', ['L-tomb'])], LAND_ROLE, PILOT_LAND + '; its pain is paid from our life ledger', ['U-land-Ancient Tomb'])
C('Brushland', [H('core.sources', ['L-pain-generic-free']), H('core.pain: 1 damage only when it pays a coloured pip; payment prefers painless sources', ['L-pain-colour-1', 'L-pain-prefers-painless'])],
  LAND_ROLE, PILOT_LAND, ['U-land-Brushland'])
C('Horizon Canopy', [H('core.pain: Pay 1 life every use', ['L-canopy-life']), H('sim_wakanda.canopy: {1},T,sac: draw with 7+ lands', ['L-canopy-draw'])], LAND_ROLE + ['late card draw'], PILOT_LAND + '; cracked for a card once 7 lands are out', ['U-land-Horizon Canopy', 'L-canopy-draw'])
C('Temple Garden', [H('core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped', ['L-shock-early-tapped', 'L-shock-paid', 'L-fetch-shock'])], LAND_ROLE, PILOT_LAND, ['U-land-Temple Garden'], [I('Windswept Heath', ['L-fetch-shock'])],
  inherent={'note': 'Forest Plains type line gives {G}/{W}', 'fixtures': ['L-fetch-shock'] + INH})
C('Sunpetal Grove', [H('core.enters_tapped: tapped unless we control a Forest or a Plains', ['L-check-tapped', 'L-check-untapped']), H('core.sources: G or W', ['L-check-untapped'])], LAND_ROLE, PILOT_LAND, ['U-land-Sunpetal Grove'])
C('Lush Portico', [H('core.enters_tapped', ['L-portico']), H('core.land_etb -> surveil 1 (bin a land with 6+ lands, or an uncastable card)', ['L-portico'])], LAND_ROLE + ['card selection'], PILOT_LAND, ['U-land-Lush Portico'], [I('Forest Plains types for fetch / Lore', ['L-portico-types'])])
C('Windswept Heath', [H('core.fetch_crack: 1 life, a Forest or Plains card (type match, nonbasics included), untapped, its own enters-tapped rule applies', ['L-fetch', 'L-fetch-no-wrong-type', 'L-fetch-shock'])],
  LAND_ROLE + ['fixing'], PILOT_LAND + '; cracked at once for the colour we lack', ['U-land-Windswept Heath'])
C('Boseiju, Who Endures', [H('core.sources: G', ['L-boseiju']),
   H('pilot declines channel: Boseiju is always played as a land (legal choice; the opponent board is abstract so its target would be invented)', ['L-boseiju'], 'reopen if opponent artifacts/enchantments are modelled')],
  LAND_ROLE, PILOT_LAND, ['U-land-Boseiju, Who Endures'])
C('Eiganjo, Seat of the Empire', [H('core.sources: W', ['L-eiganjo']), H('pilot declines channel (no modelled attacking/blocking creature to target)', ['L-eiganjo'], 'reopen if opponent combat is modelled')],
  LAND_ROLE, PILOT_LAND, ['U-land-Eiganjo, Seat of the Empire'])
C("Rogue's Passage", [H('core.sources: C', ['L-passage']), H('sim_wakanda.one_combat: {4},T when blockers exist and the lead is not evasive', ['L-passage'])], LAND_ROLE + ['evasion'], PILOT_LAND, ["U-land-Rogue's Passage", 'L-passage'])
C('The Great Mound', [H('core.sources: C', ['L-mound']), H('sim_wakanda.spare: {3},T -> tapped Vibranium with 4+ spare', ['L-mound']),
   H('pilot declines {6},T draw (always worse than the {3} Vibranium line for this deck at the mana the pilot has spare)', ['L-mound'], 'reopen if late-game card flow becomes the bottleneck')],
  LAND_ROLE + ['Vibranium maker'], PILOT_LAND, ['U-land-The Great Mound'])
C("Inventors' Fair", [H('sim_wakanda.upkeep: 3+ artifacts -> gain 1', ['L-fair-life', 'L-fair-no-life']), H('core.sources: C', ['L-fair-tutor']),
   H('sim_wakanda.spare: {4},T,sac with 3+ artifacts -> Genji Glove to hand from turn 5', ['L-fair-tutor'])], LAND_ROLE + ['Genji tutor'], PILOT_LAND, ["U-land-Inventors' Fair", 'L-fair-tutor'])
C("Urza's Saga", [H('core.sources: C (chapter I on entering)', ['L-saga']), H('sim_wakanda.saga_construct: {2},T Construct, power = artifacts', ['L-saga']),
   H('sim_wakanda.abilities: chapter III fetch (mana cost {0}/{1} artifact) then the Saga leaves', ['L-saga'])], LAND_ROLE + ['artifact tutor', 'Construct bodies'], PILOT_LAND, ["U-land-Urza's Saga", 'L-saga'])
# ------------------------------------------------------------------ mana
ROCK = ['mana']
C('Sol Ring', [H('core.producer: {C}{C}', ['R-sol'])], ROCK + ['artifact count'], 'cast as early as possible', ['U-cast-Sol Ring'])
C('Thran Dynamo', [H('core.producer: {C}{C}{C}', ['R-dynamo'])], ROCK + ['T\'Challa counters (mv 4 artifact)'], 'cast as early as possible', ['U-cast-Thran Dynamo'], [I("T'Challa +2 counters", ['C-tchalla-counters']), I('Tezzeret untap', ['T-tezzeret'])])
C('Arcane Signet', [H('core.producer: commander identity G/W', ['R-arcane'])], ROCK, 'cast early', ['U-cast-Arcane Signet'])
C('Selesnya Signet', [H('core.producer: {1},{T}: {G}{W} = one net mana, needs another source', ['R-selesnya'])], ROCK, 'cast early', ['U-cast-Selesnya Signet'])
C('Fellwar Stone', [H("core.producer: only colours an opponent's land could make (OPP_COLOURS from the pod file: R,B,W,U) -> W", ['R-fellwar'], 'assumes the pod lists in pods/seb_pod.yaml')], ROCK, 'cast early', ['U-cast-Fellwar Stone'])
C('Talisman of Unity', [H('core.producer', ['R-talisman']), H('core.pain: 1 damage only for coloured mana', ['R-talisman'])], ROCK, 'cast early', ['U-cast-Talisman of Unity'])
C('Mox Opal', [H('core.sources: only with 3+ artifacts', ['R-opal-off', 'R-opal-on'])], ROCK + ['artifact count'], 'cast for free when it can be turned on, or for metalcraft', ['U-cast-Mox Opal'])
C('Mox Amber', [H('core.sources: colours among our legendary creatures/planeswalkers only; none -> no mana', ['R-amber-off', 'R-amber-tchalla', 'R-amber-cloud', 'R-amber-tezzeret'])], ROCK + ['artifact count'], 'cast for free (artifact count even when off)', ['U-cast-Mox Amber'])
C('Lotus Petal', [H('core.pay: sacrificed when its mana is spent; any colour', ['R-petal'])], ROCK + ['artifact count'], 'cast for free; spent when a cost needs it', ['U-cast-Lotus Petal'])
C('Birds of Paradise', [H('never attacks (DORKS); flying has no use for a mana dork in this model', ['R-birds'], 'reopen if the pilot ever needs a flying chump blocker'), H('core.producer: any colour, summoning sick', ['R-birds', 'INH-sick'])],
  ROCK + ['body for Beam me up'], 'cast early', ['U-cast-Birds of Paradise'], [I('Federation Resupply beam', ['T-federation-beam'])])
C('Utopia Sprawl', [H('sim_wakanda.resolve: needs a Forest we control', ['R-sprawl-needs-forest']), H('sim_wakanda.resolve: colour chosen = the one we have fewer sources of', ['R-sprawl']),
   H('core.sources: extra mana of that colour while its Forest is on the battlefield', ['R-sprawl', 'R-sprawl-forest-gone'])], ROCK, 'cast when a Forest is out', ['U-cast-Utopia Sprawl', 'R-sprawl-needs-forest'])
# ------------------------------------------------------------------ equipment
EQ_ROLE = ['Equipment']
C('Colossus Hammer', [H('sim_wakanda.EQP +10; kws drops flying', ['E-colossus']), H('sim_wakanda.equip_cost 8; Puresteel metalcraft 0', ['E-colossus-equip8', 'E-puresteel-free'])], EQ_ROLE + ['big damage'], 'cast; equipped when equip is free or affordable', ['U-cast-Colossus Hammer'],
  [I('Puresteel Paladin', ['E-puresteel-free']), I("Sigarda's Aid / Hammer of Nazahn free attach", ['E-sigarda', 'E-nazahn'])])
C('Genji Glove', [H('eqinfo kw double strike', ['E-genji']), H('sim_wakanda.one_combat: first combat untap + extra combat', ['E-genji', 'E-genji-second-combat-no-more']), H('equip 3', ['E-genji'])],
  EQ_ROLE + ['extra combat (key piece)'], 'every Equipment tutor fetches it first; cast and equipped before other Equipment', ['U-cast-Genji Glove'], [I('Cloud doubles it (two extra combats)', ['E-cloud-double'])])
C('Vibranium Strike Gauntlets', [H('flash declined (cast in main phase)', ['E-gauntlets']), H('eqinfo auto attach on entering', ['E-gauntlets']), H('+3/+0 trample; combat damage to a player draws', ['E-gauntlets']), H('equip 3', ['E-gauntlets'])],
  EQ_ROLE + ['card draw'], 'cast in main phase', ['U-cast-Vibranium Strike Gauntlets'], [I('Cloud doubles the draw', ['E-cloud-double-gauntlets'])])
C('Adaptive Omnitool', [H('eqinfo +1/+1 per artifact', ['E-omnitool']), H('sim_wakanda.one_combat: look at 6, artifact to hand, rest to the bottom at random', ['E-omnitool']), H('equip 3', ['E-omnitool'])],
  EQ_ROLE + ['card advantage'], 'cast; equipped', ['U-cast-Adaptive Omnitool'])
C('Hammer of Nazahn', [H('sim_wakanda.on_enter: it and later Equipment attach for free', ['E-nazahn']), H('+2/+0 indestructible', ['E-nazahn']), H('equip 4', ['E-nazahn'])], EQ_ROLE + ['free attach', 'protection'], 'cast; it attaches itself', ['U-cast-Hammer of Nazahn'])
C('Blackblade Reforged', [H('+1/+1 per land', ['E-blackblade']), H('equip legendary 3', ['E-blackblade']), H('equip 7 otherwise', ['E-blackblade'])], EQ_ROLE, 'cast; equipped to T\'Challa for 3', ['U-cast-Blackblade Reforged'])
C('O-Naginata', [H('equip_pass skips a carrier with power < 3', ['E-naginata']), H('+3/+0 trample', ['E-naginata']), H('equip 2', ['E-naginata'])], EQ_ROLE + ['trample'], 'cast; equipped once power is 3+', ['U-cast-O-Naginata'])
C("Hero's Heirloom", [H('+2/+1', ['E-heirloom-legendary', 'E-heirloom-nonlegendary']), H('trample and haste only on a legendary creature', ['E-heirloom-legendary', 'E-heirloom-nonlegendary']), H('equip 2', ['E-heirloom-legendary'])], EQ_ROLE + ['trample', 'haste'], 'cast; equipped', ["U-cast-Hero's Heirloom"])
C('Grafted Exoskeleton', [H('+2/+2 infect', ['E-exoskeleton', 'E-exoskeleton-infect-poison']), H('sim_wakanda.attach: moving it sacrifices the creature it leaves', ['E-exoskeleton']), H('equip 2', ['E-exoskeleton'])], EQ_ROLE + ['poison kill (secondary route)'], 'cast; equipped to the carrier', ['U-cast-Grafted Exoskeleton'])
C('Swiftfoot Boots', [H('hexproof (commander shield, opponent-model share of targeted removal) and haste', ['E-boots'], 'targeted share of removal is an opponent-model parameter'), H('equip 1', ['E-boots'])], EQ_ROLE + ['protection', 'haste'], 'cast; equipped', ['U-cast-Swiftfoot Boots'])
C("Conqueror's Flail", [H('sim_wakanda.n_colours: +1/+1 per colour among our permanents, counted live (mana costs; Germ black, Rhino green; Vibranium / Construct / Hero colourless)', ['E-flail', 'E-flail-colours-counted']), H('core.silence via sim_wakanda.attached: only while attached', ['E-flail-silence-attached-only']), H('equip 2', ['E-flail'])], EQ_ROLE + ['silence on our turn'], 'cast; equipped', ["U-cast-Conqueror's Flail"])
C('Rocket-Powered Goblin Glider', [IN('only cast from the graveyard via mayhem; the deck has no discard outlet and cleanup discards leave no window - reopen if a discard outlet is added'),
   H('+2/+0 flying haste', ['E-glider']), H('equip 2', ['E-glider']), IN('mayhem needs a discard this turn: no discard outlet in the list - reopen if one is added')], EQ_ROLE + ['evasion', 'haste'], 'cast from hand; equipped', ['U-cast-Rocket-Powered Goblin Glider'])
C("Machinist's Arsenal", [H('sim_wakanda.on_enter Job select: 1/1 Hero token, attached', ['E-arsenal-job']), H('+2/+2 per artifact', ['E-arsenal-job']), H('Machina equip 4', ['E-arsenal-job'])], EQ_ROLE + ['body', 'big damage'], 'cast; moved to the carrier', ["U-cast-Machinist's Arsenal"])
# ------------------------------------------------------------------ creatures
C('Puresteel Paladin', [H('sim_wakanda.on_enter: Equipment enters -> draw', ['E-puresteel-draw']), H('equip {0} with 3+ artifacts', ['E-puresteel-free'])], ['engine', 'card draw'], 'cast early', ['U-cast-Puresteel Paladin'])
C('Stoneforge Mystic', [H('sim_wakanda.on_enter: exactly one Equipment (the shared rule is skipped)', ['E-sfm-etb']), H('sim_wakanda.abilities: {1}{W},T: an Equipment of mv 3+ from hand onto the battlefield', ['E-sfm-put'])], ['tutor', 'cheat'], 'cast early', ['U-cast-Stoneforge Mystic'], [I('Federation Resupply beam re-buys it', ['T-federation-beam'])])
C('Cloud, Midgar Mercenary', [H('core shared ETB tutor: one Equipment', ['E-cloud-etb']), H('sim_wakanda.trig_n: equipped Cloud doubles Equipment/own triggers (Genji, Gauntlets, Omnitool)', ['E-cloud-double', 'E-cloud-double-gauntlets', 'E-cloud-unequipped-single'])],
  ['tutor', 'backup carrier'], 'cast early; carries Equipment when T\'Challa is gone', ['U-cast-Cloud, Midgar Mercenary'])
C('Brightglass Gearhulk', [H('kws: printed First strike / Trample; threats.block: trample spills over a chump; Krenko attacking us: a first-strike blocker kills its Goblin first', ['T-gearhulk', 'KW-first-strike-kws', 'V2-trample-through-chump', 'FS-block-saves', 'FS-block-too-small']),
   H('sim_wakanda.on_enter: up to two cards of mana value 1 or less', ['T-gearhulk'])], ['tutor', 'body'], 'cast when 4 colour-correct mana is up', ['U-cast-Brightglass Gearhulk'])
C('Stonehewer Giant', [H('kws: printed Vigilance; one_combat: a vigilant attacker does not tap, so it blocks Krenko on his turn', ['E-stonehewer', 'KW-vigilance-kws', 'KW-vigilance-attack', 'KW-no-vigilance-taps']), H('sim_wakanda.abilities: {1}{W},T: Equipment onto the battlefield attached', ['E-stonehewer'])], ['tutor'], 'cast; activated every turn', ['U-cast-Stonehewer Giant'])
# ------------------------------------------------------------------ tutors and ramp spells
C("Steelshaper's Gift", [H('sim_wakanda.resolve -> eq_pick (Genji first)', ['T-steelshaper'])], ['tutor'], 'cast early', ["U-cast-Steelshaper's Gift"])
C('Open the Armory', [H('sim_wakanda.resolve -> eq_pick (Auras: none in the list)', ['T-armory'])], ['tutor'], 'cast early', ['U-cast-Open the Armory'])
C('Federation Resupply', [H('base.do_tutor: Aura, Equipment or Spacecraft -> eq_pick', ['T-federation']), H('sim_wakanda.beam: {3}{W} from the graveyard, return a creature (an ETB tutor creature first), exiled after', ['T-federation-beam'])], ['tutor'], 'cast early; beamed back later', ['U-cast-Federation Resupply', 'T-federation-beam'])
C("Eladamri's Call", [H('sim_wakanda.resolve -> cre_pick to hand', ['T-eladamri'])], ['tutor'], 'cast in the main phase (an instant cast at sorcery speed is legal)', ["U-cast-Eladamri's Call"])
C('Worldly Tutor', [H('sim_wakanda.resolve -> creature to the top', ['T-worldly'])], ['tutor'], 'cast in main phase', ['U-cast-Worldly Tutor'])
C('Sylvan Tutor', [H('sim_wakanda.resolve -> creature to the top', ['T-sylvan'])], ['tutor'], 'cast early', ['U-cast-Sylvan Tutor'])
C('Chord of Calling', [H('convoke declined (legal); pilot pays X=2 with mana', ['T-chord']), H('sim_wakanda.resolve: a creature of mana value 2 or less onto the battlefield', ['T-chord'])], ['tutor'], 'cast in main phase with X=2', ['U-cast-Chord of Calling'])
C("Nature's Rhythm", [H('sim_wakanda.resolve: X=2 creature onto the battlefield', ['T-rhythm']), H('base.harmonize from the graveyard', ['T-rhythm-harmonize'])], ['tutor'], 'cast with X=2; harmonized later', ["U-cast-Nature's Rhythm", 'T-rhythm-harmonize'])
C("Nature's Lore", [H('core.put_lands types=Forest, untapped', ['T-lore'])], ['ramp'], 'cast early', ["U-cast-Nature's Lore"])
C('Caravan Vigil', [H('sim_wakanda.resolve: a basic land to hand', ['T-caravan-hand']), H('morbid: onto the battlefield if a creature died this turn (core.died_T)', ['T-caravan-morbid'])], ['ramp', 'land'], 'cast early', ['U-cast-Caravan Vigil'])
C('Harmonize', [H('base.resolve draw 3', ['D-harmonize'])], ['card draw'], 'cast when mana allows', ['U-cast-Harmonize'])
C('Tezzeret, Cruel Captain', [H('sim_wakanda.on_enter: +1 loyalty per artifact entering', ['T-tezzeret']), H('sim_wakanda.tez_untap: 0 untaps our best tapped mana rock', ['T-tezzeret']),
   H('sim_wakanda.on_enter: -3 right away (artifact of mana value 1 or less)', ['T-tezzeret']), H('sim_wakanda.tez_emblem at 7 loyalty', ['T-tez-emblem'])], ['tutor', 'mana'], 'cast; -3 at once, then 0 each turn', ['U-cast-Tezzeret, Cruel Captain'])
# ------------------------------------------------------------------ card flow
C('Sylvan Library', [H('sim_wakanda.draw_step_extra: draw 2 more; of the 3 drawn the 2 weakest are paid for (4 life) or put back - pays for one above 20 life', ['D-library-pay', 'D-library-low-life'])], ['card selection', 'card draw'], 'cast early', ['U-cast-Sylvan Library'])
C('The One Ring', [IN('indestructible: the model has no destroy effect aimed at our artifacts (opponents remove creatures and Equipment only) - reopen if artifact removal is modelled'),
   H('threats.hit_us: protection from everything until our next turn - attacks and targeted damage at us prevented; each-opponent life loss still applies', ['D-ring-protect', 'D-ring-loss-not-prevented']),
   H('sim_wakanda.upkeep: lose 1 life per burden counter', ['D-ring']), H('sim_wakanda.on_enter (the turn it enters) and upkeep: tap - burden +1, draw that many; stops before it would drop us to 8', ['D-ring', 'D-ring-stops'])], ['card draw'], 'cast; tapped every turn while life allows', ['U-cast-The One Ring'])
C('Chimil, the Inner Sun', [H("our spells can't be countered: pod.counters checks Chimil (Y'shtola's Counterspell, Fierce Guardianship, Rewind, Unwind)", ['POD-counter']),
   H('sim_wakanda.end_step: discover 5 - exile until nonland mv<=5, cast it free (instants to hand), rest to the bottom', ['X-chimil-discover', 'X-chimil-past-12', 'C-tchalla-discover-counts'])], ['card advantage'], 'cast when 6 mana', ['U-cast-Chimil, the Inner Sun'])
C("Sigarda's Aid", [H('flash permission declined: Equipment are cast in the main phase (legal)', ['E-sigarda']), H('sim_wakanda.on_enter: attach on entering', ['E-sigarda'])], ['free attach'], 'cast early', ["U-cast-Sigarda's Aid"])
# ------------------------------------------------------------------ protection, interaction
PROT = ['protection']
C('Heroic Intervention', [H('core.try_protect: hexproof + indestructible -> saves all from a destroy wipe and from targeted removal', ['P-heroic-wipe'])], PROT, 'held; used against a wipe or removal on T\'Challa', ['P-heroic-wipe'])
C('Flawless Maneuver', [H('core.try_protect: free while we control a commander', ['P-flawless-free']), H('indestructible for our creatures', ['P-flawless-free'])], PROT, 'held', ['P-flawless-free'])
C('Reverent Mantra', [H('core.try_protect: pitch a white card', ['P-mantra-target']), H('protection from a colour: saves from targeted removal of that colour, NOT from destroy-all wipes', ['P-mantra-not-wipe', 'P-mantra-target'], 'colour of the removal assumed known when cast (opponent model)')], PROT, 'held', ['P-mantra-target'])
C("Tyvar's Stand", [H('core.try_protect single target (X=0): hexproof + indestructible on one creature', ['P-tyvar'])], PROT, 'held', ['P-tyvar'])
C("Loran's Escape", [H('core.try_protect single target -> keeps the carrier through a wipe; scry 1', ['P-loran-one', 'P-wipe-keeps-carrier'])], PROT, 'held', ['P-loran-one'])
C("Tamiyo's Safekeeping", [H('core.try_protect single target + gain 2 life', ['P-tamiyo-life'])], PROT, 'held', ['P-tamiyo-life'])
C('Invisible Force Field', [H('core.try_protect: up to four creatures survive a wipe (wipe_keep n=4)', ['P-forcefield-rebound', 'P-wipe-keeps-carrier']), H('rebound: exiled, cast free next upkeep -> indestructible this turn (core.shield_T)', ['P-forcefield-rebound'])], PROT, 'held', ['P-forcefield-rebound'])
C('Flare of Fortitude', [H('core.try_protect: alternative cost - sacrifice a nontoken white creature', ['P-flare-alt']),
   ML("'your life total can't change' is not applied (conservative: opponents do damage us in the pod model, so Flare is slightly undervalued); hexproof+indestructible part executed", 'core.try_protect', ['P-flare-alt', 'LIM-flare-no-lock'])], PROT, 'held', ['P-flare-alt'])
C("Akroma's Will", [H('sim_wakanda.one_combat: cast on a lethal swing; both modes with a commander out', ['P-akroma-lethal']),
   H('mode 1: flying, vigilance, double strike for the swing', ['P-akroma-lethal'], 'vigilance has no effect in the model'),
   ML('mode 2: lifelink executed; indestructible and protection from each colour are not used: the opponents\' combat answers (pod.combat_window) resolve before our combat tricks, so they never meet the protection (conservative)', 'sim_wakanda.one_combat', ['P-akroma-lethal', 'LIM-answers-before-tricks'])],
  ['finisher', 'protection'], 'held for the lethal turn', ['P-akroma-lethal'])
C('Veil of Summer', [H('core.try_protect: draws when it was a blue/black answer', ['P-veil-partial']), H("pod.counters: veil_T - our spells can't be countered for the rest of the turn", ['CT-veil-turn']),
   H('hexproof from blue and black: saves from the U/B share of targeted removal only (UB_SHARE 2/3 from the pod), never a wipe', ['P-veil-partial', 'P-veil-not-wipe'], 'pod colours from pods/seb_pod.yaml')], PROT, 'held', ['P-veil-partial'])
C('Silence', [H('core.silence: cast on the kill turn so the table cannot answer', ['P-silence'])], ['finisher protection'], 'held for the kill turn', ['P-silence'])
C("Orim's Chant", [H('kicker declined (kicked, it would stop our own attack)', ['P-orim-half']), H('core.silence HALF_SILENCE: one player silenced - right about half the time', ['P-orim-half'], 'the 1-in-2 chance that the silenced player holds the answer is an opponent-model assumption')], ['finisher protection'], 'held for the kill turn', ['P-orim-half'])
C('Swords to Plowshares', [H('core.interact / must_answer: exile an opponent threat; its controller gains life (power 3 assumed)', ['A-swords'], 'opponent threats are abstract: power 3 assumed')], ['interaction'], 'held; spent on an opponent threat', ['A-swords'])
C('Generous Gift', [H('core.interact: destroy a threat; the opponent gets a 3/3 (one more blocker)', ['A-gift'])], ['interaction'], 'held; spent on an opponent threat', ['A-gift'])
C('Dispatch', [H('tap target creature: no lasting effect in the abstract model - used only with metalcraft', ['A-dispatch-needs-metalcraft']), H('metalcraft exile: an answer only with 3+ artifacts', ['A-dispatch-needs-metalcraft'])], ['interaction'], 'held; spent with metalcraft', ['A-dispatch-needs-metalcraft'])
C('Vanquish the Horde', [H('cost: {1} less per creature on the battlefield (ours + modelled blockers)', ['A-vanquish-cast']), H('destroy all creatures, ours too; indestructible survive', ['A-vanquish', 'A-vanquish-cast'])],
  ['reset'], 'cast only when T\'Challa is not out and the table has 2+ blockers', ['A-vanquish-cast'])

# ================================================================== search candidates (Wakanda v9 context)
C('Kaldra Compleat', [H('eqinfo germ: living weapon Germ wears it', ['K-kaldra']), H('indestructible equipment (EQP table, no artifact removal modelled)', ['K-kaldra'], 'artifact removal not modelled'),
   [H('+5/+5, trample, indestructible, haste', ['K-kaldra']), ML('first strike handled (kws: a blocker kills its Goblin first); "exile a creature it damages": the creatures it damages are chump blockers, destroyed rather than exiled (their dies triggers fire - conservative)', 'kws / threats.block', ['KW-first-strike-kws', 'FS-block-saves', 'LIM-chump-dies'])], H('equip 7', ['K-kaldra'])],
  EQ_ROLE + ['commander-independent body'], 'cast (or Stoneforge it in); the Germ attacks', ['U-cast-Kaldra Compleat'])
C('Batterskull', [H('living weapon Germ', ['K-batterskull']), [H('+4/+4 lifelink', ['K-batterskull', 'K-batterskull-lifelink']), H('kws: Equipment that has vigilance; one_combat: a vigilant attacker does not tap', ['KW-vigilance-kws', 'KW-vigilance-attack'])],
   H('pilot declines the {3} bounce (no reuse plan in this list)', ['K-batterskull'], 'reopen if a living-weapon reuse line is added'), H('equip 5', ['K-batterskull'])], EQ_ROLE + ['commander-independent body', 'life'], 'cast; the Germ attacks', ['U-cast-Batterskull'])
C('Nettlecyst', [H('living weapon Germ', ['K-nettlecyst']), H('+1/+1 per artifact and/or enchantment', ['K-nettlecyst']), H('equip 2', ['K-nettlecyst'])], EQ_ROLE + ['commander-independent body'], 'cast', ['U-cast-Nettlecyst'])
C('Shadowspear', [H('+1/+1 trample lifelink', ['K-shadowspear']), H('pod.can_strip / best_threat / answer: {1} - Purphoros (the only indestructible opponent permanent in the model) loses indestructible so our destroy effect hits it; {1} paid; opponents have no hexproof in the model', ['SS-strip-purphoros', 'SS-no-spear-no-hit', 'LIM-opp-no-hexproof']), H('equip 2', ['K-shadowspear'])], EQ_ROLE + ['trample'], 'cast', ['U-cast-Shadowspear'])
C('Leyline Axe', [H('setup: from the opening hand onto the battlefield', ['K-leyline-opening']), H('+1/+1 double strike trample', ['K-leyline']), H('equip 3', ['K-leyline'])], EQ_ROLE + ['double strike'], 'free from the opening hand, else cast', ['U-cast-Leyline Axe'])
C('Lightning Greaves', [H('haste; shroud shields the commander only while attached (core on_cmd)', ['K-greaves']), H('equip 0', ['K-greaves'])], EQ_ROLE + ['protection', 'haste'], 'cast; equipped to T\'Challa', ['U-cast-Lightning Greaves'])
C('Fireshrieker', [H('double strike', ['K-fireshrieker']), H('equip 2', ['K-fireshrieker'])], EQ_ROLE + ['double strike'], 'cast', ['U-cast-Fireshrieker'])
C('Holy Avenger', [H('double strike', ['K-holy-avenger']), H('combat damage to a player: Super State from hand onto that creature (Utopia Sprawl cannot enchant a creature)', ['S-avenger'], 'damage to creatures is not modelled'), H('equip {2}{W} = 3', ['K-holy-avenger'])],
  EQ_ROLE + ['double strike'], 'cast', ['U-cast-Holy Avenger'])
C("Swordsman's Steel", [H('enters: draw one per Equipment we control', ['K-swordsman']), H('+2/+2 per Equipment we control', ['K-swordsman']), H('equip 3', ['K-swordsman'])], EQ_ROLE + ['card draw'], 'cast late (more Equipment = more cards)', ["U-cast-Swordsman's Steel"])
C('Sword of Fire and Ice', [H('+2/+2; protection from red and blue gives no shield in the model (targeted removal colour is checked only for Plate/Veil)', ['K-sofi'], 'protection from R/U against targeted removal not credited - conservative'),
   H('combat damage to a player: 2 damage (held back before turn 6) and draw', ['K-sofi']), H('equip 2', ['K-sofi'])], EQ_ROLE + ['card draw', 'reach'], 'cast', ['U-cast-Sword of Fire and Ice'])
C("Umezawa's Jitte", [H('combat damage to a player: two counters', ['K-jitte']), H('remove counters', ['K-jitte']), H('mode +2/+2: all counters spent at the next attack', ['K-jitte']),
   ML('-1/-1 mode: opponent creatures are abstract (counts with no toughness) - the mode is not used', '', ['LIM-opp-creatures-abstract']), H('2-life mode declined (pump always better here)', ['K-jitte']), H('equip 2', ['K-jitte'])], EQ_ROLE + ['damage'], 'cast', ["U-cast-Umezawa's Jitte"])
C("Commander's Plate", [H('+3/+3; protection from U, B, R: stops that share (NONGW_SHARE ~0.89) of targeted removal on T\'Challa', ['K-plate'], 'pod colours assumed from pods/seb_pod.yaml'), H('equip commander 3', ['K-plate']), H('equip 5', ['K-plate'])],
  EQ_ROLE + ['protection'], 'cast; equipped to T\'Challa', ["U-cast-Commander's Plate"])
C('Hulkbuster Armor', [H('base power 9 and flying', ['K-hulkbuster']), H('equip Hero 3 (T\'Challa, Captain America, Shuri, Storm are Heroes)', ['K-hulkbuster']), H('equip 6', ['K-hulkbuster'])], EQ_ROLE + ['evasion', 'big damage'], 'cast; equipped to T\'Challa', ['U-cast-Hulkbuster Armor'])
C("Bilbo's Ring", [H("hexproof only on our turn (no opponent-turn shield) and can't be blocked", ['K-bilbo']), H('attacks alone: draw, lose 1', ['K-bilbo']), H('equip Halfling 1 (no Halflings)', ['K-bilbo']), H('equip 4', ['K-bilbo'])], EQ_ROLE + ['evasion', 'card draw'], 'cast', ["U-cast-Bilbo's Ring"])
C('Forge Anew', [H('enters: an Equipment back from the graveyard', ['K-forge-anew']), H('instant-speed equip declined (no instant-speed use in the model)', ['K-forge-anew']), H('first equip each turn costs 0', ['K-forge-anew'])], ['equip engine', 'recursion'], 'cast', ['U-cast-Forge Anew'])
C('Armored Skyhunter', [H('flying (kws)', ['K-skyhunter']), H('attacks: top 6, an Equipment onto the battlefield attached, rest to the bottom', ['K-skyhunter'])], ['carrier', 'equipment cheat'], 'cast; attacks', ['U-cast-Armored Skyhunter'])
C('Captain America, Liberator', [H('enters: an Equipment of mana value 3 or less onto the battlefield', ['K-captain']), H('attacks: a 1/1 Soldier per Equipment attached', ['K-captain'])], ['tutor', 'carrier'], 'cast', ['U-cast-Captain America, Liberator'])
C('Shuri, the Black Panther', [H('lifelink (card keyword; lifelink gains handled in hit via link)', ['K-shuri'], 'lifelink life gain only when she connects'), H('attacks: draw with 3+ artifacts; 6+: our creatures +2/+2', ['K-shuri'])], ['carrier', 'card draw'], 'cast', ['U-cast-Shuri, the Black Panther'])
C('Ironsoul Enforcer', [H('it or the commander attacking alone: an artifact back from the graveyard', ['K-ironsoul'])], ['recursion'], 'cast', ['U-cast-Ironsoul Enforcer'])
C('Storm, Queen of Wakanda', [H('flying', ['K-storm']), H('attacks with another attacker: it gains flying and +X/+0', ['K-storm']), H('threats.swing_us: each flier attacking us with toughness <= her power dies before blocks', ['SW-storm-kills-fliers'])], ['pump', 'carrier'], 'cast', ['U-cast-Storm, Queen of Wakanda'])
C('Bast, Panther Goddess', [H('kws: printed Reach; threats.swing_us: flying / reach creatures block fliers attacking us', ['K-bast', 'SW-flier-needs-reach']), H("can't attack with fewer than three creatures", ['K-bast']), H('whenever we attack: +X/+X to the lead', ['K-bast'])], ['pump'], 'cast', ['U-cast-Bast, Panther Goddess'])
C('Sram, Senior Edificer', [H('cast an Aura, Equipment or Vehicle: draw', ['K-sram'])], ['card draw'], 'cast early', ['U-cast-Sram, Senior Edificer'])
C('Ardenn, Intrepid Archaeologist', [H('free attaching each combat (equip cost 0)', ['K-ardenn']), IN('Partner: only matters in deck construction; Ardenn is in the 99, not a second commander')], ['equip engine'], 'cast', ['U-cast-Ardenn, Intrepid Archaeologist'])
C('Mother of Runes', [H('commander shield 70% when untapped and not summoning sick (protection from the removal colour)', ['K-mother'], 'opponent-model share')], ['protection'], 'cast', ['U-cast-Mother of Runes'])
# automatic certification (cert_auto): every clause generic, each card with its own generated fixture
import json as _json, os as _os, cert_auto as _ca
for _n in _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'cert', 'auto_wakanda.json'))):
    if _ca.classify(_n): C(_n, _ca.clauses_for_ledger(_n), ['auto'], 'cast', ['AUTO-' + _n])
C('Flayer Husk', [H('living weapon Germ (eqinfo germ)', ['FD-husk-germ']), H('+1/+1', ['FD-husk-germ']), H('equip 2', ['FD-husk-germ'])], EQ_ROLE + ['edict fodder'], 'cast; the Germ is a spare body', ['U-cast-Flayer Husk'])
C('Raise the Alarm', [H('sim_wakanda.resolve: two 1/1 Soldier creature tokens', ['FD-raise-alarm', 'FD-edict-takes-fodder'])], ['edict fodder'], 'cast when T\'Challa is alone', ['FD-raise-alarm'])
C('Benevolent Bodyguard', [H('pod.shielded: sacrificed - the targeted creature gains protection from the removal\'s colour (not against colourless)', ['FD-bodyguard', 'FD-bodyguard-colourless'])], ['protection', 'edict fodder'], 'cast; held on the battlefield', ['U-cast-Benevolent Bodyguard'])
C('Giver of Runes', [H('commander shield 70% (another creature: T\'Challa)', ['K-giver'], 'opponent-model share')], ['protection'], 'cast', ['U-cast-Giver of Runes'])
C('Kuldotha Forgemaster', [H('T, sacrifice three artifacts: an artifact onto the battlefield', ['K-forgemaster'])], ['tutor'], 'cast', ['U-cast-Kuldotha Forgemaster'])
C("Shuri's Fabricator", [H('two tapped Vibranium', ['K-fabricator']), H('{6},T: an artifact back from the graveyard', ['K-fabricator'])], ['mana', 'recursion'], 'cast', ["U-cast-Shuri's Fabricator"])
C('Chrome Mox', [H('imprint a nonartifact nonland card', ['K-chrome']), H('taps for the imprinted colours', ['K-chrome'])], ROCK, 'cast with a spare nonartifact card', ['U-cast-Chrome Mox'])
C('Three Visits', [H('a Forest card onto the battlefield untapped', ['K-three-visits'])], ['ramp'], 'cast early', ['U-cast-Three Visits'])
C('Path to Exile', [[H('exile an opponent threat (core.interact)', ['K-path']), H('pod.answer: its controller ramps a tapped basic', ['PATH-ramps-them'])]], ['interaction'], 'held', ['K-path'])
C('Beast Within', [H('destroy a threat; its controller gets a 3/3 (one more blocker)', ['K-beast-within'])], ['interaction'], 'held', ['K-beast-within'])
C('Force of Vigor', [H('pitch a green card only on an opponent\'s turn (core.interact runs there)', ['K-vigor-pitch']), H('destroy up to two artifacts/enchantments = one abstract answer', ['K-vigor-pitch'], 'opponent permanents abstract')], ['interaction'], 'held', ['K-vigor-pitch'])
C('Search for Glory', [[H('a snow, legendary or Saga card to hand (base.do_tutor alternatives)', ['K-search-glory']), IN('life for each {S} spent: no snow mana sources in the pool')]], ['tutor'], 'cast', ['U-cast-Search for Glory'])
C("Summoner's Pact", [H('a green creature to hand, free', ['K-pact', 'K-pact-paid']), H('next upkeep pay {2}{G}{G} or lose the game', ['K-pact', 'K-pact-paid'])], ['tutor'], 'cast only with 5+ lands', ["U-cast-Summoner's Pact"])
C('Reprieve', [H('the wipe / removal goes back to hand: recast two turns later', ['K-reprieve-wipe']), H('draw a card', ['K-reprieve-wipe'])], PROT, 'held', ['K-reprieve-wipe'])
C('Clever Concealment', [H('convoke declined; paid with mana', ['K-concealment']), H('any number of our nonland permanents phase out: survive a wipe', ['K-concealment'])], PROT, 'held', ['K-concealment'])
C('Inscription of Abundance', [H('kicker declined', ['K-inscription']), H('choose one', ['K-inscription']), H('two +1/+1 counters in combat', ['K-inscription']), H('life mode declined', ['K-inscription']), ML('fight mode: opponent creatures are abstract (counts with no power or toughness) - the mode is not used', '', ['LIM-opp-creatures-abstract'])], ['pump'], 'held for combat', ['K-inscription'])
C("Avacyn's Pilgrim", [H('{T}: Add {W}', ['K-pilgrim'])], ROCK, 'cast early', ["U-cast-Avacyn's Pilgrim"])
C('Exotic Orchard', [H('colours an opponent land could make (pod: W)', ['K-orchard'])], LAND_ROLE, PILOT_LAND, ['U-land-Exotic Orchard'])
C('Ranger-Captain of Eos', [H('enters: a creature of mana value 1 or less to hand', ['K-ranger']), H('sacrifice: opponents can\'t cast noncreature spells this turn (kill-turn silence)', ['K-ranger-silence'])], ['tutor', 'silence'], 'cast', ['U-cast-Ranger-Captain of Eos'])
C('Aetherflux Reservoir', [H('gain life per spell cast this turn', ['K-reservoir']), H('pay 50: 50 damage (held back before turn 6)', ['K-reservoir'])], ['finisher'], 'cast', ['U-cast-Aetherflux Reservoir'])

C('Hydra Omnivore', [H('sim_wakanda._hit spread: that much damage to each other opponent (non-combat: no commander damage; poison with infect); held back before turn 6', ['H-hydra-spread', 'H-hydra-exo-tablekill', 'H-hydra-early-hold'])],
  ['finisher', 'commander-independent carrier'], 'tutored first when Grafted Exoskeleton is in reach; a loose Exoskeleton goes on it', ['U-cast-Hydra Omnivore', 'H-hydra-exo-pilot', 'H-hydra-tutor'],
  [I('Grafted Exoskeleton (one hit = 10 poison to all three)', ['H-hydra-exo-tablekill', 'H-hydra-exo-pilot'])])
C('Super State', [H('enchant creature we control: onto the carrier (or the biggest body); falls off when it leaves', ['S-superstate', 'S-superstate-falls-off', 'S-superstate-no-target']),
   [H('base 9/9 flying, trample, haste', ['S-superstate']), H('kws: first strike (a blocker kills its Goblin first)', ['KW-aura-first-strike', 'FS-block-saves'])], H('combat damage to an opponent spreads to each other opponent', ['S-superstate'])],
  ['finisher', 'commander-independent route'], 'cast on the carrier; tutored after Genji Glove by Open the Armory / Federation Resupply', ['U-cast-Super State', 'S-tutor-order'],
  [I('Holy Avenger (free from hand)', ['S-avenger']), I('Sram draw (Aura)', ['S-sram-aura']), I('Grafted Exoskeleton (spread poison)', ['H-hydra-exo-tablekill'])])

C('All That Glitters', [H('enchant creature we control (the carrier)', ['A2-glitters', 'A2-no-target']), H('+1/+1 per artifact and/or enchantment we control', ['A2-glitters'])], ['damage (Vibranium count)'], 'cast on the carrier', ['U-cast-All That Glitters'])
C('Rancor', [H('enchant creature', ['A2-rancor']), H('+2/+0 trample', ['A2-rancor']), H('back to hand when it goes to the graveyard from the battlefield', ['A2-rancor'])], ['damage', 'trample'], 'cast on the carrier; recast after it returns', ['U-cast-Rancor'])
C('Ethereal Armor', [H('enchant creature', ['A2-ethereal']), [H('+1/+1 per enchantment we control', ['A2-ethereal']), H('kws: an Aura that has first strike (a blocker kills its Goblin first)', ['KW-aura-first-strike', 'FS-block-saves'])]], ['damage'], 'cast on the carrier', ['U-cast-Ethereal Armor'])
C('Idyllic Tutor', [H('an enchantment to hand: Super State, then All That Glitters, Sylvan Library, Rancor', ['A2-idyllic'])], ['tutor'], 'cast', ['U-cast-Idyllic Tutor'])
C('Three Dreams', [H('up to three Auras with different names to hand', ['A2-three-dreams'])], ['tutor'], 'cast', ['U-cast-Three Dreams'])
C('Danitha Capashen, Paragon', [H('kws: printed First strike / Vigilance (blocks a Goblin and kills it first; attacks without tapping); lifelink handled when she connects', ['A2-danitha', 'KW-first-strike-kws', 'KW-vigilance-attack', 'FS-block-saves']), H('Aura and Equipment spells cost 1 less', ['A2-danitha'])], ['cost reduction', 'body'], 'cast early', ['U-cast-Danitha Capashen, Paragon'])
C('Kor Spiritdancer', [H('+2/+2 per Aura attached', ['A2-spiritdancer']), H('casting an Aura: may draw', ['A2-spiritdancer'])], ['card draw', 'backup carrier'], 'cast early', ['U-cast-Kor Spiritdancer'])

C('Sarinth Steelseeker', [H('an artifact enters (Vibranium tokens too): top card - a land to hand, else bin it if uncastable soon', ['B-steelseeker', 'B-steelseeker-nonland'])], ['card advantage (lands)'], 'cast early', ['U-cast-Sarinth Steelseeker'])
C('Yotian Dissident', [H('an artifact enters: +1/+1 counter on the carrier', ['B-dissident'])], ['damage (Vibranium count)'], 'cast early', ['U-cast-Yotian Dissident'])
C("Sensei's Divining Top", [H('{1} each turn with spare mana: best of the top three on top', ['B-top']), H('pilot declines the {T} draw (it puts Top back on the library; the reorder is the use here)', ['B-top'], 'reopen if a free-recast synergy is added')], ['card selection'], 'cast early; used each turn with spare mana', ["U-cast-Sensei's Divining Top"])
C('The Ten Rings', [H('maximum hand size ten', ['B-ten-rings']), H('end step: draw up to ten', ['B-ten-rings'])], ['card draw'], 'cast when 8 mana', ['U-cast-The Ten Rings'])
C('Cosmic Cube', [ML("ward 2 is not charged: opponents' removal at it pays no ward (conservative)", '', ['B-cube', 'LIM-no-ward']), H('whenever we attack: cast a spell from the top six (mana value <= biggest attacker power) free; rest to the bottom', ['B-cube', 'B-cube-power-limit'])], ['card advantage', 'free spells'], 'cast', ['U-cast-Cosmic Cube'])
C('Portal to Phyrexia', [H('enters: each opponent sacrifices three creatures (abstract: three fewer blockers + table answer)', ['B-portal'], 'opponent creatures abstract'),
   [H('upkeep: a creature card from our graveyard back', ['B-portal']), ML("opponents have no graveyards in the model - only ours is used", '', ['LIM-opp-no-graveyard'])]], ['control', 'recursion'], 'cast at 9 mana', ['U-cast-Portal to Phyrexia'])
C('Open the Vaults', [[H('all artifact and enchantment cards from our graveyard back (Auras only with a creature)', ['B-vaults', 'B-vaults-pilot']), ML("opponents' graveyards return their artifacts and enchantments too - opponents have no graveyards in the model, so that gift is not charged (NOT conservative: overstates Open the Vaults)", '', ['LIM-opp-no-graveyard'])]], ['recursion'], 'cast with 3+ artifacts/enchantments in our graveyard', ['B-vaults-pilot'])
C("Akroma's Memorial", [[H('flying, trample, haste for our creatures', ['B-memorial']), H('kws: first strike and vigilance for our creatures', ['KW-vigilance-kws', 'FS-block-saves']), H('protection from black and red: saves the B/R share (BR_SHARE ~0.78) of targeted removal on T\'Challa', ['B-memorial'], 'pod colours assumed')]], ['evasion', 'haste', 'protection'], 'cast at 7 mana', ["U-cast-Akroma's Memorial"])

# ------------------------------------------------------------------ infinite-combo pieces (owner 26 Nov: 3+ card infinites allowed; combo.py)
COMBO_I = [I('turn-6 rule: waits, then kills', ['CB-waits-before-floor', 'CB-seat-turn6']), I('instant removal in response breaks a single-copy piece', ['CB-respond-breaks', 'CB-respond-doubled-slot']),
           I('our lock (Grand Abolisher) stops the response', ['CB-lock-stops-response']), I('table targets the pieces once the line is near', ['CB-target-noncreature-piece', 'CB-target-creature-piece', 'CB-no-target-when-far']),
           I('edict spares combo creatures', ['CB-edict-spares-piece']), I('no 2-card line exists in the model', ['CB-no-two-card-line'])]
C('Eldrazi Displacer', [IN('Devoid: colourless - only colour identity (checked by check_all) and protection-from-colour matter; no opponent card keys off it'),
   H("combo.LINES: the 3-mana blink of every line; outside a line sim_wakanda.blinks at instant speed on their turns (Vibranium pays): a repeatable ETB (Stoneforge, Cloud, Battlesphere) or a Goblin token of Krenko's (exiled for good) - never T'Challa / the carrier", ['CB-kci-live-kills', 'CB-battlesphere-line', 'CB-spawn-lines', 'CB-start-mana', 'CP-blink-stoneforge', 'CP-displacer-token', 'CP-blink-never-carrier', 'CP-blink-tchalla-never'])],
  ['combo blinker'], 'cast when it advances a line (88); tutored first when a line is one short', ['CB-priority-piece', 'CB-tutor-missing-creature'], COMBO_I)
C('Emiel the Blessed', [H("combo.LINES: {3} blink - same lines as Eldrazi Displacer; outside a line sim_wakanda.blinks (our creatures only: Stoneforge / Cloud re-tutor, Battlesphere's Myr)", ['CB-kci-emiel-blinker', 'CB-battlesphere-line', 'CP-blink-stoneforge', 'CP-emiel-no-token', 'CP-blink-tchalla-never']),
   [H("sim_wakanda.on_enter: pays {G/W} for a +1/+1 counter on T'Challa / the carrier (pilot: not on other creatures)", ['CP-emiel-counter', 'CP-emiel-no-mana']), IN('Unicorn bonus: no other Unicorn in any list')]],
  ['combo blinker', 'counters'], 'cast when it advances a line', ['CB-kci-emiel-blinker'], COMBO_I)
C('Krark-Clan Ironworks', [H('combo.LINES: sacrifices the Vibranium / Myr for {C}{C} each inside a line; pilot never sacrifices Vibranium outside one (it is permanent mana)', ['CB-kci-live-kills', 'CB-kci-needs-doubler'])],
  ['combo mana outlet'], 'cast when it advances a line; tutored by Enlightened Tutor / Forgemaster when missing', ['CB-target-noncreature-piece'], COMBO_I)
C("Ashnod's Altar", [H('combo.LINES: sacrifices Myr / Spawn for {C}{C} each inside a line; unused outside one', ['CB-battlesphere-line', 'CB-spawn-lines'])], ['combo mana outlet'], 'cast when it advances a line', ['CB-battlesphere-line'], COMBO_I)
C('Roaming Throne', [ML('ward {2} is not charged to the table: removal at it is modelled as cheaper than it is (conservative against the combo)', '', ['LIM-no-ward']),
   H('pilot always names Human (T\'Challa, Puresteel Paladin, Cloud are the Humans)', ['CP-throne-not-self']), IN('being a Human too: no card in the list counts Humans'),
   H("sim_wakanda.throne: T'Challa's ETB / attack Vibranium, his cast counters, Puresteel's draw, a Human's ETB tutor (Cloud) trigger twice; the doubled ETB makes the T'Challa line infinite", ['CP-throne-tchalla-etb', 'CP-throne-counters', 'CP-throne-not-self', 'CB-kci-live-kills'])],
  ['trigger doubler', 'combo piece'], 'cast early (value alone); 88 when it advances a line', ['CB-priority-piece'], COMBO_I)
C('Anointed Procession', [H('sim_wakanda.vib / core.make / Battlesphere and Predator ETBs: twice the tokens; Urza\'s Saga Constructs and Germs not doubled (understates it)', ['CP-procession-vib', 'CP-procession-make', 'CP-battlesphere-etb', 'CB-kci-procession-doubler', 'CB-spawn-lines'])],
  ['token doubler', 'combo piece'], 'cast when it advances a line, else as a normal enchantment', ['CB-kci-procession-doubler'], COMBO_I)
C('Myr Battlesphere', [H('sim_wakanda.on_enter: four 1/1 Myr artifact creature tokens (artifact-enter triggers fire for each)', ['CP-battlesphere-etb']),
   H('sim_wakanda.attack_triggers: taps the untapped non-attacking Myr: +X/+0 and X damage to the defending player (held back before the floor like any damage)', ['CP-battlesphere-attack'])],
  ['threat', 'combo piece (no commander needed)'], "cast at 7 mana (Vibranium pays: artifact) - T'Challa gets +2 counters", ['CP-throne-counters', 'CB-battlesphere-line'], COMBO_I)
C("Kozilek's Predator", [H('sim_wakanda.on_enter: two 0/1 Spawn tokens; their sacrifice mana is used only inside a line (outside: kept as blockers)', ['CP-predator-etb', 'CB-spawn-lines'])], ['combo piece', 'blockers'], 'cast when it advances a line', ['CB-spawn-lines'], COMBO_I)
C('Walking Ballista', [H('never cast for a small X (HOLD): cast inside a line with the infinite colourless mana', ['CP-ballista-held', 'CB-kci-live-kills']),
   H('combo.go: the infinite mana buys infinite counters', ['CB-kci-live-kills', 'CB-ballista-on-battlefield']), H('combo.go: every counter pings - every opponent dies (a definite kill)', ['CB-kci-live-kills', 'CB-kill-in-game'])],
  ['combo kill outlet'], 'held in hand; tutored to hand once a line is close; can be countered when cast (activations cannot)', ['CB-tutor-outlet', 'CB-outlet-countered'], COMBO_I)

# ------------------------------------------------------------------ fair value cards from the owner's notes (26 Nov)
C('Kutzil, Malamet Exemplar', [H('pod.our_lock: opponents cast nothing during our turn - no counterspells, no instant removal, no combat answers, no combo responses', ['CP-kutzil-lock']),
   H('sim_wakanda.damage_triggers: the carrier connects with power above its base power - draw one per damage step (the lead attacker only: others understate it)', ['CP-kutzil-draw'])],
  ['protection (lock on our turn)', 'card draw', 'body'], 'cast early', ['CP-kutzil-lock'])
C('Doubling Season', [H("core.tokx: twice the tokens we create (Vibranium, Treasure / Clue / creature tokens, Myr, Spawn, Ocelot Pride Cats); stacks with Anointed Procession; the pod's tokens untouched. Urza's Saga Constructs, Job select Heroes and living-weapon Germs not doubled (understates it)", ['DS-vibranium', 'DS-stacks-with-procession', 'DS-treasure', 'DS-not-without-it', 'DS-opponents-tokens']),
   H("core.ctrx: twice the counters put on our permanents (T'Challa, Inscription of Abundance, Yotian Dissident, Emiel, Shalai, Tezzeret emblem). Counters moved by The Ozolith not doubled (understates it)", ['DS-tchalla-counters', 'DS-inscription', 'DS-not-without-it'])], ['token and counter doubler'], 'cast as a permanent (5 mana)', ['DS-vibranium']),
C('The Ozolith', [H('core.leave: a creature of ours with counters leaves - its counters onto The Ozolith (lost if the Ozolith leaves)', ['CP-ozolith-keep-move', 'CP-ozolith-gone']),
   H('sim_wakanda.combat: beginning of combat - all counters onto the carrier / T\'Challa', ['CP-ozolith-keep-move'])], ['counter insurance vs commander removal'], 'cast early (1 mana)', ['CP-ozolith-keep-move'])
C('Inspiring Statuary', [H('sim_wakanda.can/spend: nonartifact spells may tap untapped artifacts (Vibranium) for generic mana; coloured pips still need coloured mana', ['CP-statuary-improvise'])],
  ['mana fixing for Vibranium'], 'cast early', ['CP-statuary-improvise'])
C('Amulet of Vigor', [H('Vibranium (sim_wakanda.vib) and lands entering tapped (core.play_land / put_lands / fetches) untap; nothing else of ours enters tapped in this list', ['CP-amulet-vib', 'CP-amulet-land'])],
  ['mana (Vibranium usable at once)'], 'cast early (1 mana)', ['CP-amulet-vib'])
C('Darksteel Colossus', [H('kws: trample', ['CP-colossus-shuffle']), H('kws: indestructible - destroy wipes and destroy removal miss (pod.indestructible)', ['CP-colossus-shuffle', 'POD-destroy-wipe-indestructible-lives']),
   H('core.leave: to the graveyard from anywhere -> shuffled into the library instead', ['CP-colossus-shuffle'])],
  ['threat (commander-independent)', 'big artifact: T\'Challa +2 counters'], 'cast at 11 mana (Vibranium pays: artifact)', ['CP-colossus-shuffle'])

C('Unwinding Clock', [H("sim_wakanda.opp_turn (pod.their_turns hook): each opponent's untap step untaps all our artifacts - Vibranium for instant-speed blinks, rocks add to the mana for held answers", ['CP-clock-untap', 'CP-clock-none', 'CP-blink-stoneforge'])],
  ['mana on opponents\' turns'], 'cast when spare mana', ['CP-clock-untap'])
C("Akroma's Vengeance", [H('sim_wakanda.resolve: destroys every artifact, creature and enchantment - ours (Vibranium / indestructible survive, T\'Challa to the command zone) and the opponents\' (creatures, tokens, artifact and enchantment pieces)', ['CP-vengeance-wipes-all']),
   H('sim_wakanda.cycle: cycling {3} - draw a card - at our end step when it is not the reset we want', ['CP-vengeance-pilot'])],
  ['reset (one-sided only when our board is small)', 'card draw (cycling)'], 'cast when we have <= 2 breakable pieces and the table >= 8 creatures / pieces; else cycled', ['CP-vengeance-pilot'])

# ------------------------------------------------------------------ wider synergy search (owner 26 Nov 18:38)
EQC = lambda fx: H('sim_wakanda.equip_cost / eqinfo: printed equip cost', fx)
C('Bastion Protector', [H('sim_wakanda.power/kws: our commander +2/+2 and indestructible', ['SY-bastion', 'POD-destroy-vs-indestructible'])], ['commander protection', 'body'], 'cast early', ['SY-bastion'])
C("Champion's Helm", [H('eqinfo: +2/+2', ['SY-helm']), H('sim_wakanda.kws: hexproof only on a legendary wearer (T\'Challa)', ['SY-helm']), EQC(['SY-helm'])], ['commander protection', 'damage'], 'equipped to the carrier', ['SY-helm'])
C('Mithril Coat', [IN('flash: the pilot casts it in the main phase (it is not held to answer removal) - reopen if a flash-in-response rule is added'),
   H('art_wipe / kill_noncreature skip printed Indestructible', ['SY-coat']), H('on_enter auto-attach: only to a legendary creature we control', ['SY-coat']), H('kws: indestructible', ['SY-coat', 'SY-plate']), EQC(['SY-coat'])],
  ['commander protection'], 'cast when spare; attaches itself to T\'Challa', ['SY-coat'])
C('Darksteel Plate', [H('art_wipe / kill_noncreature skip printed Indestructible', ['SY-plate']), H('kws: indestructible - destroy misses, exile and edicts do not', ['SY-plate']), EQC(['SY-plate'])], ['commander protection'], 'equipped to the carrier', ['SY-plate'])
C('Shalai, Voice of Plenty', [H('kws: flying', ['SY-shalai']), [H('kws: other creatures we control have hexproof (T\'Challa)', ['SY-shalai', 'SY-hexproof-stops-target']), IN('you / planeswalkers hexproof: no opponent card in the model targets a player or our planeswalkers')],
   H('sim_wakanda.abilities: {4}{G}{G} with spare mana: +1/+1 counter on each creature', ['SY-shalai'])], ['commander protection', 'counters'], 'cast early', ['SY-shalai'])
C("Sigarda, Heron's Grace", [H('kws: flying', ['SY-sigarda']), [H('kws: Humans we control have hexproof (T\'Challa)', ['SY-sigarda']), IN('you have hexproof: no opponent card in the model targets a player')],
   H('sim_wakanda.abilities: {2}, exile a graveyard card: a 1/1 Human Soldier (up to two a turn with spare mana)', ['SY-sigarda'])], ['commander protection', 'bodies'], 'cast early', ['SY-sigarda'])
C('Selfless Spirit', [H('kws: flying', ['SY-spirit']), H('pod.respond: sacrificed in response to a destroy wipe / destroy removal - our creatures indestructible', ['SY-spirit'])], ['wipe protection'], 'cast early; sacrificed in response', ['SY-spirit'])
C('Sword of Feast and Famine', [H('eqinfo +2/+2; pod.shielded: protection from black and green', ['SY-sword-protection']), H('sim_wakanda.damage_triggers: that player discards (held answer first); untap all our lands', ['SY-feast-trigger']), EQC(['SY-sword-protection'])],
  ['commander protection (black removal)', 'disruption', 'mana'], 'equipped to the carrier', ['SY-feast-trigger'])
C('Sword of Light and Shadow', [H('eqinfo +2/+2; pod.shielded: protection from white and black', ['SY-sword-protection']), H('sim_wakanda.damage_triggers: gain 3; best creature card from graveyard to hand', ['SY-light-shadow-trigger']), EQC(['SY-sword-protection'])],
  ['commander protection (white + black removal)', 'recursion'], 'equipped to the carrier', ['SY-light-shadow-trigger'])
C('Sword of War and Peace', [H('eqinfo +2/+2; pod.shielded: protection from red and white', ['SY-sword-protection']), H('sim_wakanda.damage_triggers: damage equal to cards in their hand (answers held + cards in hand), gain 1 per card in ours; held back before the floor', ['SY-war-peace-trigger']), EQC(['SY-sword-protection'])],
  ['commander protection (red + white removal)', 'damage'], 'equipped to the carrier', ['SY-war-peace-trigger'])
C('Command Beacon', [H('core.sources: C', ['SY-beacon-taps-for-C']), H('sim_wakanda.main: with tax >= 2, sacrifice - commander to hand, cast with no tax; the tax counter does not rise', ['SY-beacon'])], LAND_ROLE + ['commander recast'], PILOT_LAND, ['SY-beacon'])
C('Maul of the Skyclaves', [H('on_enter auto-attach to the carrier', ['SY-maul']), [H('eqinfo: +2/+2 and flying', ['SY-maul']), H('kws: Equipment has first strike (a blocker kills its Goblin first); on our attack, blockers only chump, so no first-strike step is needed', ['KW-first-strike-kws', 'FS-block-saves', 'LIM-attack-no-fs-step'])], EQC(['SY-maul'])], ['evasion', 'damage'], 'cast; attaches itself', ['SY-maul'])
C("W'Kabi, Shield of the Nation", [H('kws: printed Vigilance; one_combat: attacks without tapping, so it blocks on their turns', ['KW-vigilance-kws', 'KW-vigilance-attack']), H('sim_wakanda.one_combat: commander attacks + an artifact of mana value 4+: a 4/4 trampling Rhino', ['SY-wkabi'])], ['bodies'], 'cast early', ['SY-wkabi'])
C('Steelshaper Apprentice', [H('sim_wakanda.abilities: {W}, {T}, back to hand - the best Equipment (eq_pick) to hand', ['SY-apprentice'])], ['tutor (repeatable)'], 'cast; used each turn it is untapped and unsick', ['SY-apprentice'])

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    if miss: print('NOT ADJUDICATED:', miss); sys.exit(1)
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
