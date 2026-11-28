"""Landfall (Aesi) certification ledger - one ruling per Oracle clause, the code that runs it, the fixtures that prove it.
Started 28 Nov 2026 (the deck had 0/92 cards certified). Batch 1: the lands. Run: python3 cert_ledger_landfall.py -> ../cert/ledger_aesi_landfall_v9.json
Policy: no model limits for this deck - every clause is HANDLED, or INAPPLICABLE with a written reason and the condition that reopens it.
The ledger is written even while incomplete: a card is certified only if it is in here and every one of its fixtures passes; the deck is
certified only when all 100 slots are (cert.check)."""
import json, os, sys
import core, cert
from core import card
DECK = '../decks/aesi_landfall_v9'
INH = ['INH-landdrop', 'INH-sick', 'INH-pool-empties']
def H(where, fx, note=''): return {'status': 'HANDLED', 'where': where, 'fixtures': fx, 'note': note}
def IN(note): return {'status': 'INAPPLICABLE', 'note': note}
L = {}
def C(name, cls, roles, pilot, ufx, inherent=None):
    want = cert.clauses(card(name)['text'])
    assert len(want) == len(cls), (name, len(want), len(cls), want)
    e = {'oracle_hash': cert.ohash(name), 'clauses': [dict(text=t, **c) for t, c in zip(want, cls)],
         'usage': {'roles': roles, 'pilot': pilot, 'fixtures': list(ufx)}, 'interactions': [], 'adjudicator': 'Claude (same author as the engine - not independent)'}
    if inherent: e['inherent'] = inherent
    L[name] = e
LAND = ['mana', 'land drop', 'landfall']
PILOT = 'sim_landfall.land_drops: fetches first, tapped lands last; fetches crack at once (two landfalls)'
TAP_C = H('core.sources: {C}', ['LF-colourless'])
GU = lambda n: H('core.land_colours: G or U', [n])
# ------------------------------------------------------------------ basics, duals
C('Forest', [], LAND, PILOT, ['LF-basic'], inherent={'note': 'basic Forest: {T}: Add {G}; one landfall', 'fixtures': ['LF-basic'] + INH})
C('Island', [], LAND, PILOT, ['LF-basic'], inherent={'note': 'basic Island: {T}: Add {U}; one landfall', 'fixtures': ['LF-basic'] + INH})
C('Tropical Island', [], LAND, PILOT, ['LF-dual-types'], inherent={'note': 'Forest Island type line: {G} or {U}; fetchable by either type', 'fixtures': ['LF-dual-types', 'LF-fetch'] + INH})
C('Breeding Pool', [H('core.enters_tapped: pay 2 life from turn 2 with 11+ life, else tapped', ['LF-shock'])], LAND, PILOT, ['LF-shock'],
  inherent={'note': 'Forest Island type line', 'fixtures': ['LF-shock', 'LF-dual-types']})
C('Command Tower', [H("core.land_colours: the commander's identity (G, U)", ['LF-tower'])], LAND, PILOT, ['LF-tower'])
C('Reliquary Tower', [H('core.cleanup: no discard to hand size while it is on the battlefield', ['LF-reliquary']), TAP_C], LAND + ['hand size'], PILOT, ['LF-reliquary'])
C('Ash Barrens', [TAP_C, IN('basic landcycling {1}: the pilot always plays it as a land (legal choice; understates it slightly) - reopen if cycling is modelled')], LAND, PILOT, ['LF-colourless'])
# ------------------------------------------------------------------ conditional untapped lands
C('Botanical Sanctum', [H('core.enters_tapped: untapped with two or fewer other lands', ['LF-fast']), GU('LF-fast')], LAND, PILOT, ['LF-fast'])
C('Dreamroot Cascade', [H('core.enters_tapped: untapped with two or more other lands', ['LF-slow']), GU('LF-slow')], LAND, PILOT, ['LF-slow'])
C('Hinterland Harbor', [H('core.enters_tapped: untapped if we control a land with the Forest or Island type', ['LF-check']), GU('LF-check')], LAND, PILOT, ['LF-check'])
C('Rejuvenating Springs', [H('core.enters_tapped: three opponents here - always untapped', ['LF-opponents']), GU('LF-opponents')], LAND, PILOT, ['LF-opponents'])
C('Vineglimmer Snarl', [H('core.enters_tapped: untapped if a Forest or Island card is in hand to reveal', ['LF-snarl']), GU('LF-snarl')], LAND, PILOT, ['LF-snarl'])
C('Castle Garenbrig', [H('core.enters_tapped: untapped with a Forest', ['LF-check-single']), H('core.land_colours: G', ['LF-check-single']),
   IN('{2}{G}{G}, {T}: six {G} for creature spells / creature abilities: the pilot never activates it (understates it) - reopen if creature-only mana is modelled')], LAND, PILOT, ['LF-check-single'])
C('Shifting Woodland', [H('core.enters_tapped: untapped with a Forest', ['LF-check-single']), H('core.land_colours: G', ['LF-check-single']),
   IN('delirium copy ability: the pilot never activates it (understates it) - reopen if graveyard card types are tracked')], LAND, PILOT, ['LF-check-single'])
C('Mistrise Village', [H('core.enters_tapped: untapped with a Mountain or a Forest', ['LF-check']), H('core.land_colours: U', ['LF-check']),
   IN("{U}, {T}: the next spell can't be countered: the pilot never activates it (understates it against Y'shtola's counters) - reopen if the pilot learns to protect key spells")], LAND, PILOT, ['LF-check'])
# ------------------------------------------------------------------ tapped lands, karoo, filter
C('Field of the Dead', [H('core.enters_tapped: always tapped', ['LF-tapped']), TAP_C,
   H('sim_landfall.on_land: a 2/2 Zombie per land entering once we control seven or more lands with different names', ['LF-field-zombies'])], LAND + ['bodies'], PILOT, ['LF-field-zombies'])
C('Simic Growth Chamber', [H('core.enters_tapped: always tapped', ['LF-karoo']), H('core.land_etb: returns a land we control to hand - a tapped one first, else itself', ['LF-karoo']),
   H('core.sources: {G}{U} (two mana)', ['LF-karoo'])], LAND + ['replay landfall'], PILOT, ['LF-karoo'])
C('Flooded Grove', [TAP_C, H('core.land_colours: with another untapped G/U source the filter turns that mana into two coloured (counted as G or U from the Grove)', ['LF-filter'])], LAND, PILOT, ['LF-filter'])
# ------------------------------------------------------------------ fetches
for n in ('Flooded Strand', 'Misty Rainforest', 'Polluted Delta', 'Scalding Tarn', 'Verdant Catacombs', 'Windswept Heath', 'Wooded Foothills'):
    C(n, [H('core.fetch_crack: pay 1 life, sacrifice, a land with either named type (duals included), untapped, its own enters-tapped rule applies; two landfalls', ['LF-fetch', 'LF-fetch-types'])], LAND, PILOT, ['LF-fetch'])
C('Prismatic Vista', [H('core.fetch_crack: pay 1 life, a basic land untapped; two landfalls', ['LF-vista'])], LAND, PILOT, ['LF-vista'])
for n in ('Evolving Wilds', 'Terramorphic Expanse'):
    C(n, [H('core.fetch_crack: a basic land onto the battlefield tapped, no life; two landfalls', ['LF-fetch-basic-tapped'])], LAND, PILOT, ['LF-fetch-basic-tapped'])
# ------------------------------------------------------------------ land creature, channel lands
C('Dryad Arbor', [], LAND + ['creature'], PILOT, ['LF-arbor'], inherent={'note': 'Land Creature - Forest Dryad (1/1, green): one landfall; summoning sick for mana the turn it enters', 'fixtures': ['LF-arbor'] + INH})
C('Boseiju, Who Endures', [H('core.land_colours: G', ['LF-channel-declined']),
   IN('channel: the pilot always plays it as a land (legal choice) - reopen: the pod model now has opponent artifacts / enchantments / nonbasic lands to target')], LAND, PILOT, ['LF-channel-declined'])
C('Otawara, Soaring City', [H('core.land_colours: U', ['LF-channel-declined']),
   IN('channel: the pilot always plays it as a land (legal choice) - reopen if bounce of an opponent piece is modelled for this deck')], LAND, PILOT, ['LF-channel-declined'])

# ================================================================== round 1 (28 Nov): ramp spells, rocks, mana creatures
RAMP = ['ramp', 'landfall']; RP = 'base.priority: ramp early; the cost is paid by the casting loop'
C('Rampant Growth', [H('base.resolve: a basic land onto the battlefield tapped (one landfall)', ['LF-rampant'])], RAMP, RP, ['LF-rampant'])
C('Cultivate', [H('base.resolve: one basic onto the battlefield tapped, the other into hand', ['LF-cultivate'])], RAMP, RP, ['LF-cultivate'])
C("Kodama's Reach", [H('base.resolve: one basic onto the battlefield tapped, the other into hand', ['LF-cultivate'])], RAMP, RP, ['LF-cultivate'])
C('Three Visits', [H('sim_landfall.resolve: a Forest card onto the battlefield untapped', ['LF-three-visits'])], RAMP, RP, ['LF-three-visits'])
C('Search for Tomorrow', [H('base.resolve: a basic land onto the battlefield untapped', ['LF-search-tomorrow']),
   IN('suspend 2 for {G}: the pilot always hard-casts it (legal choice; understates it on turn 1) - reopen if suspend is modelled')], RAMP, RP, ['LF-search-tomorrow'])
C('Caravan Vigil', [H('base.resolve: a basic land into hand', ['LF-vigil']), H('base.resolve: onto the battlefield instead if a creature died this turn (core.died_T)', ['LF-vigil'])], RAMP, RP, ['LF-vigil'])
C('Harrow', [H('base.resolve: a land is sacrificed first (a tapped one, the least useful)', ['LF-harrow']), H('base.resolve: two basics onto the battlefield untapped (two landfalls)', ['LF-harrow'])], RAMP, RP, ['LF-harrow'])
C('Roiling Regrowth', [H('base.resolve: sacrifice a land, then two basics onto the battlefield tapped', ['LF-regrowth'])], RAMP, RP, ['LF-regrowth'])
C('Entish Restoration', [H('base.resolve: sacrifice a land, two basics tapped - three if we control a creature with power 4+', ['LF-entish'])], RAMP, RP, ['LF-entish'])
C('Growth Spiral', [H('sim_landfall.resolve: draw a card, then a land from hand onto the battlefield', ['LF-growth-spiral'])], RAMP + ['draw'], 'cast in our main phase (legal for an instant)', ['LF-growth-spiral'])
C('Sakura-Tribe Elder', [H('sim_landfall.on_enter: sacrificed at once for a basic land, tapped (legal; it never chump-blocks first - understates it)', ['LF-ste'])], RAMP, RP, ['LF-ste'])
C('Sol Ring', [H('core.producer: {C}{C}', ['LF-rocks'])], ['mana'], RP, ['LF-rocks'])
C('Arcane Signet', [H("core.producer: any colour of the commander's identity (G, U)", ['LF-rocks'])], ['mana'], RP, ['LF-rocks'])
C('Simic Signet', [H('core.producer / core.sources: {1}, {T}: {G}{U} - needs mana from another source, one net mana', ['LF-rocks'])], ['mana'], RP, ['LF-rocks'])
C('Birds of Paradise', [H('base.evasive: flying', ['LF-birds']), H('core.producer: any colour (here G or U), not while summoning sick', ['LF-birds'])], ['mana'], RP, ['LF-birds'])
C('Yavimaya, Cradle of Growth', [H('core.ltype / core.land_colours: every land is also a Forest - check lands see it, every land can tap for {G}', ['LF-yavimaya'])], LAND, PILOT, ['LF-yavimaya'],
  inherent={'note': 'Legendary Land: as a Forest itself it taps for {G}', 'fixtures': ['LF-yavimaya'] + INH})
C('Coiling Oracle', [H('sim_landfall.on_enter: reveal the top card - a land onto the battlefield (landfall), anything else into hand', ['LF-coiling'])], ['value', 'landfall'], RP, ['LF-coiling'],
  inherent={'note': '1/1 Snake Elf Druid body', 'fixtures': ['LF-coiling'] + INH})

if __name__ == '__main__':
    D, Cm = core.load(DECK); miss = [n for n in dict.fromkeys(D) if n not in L]
    print('adjudicated %d of %d distinct cards; not yet: %d' % (len(dict.fromkeys(D)) - len(miss), len(dict.fromkeys(D)), len(miss)))
    os.makedirs(cert.CERT, exist_ok=True); json.dump(L, open(cert.ledger_path(DECK), 'w'), indent=1, ensure_ascii=False)
    print('wrote', cert.ledger_path(DECK), len(L), 'cards')
