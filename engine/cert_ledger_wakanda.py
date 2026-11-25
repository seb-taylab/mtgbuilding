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
C("T'Challa, the Black Panther",
  [H('sim_wakanda.on_enter (vib); one_combat lead attack -> vib', ['R-vibranium', 'C-tchalla-attack-vib']),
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
C("Conqueror's Flail", [H('fixed +2 (T\'Challa: G and W; Vibranium is colourless)', ['E-flail']), H('core.silence via sim_wakanda.attached: only while attached', ['E-flail-silence-attached-only']), H('equip 2', ['E-flail'])], EQ_ROLE + ['silence on our turn'], 'cast; equipped', ["U-cast-Conqueror's Flail"])
C('Rocket-Powered Goblin Glider', [IN('only cast from the graveyard via mayhem; the deck has no discard outlet and cleanup discards leave no window - reopen if a discard outlet is added'),
   H('+2/+0 flying haste', ['E-glider']), H('equip 2', ['E-glider']), IN('mayhem needs a discard this turn: no discard outlet in the list - reopen if one is added')], EQ_ROLE + ['evasion', 'haste'], 'cast from hand; equipped', ['U-cast-Rocket-Powered Goblin Glider'])
C("Machinist's Arsenal", [H('sim_wakanda.on_enter Job select: 1/1 Hero token, attached', ['E-arsenal-job']), H('+2/+2 per artifact', ['E-arsenal-job']), H('Machina equip 4', ['E-arsenal-job'])], EQ_ROLE + ['body', 'big damage'], 'cast; moved to the carrier', ["U-cast-Machinist's Arsenal"])
# ------------------------------------------------------------------ creatures
C('Puresteel Paladin', [H('sim_wakanda.on_enter: Equipment enters -> draw', ['E-puresteel-draw']), H('equip {0} with 3+ artifacts', ['E-puresteel-free'])], ['engine', 'card draw'], 'cast early', ['U-cast-Puresteel Paladin'])
C('Stoneforge Mystic', [H('sim_wakanda.on_enter: exactly one Equipment (the shared rule is skipped)', ['E-sfm-etb']), H('sim_wakanda.abilities: {1}{W},T: an Equipment of mv 3+ from hand onto the battlefield', ['E-sfm-put'])], ['tutor', 'cheat'], 'cast early', ['U-cast-Stoneforge Mystic'], [I('Federation Resupply beam re-buys it', ['T-federation-beam'])])
C('Cloud, Midgar Mercenary', [H('core shared ETB tutor: one Equipment', ['E-cloud-etb']), H('sim_wakanda.trig_n: equipped Cloud doubles Equipment/own triggers (Genji, Gauntlets, Omnitool)', ['E-cloud-double', 'E-cloud-double-gauntlets', 'E-cloud-unequipped-single'])],
  ['tutor', 'backup carrier'], 'cast early; carries Equipment when T\'Challa is gone', ['U-cast-Cloud, Midgar Mercenary'])
C('Brightglass Gearhulk', [ML('first strike and trample matter only against modelled blockers; the abstract table has no combat damage or blocks against our creatures', 'eqinfo/kws', ['T-gearhulk']),
   H('sim_wakanda.on_enter: up to two cards of mana value 1 or less', ['T-gearhulk'])], ['tutor', 'body'], 'cast when 4 colour-correct mana is up', ['U-cast-Brightglass Gearhulk'])
C('Stonehewer Giant', [ML('vigilance only matters when opponents attack us; the opponent model has no combat against us', '', ['E-stonehewer']), H('sim_wakanda.abilities: {1}{W},T: Equipment onto the battlefield attached', ['E-stonehewer'])], ['tutor'], 'cast; activated every turn', ['U-cast-Stonehewer Giant'])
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
   ML('protection from everything for us until our next turn: the opponent model has no damage or effects aimed at us as a player (our death is the measured clock)'),
   H('sim_wakanda.upkeep: lose 1 life per burden counter', ['D-ring']), H('sim_wakanda.upkeep: tap - burden +1, draw that many; stops before it would drop us to 8', ['D-ring', 'D-ring-stops'])], ['card draw'], 'cast; tapped every turn while life allows', ['U-cast-The One Ring'])
C('Chimil, the Inner Sun', [ML("our spells can't be countered: the opponent model never counters our spells (only a typeless 'stop' on the kill turn)"),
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
   ML("'your life total can't change': no opponent effect in the model touches our life (opponent damage is the measured clock); hexproof+indestructible part executed", 'core.try_protect', ['P-flare-alt'])], PROT, 'held', ['P-flare-alt'])
C("Akroma's Will", [H('sim_wakanda.one_combat: cast on a lethal swing; both modes with a commander out', ['P-akroma-lethal']),
   H('mode 1: flying, vigilance, double strike for the swing', ['P-akroma-lethal'], 'vigilance has no effect in the model'),
   ML('mode 2: lifelink executed; indestructible and protection from each colour only matter against opponents answering during our combat, which the model treats as a typeless stop', 'sim_wakanda.one_combat', ['P-akroma-lethal'])],
  ['finisher', 'protection'], 'held for the lethal turn', ['P-akroma-lethal'])
C('Veil of Summer', [H('core.try_protect: draws when it was a blue/black answer', ['P-veil-partial']), ML("can't be countered: the opponent model never counters our spells"),
   H('hexproof from blue and black: saves from the U/B share of targeted removal only (UB_SHARE 2/3 from the pod), never a wipe', ['P-veil-partial', 'P-veil-not-wipe'], 'pod colours from pods/seb_pod.yaml')], PROT, 'held', ['P-veil-partial'])
C('Silence', [H('core.silence: cast on the kill turn so the table cannot answer', ['P-silence'])], ['finisher protection'], 'held for the kill turn', ['P-silence'])
C("Orim's Chant", [H('kicker declined (kicked, it would stop our own attack)', ['P-orim-half']), H('core.silence HALF_SILENCE: one player silenced - right about half the time', ['P-orim-half'], 'the 1-in-2 chance that the silenced player holds the answer is an opponent-model assumption')], ['finisher protection'], 'held for the kill turn', ['P-orim-half'])
C('Swords to Plowshares', [H('core.interact / must_answer: exile an opponent threat; its controller gains life (power 3 assumed)', ['A-swords'], 'opponent threats are abstract: power 3 assumed')], ['interaction'], 'held; spent on an opponent threat', ['A-swords'])
C('Generous Gift', [H('core.interact: destroy a threat; the opponent gets a 3/3 (one more blocker)', ['A-gift'])], ['interaction'], 'held; spent on an opponent threat', ['A-gift'])
C('Dispatch', [H('tap target creature: no lasting effect in the abstract model - used only with metalcraft', ['A-dispatch-needs-metalcraft']), H('metalcraft exile: an answer only with 3+ artifacts', ['A-dispatch-needs-metalcraft'])], ['interaction'], 'held; spent with metalcraft', ['A-dispatch-needs-metalcraft'])
C('Vanquish the Horde', [H('cost: {1} less per creature on the battlefield (ours + modelled blockers)', ['A-vanquish-cast']), H('destroy all creatures, ours too; indestructible survive', ['A-vanquish', 'A-vanquish-cast'])],
  ['reset'], 'cast only when T\'Challa is not out and the table has 2+ blockers', ['A-vanquish-cast'])

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    if miss: print('NOT ADJUDICATED:', miss); sys.exit(1)
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
