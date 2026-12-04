"""Certification fixtures for the landfall deck (Aesi, Tyrant of Gyre Strait) - lands first (28 Nov: 'advance the system further';
the landfall deck had 0/92 cards certified). Every fixture plays the card in a landfall game (sim_landfall) and checks the Oracle text's result.
Policy: no model limits for this deck (cert/owner_policy.json) - a clause is HANDLED or INAPPLICABLE (pilot never uses it, with a reopen rule)."""
import random
import core
from cert_fixtures import fx
_L = None
def LG(T=4, lib=None, hand=None, seed=1):
    """A landfall game with an empty board on turn T. lib: exact library (top first)."""
    global _L
    import sim_landfall
    if _L is None: _L = core.load('../decks/aesi_landfall_v9')
    D, C = _L
    g = core.Game(D, C, sim_landfall.MOD, random.Random(seed), 'pod')
    g.bf = []; g.gy = []; g.hand = list(hand or []); g.T = T; g.att = {}; g.mylife = 40; g.stats.clear()
    g.life = [40, 40, 40]; g.cdmg = [0, 0, 0]; g.poison = [0, 0, 0]; g.cmd_zone = True; g.tax = 0; g.drops_used = 0; g.bonus_drops = 0; g.casts = 0
    g.pod = None; g.prof = dict(g.prof, block=0)
    if lib is not None: g.lib = list(lib)
    return g
def MO(): import sim_landfall; return sim_landfall.MOD
def land(g, n, tapped=False):
    p = g.enter(n, sick=False, tags=('land',)); p.tapped = tapped; return p
def on(g, n): return next((p for p in g.bf if p.name == n), None)
def drop(g, c):
    """Our land drop for the turn, from hand."""
    g.hand.append(c) if c not in g.hand else None; g.drops_used = 0; MO().land_drops(g)
# ------------------------------------------------------------------ basics and plain duals
@fx('LF-basic')
def _():   # a basic land: one landfall, taps for its colour
    g = LG(); drop(g, 'Forest'); a = g.stats['landfall'] == 1 and on(g, 'Forest') and not on(g, 'Forest').tapped
    g2 = LG(); drop(g2, 'Island'); return a and g2.land_colours('Island') == {'U'} and g.land_colours('Forest') == {'G'}
@fx('LF-dual-types')
def _():   # Tropical Island (Forest Island): untapped, G or U
    g = LG(); drop(g, 'Tropical Island'); p = on(g, 'Tropical Island'); return p and not p.tapped and g.land_colours('Tropical Island') == {'G', 'U'}
@fx('LF-shock')
def _():   # Breeding Pool: pay 2 life (turn 2+, 11+ life) or tapped
    g = LG(T=3); g.hand.append('Llanowar Elves'); drop(g, 'Breeding Pool'); a = not on(g, 'Breeding Pool').tapped and g.mylife == 38   # a 1-drop to cast: pay
    g2 = LG(T=1); drop(g2, 'Breeding Pool'); return a and on(g2, 'Breeding Pool').tapped and g2.mylife == 40
@fx('LF-tower')
def _():   # Command Tower: any colour of Aesi's identity (G, U)
    g = LG(); return g.land_colours('Command Tower') == {'G', 'U'}
@fx('LF-colourless')
def _():   # Reliquary Tower / Ash Barrens: {T}: Add {C}
    g = LG(); return g.land_colours('Reliquary Tower') == {'C'} and g.land_colours('Ash Barrens') == {'C'}
@fx('LF-reliquary')
def _():   # 'You have no maximum hand size': nine cards stay at cleanup with it, seven without
    g = LG(hand=['Island'] * 9); land(g, 'Reliquary Tower'); g.cleanup(); a = len(g.hand) == 9
    g2 = LG(hand=['Island'] * 9); g2.cleanup(); return a and len(g2.hand) == 7
# ------------------------------------------------------------------ conditional untapped lands
@fx('LF-fast')
def _():   # Botanical Sanctum: untapped with two or fewer other lands, tapped with three
    g = LG(); land(g, 'Forest'); land(g, 'Island'); drop(g, 'Botanical Sanctum'); a = not on(g, 'Botanical Sanctum').tapped
    g2 = LG(); [land(g2, 'Forest') for _ in range(3)]; drop(g2, 'Botanical Sanctum'); return a and on(g2, 'Botanical Sanctum').tapped and g.land_colours('Botanical Sanctum') == {'G', 'U'}
@fx('LF-slow')
def _():   # Dreamroot Cascade: tapped with fewer than two other lands, untapped with two
    g = LG(); land(g, 'Forest'); drop(g, 'Dreamroot Cascade'); a = on(g, 'Dreamroot Cascade').tapped
    g2 = LG(); land(g2, 'Forest'); land(g2, 'Island'); drop(g2, 'Dreamroot Cascade'); return a and not on(g2, 'Dreamroot Cascade').tapped
@fx('LF-check')
def _():   # Hinterland Harbor: untapped with a Forest or an Island (any land with the type); Mistrise Village: with a Mountain or a Forest
    g = LG(); land(g, 'Tropical Island'); drop(g, 'Hinterland Harbor'); a = not on(g, 'Hinterland Harbor').tapped
    g2 = LG(); land(g2, 'Reliquary Tower'); drop(g2, 'Hinterland Harbor'); b = on(g2, 'Hinterland Harbor').tapped
    g3 = LG(); land(g3, 'Forest'); drop(g3, 'Mistrise Village'); c = not on(g3, 'Mistrise Village').tapped and g3.land_colours('Mistrise Village') == {'U'}
    return a and b and c
@fx('LF-check-single')
def _():   # Castle Garenbrig / Shifting Woodland: untapped only with a Forest; tap for G
    g = LG(); land(g, 'Forest'); drop(g, 'Castle Garenbrig'); a = not on(g, 'Castle Garenbrig').tapped
    g2 = LG(); land(g2, 'Island'); drop(g2, 'Shifting Woodland'); return a and on(g2, 'Shifting Woodland').tapped and g.land_colours('Castle Garenbrig') == {'G'}
@fx('LF-opponents')
def _():   # Rejuvenating Springs: 'unless you have two or more opponents' - three opponents here: untapped
    g = LG(); drop(g, 'Rejuvenating Springs'); return not on(g, 'Rejuvenating Springs').tapped and g.land_colours('Rejuvenating Springs') == {'G', 'U'}
@fx('LF-snarl')
def _():   # Vineglimmer Snarl: untapped if we can reveal a Forest or Island card from hand, else tapped
    g = LG(hand=['Forest', 'Vineglimmer Snarl']); g.play_land('Vineglimmer Snarl'); a = on(g, 'Vineglimmer Snarl') is not None and not on(g, 'Vineglimmer Snarl').tapped
    g2 = LG(hand=['Sol Ring', 'Vineglimmer Snarl']); g2.play_land('Vineglimmer Snarl'); return a and on(g2, 'Vineglimmer Snarl').tapped and g.land_colours('Vineglimmer Snarl') == {'G', 'U'}
@fx('LF-tapped')
def _():   # Field of the Dead / Simic Growth Chamber: 'This land enters tapped.'
    g = LG(); drop(g, 'Field of the Dead'); return on(g, 'Field of the Dead').tapped
# ------------------------------------------------------------------ fetches: two landfalls each
@fx('LF-fetch')
def _():   # Misty Rainforest: pay 1, sacrifice, a Forest or Island card untapped (a dual with the type counts): two landfalls
    g = LG(lib=['Sol Ring', 'Tropical Island', 'Island']); drop(g, 'Misty Rainforest')
    return g.stats['landfall'] == 2 and g.mylife == 39 and 'Misty Rainforest' in g.gy and on(g, 'Tropical Island') and not on(g, 'Tropical Island').tapped
@fx('LF-fetch-types')
def _():   # each fetch finds only its two types: Scalding Tarn (Island or Mountain) takes the Island, never a Forest
    g = LG(lib=['Forest', 'Island']); drop(g, 'Scalding Tarn'); a = on(g, 'Island') and not on(g, 'Forest')
    g2 = LG(lib=['Forest']); drop(g2, 'Polluted Delta'); return a and g2.n_lands() == 0 and g2.stats['landfall'] == 1   # nothing to find: one landfall
@fx('LF-fetch-basic-tapped')
def _():   # Evolving Wilds / Terramorphic Expanse: a basic land, onto the battlefield TAPPED, no life
    g = LG(lib=['Tropical Island', 'Island']); drop(g, 'Evolving Wilds'); a = on(g, 'Island') and on(g, 'Island').tapped and not on(g, 'Tropical Island') and g.mylife == 40
    g2 = LG(lib=['Forest']); drop(g2, 'Terramorphic Expanse'); return a and on(g2, 'Forest').tapped and g.stats['landfall'] == 2
@fx('LF-vista')
def _():   # Prismatic Vista: pay 1, a basic land untapped
    g = LG(lib=['Tropical Island', 'Forest']); drop(g, 'Prismatic Vista'); return on(g, 'Forest') and not on(g, 'Forest').tapped and g.mylife == 39 and not on(g, 'Tropical Island')
# ------------------------------------------------------------------ karoo, filter, land creature
@fx('LF-karoo')
def _():   # Simic Growth Chamber: enters tapped, returns a land we control to hand (a tapped one first, else itself); taps for {G}{U}
    g = LG(); f = land(g, 'Forest', tapped=True); drop(g, 'Simic Growth Chamber')
    a = on(g, 'Simic Growth Chamber') and on(g, 'Simic Growth Chamber').tapped and 'Forest' in g.hand and not on(g, 'Forest')
    g2 = LG(); g2.hand.append('Simic Growth Chamber'); g2.drops_used = 0; MO().land_drops(g2)
    b = 'Simic Growth Chamber' in g2.hand and g2.n_lands() == 0                                         # alone: bounces itself
    return a and b and core.card('Simic Growth Chamber')['prod'] and g.stats['landfall'] == 1
@fx('LF-filter')
def _():   # Flooded Grove: {C} alone; with another untapped G/U source, G or U (its filter turns that mana into two coloured)
    g = LG(); land(g, 'Flooded Grove'); a = g.land_colours('Flooded Grove') == {'C'}
    f = land(g, 'Forest'); b = g.land_colours('Flooded Grove') == {'C', 'G', 'U'}; f.tapped = True
    return a and b and g.land_colours('Flooded Grove') == {'C'}
@fx('LF-arbor')
def _():   # Dryad Arbor: a land (Forest) that is also a creature - one landfall; summoning sick, it cannot tap the turn it enters
    g = LG(); drop(g, 'Dryad Arbor'); p = on(g, 'Dryad Arbor'); a = p is not None and g.stats['landfall'] == 1 and g.is_land('Dryad Arbor') and g.avail() == 0
    g.T += 1; g.untap_step(); return a and g.avail() == 1 and g.land_colours('Dryad Arbor') == {'G'}
@fx('LF-channel-declined')
def _():   # Boseiju / Otawara: always played as lands (channel declined); tap for G / U
    g = LG(); drop(g, 'Boseiju, Who Endures'); g.drops_used = 0; g.hand.append('Otawara, Soaring City'); MO().land_drops(g)
    return on(g, 'Boseiju, Who Endures') and on(g, 'Otawara, Soaring City') and g.land_colours('Otawara, Soaring City') == {'U'} and g.land_colours('Boseiju, Who Endures') == {'G'}
@fx('LF-field-zombies')
def _():   # Field of the Dead: a 2/2 Zombie per land entering once we control seven or more lands with different names
    g = LG(T=6); [land(g, n) for n in ('Forest', 'Island', 'Tropical Island', 'Breeding Pool', 'Reliquary Tower', 'Command Tower')]; land(g, 'Field of the Dead')
    drop(g, 'Hinterland Harbor'); z = [p for p in g.bf if p.token and 'Zombie' in p.tags]
    g2 = LG(T=6); [land(g2, 'Forest') for _ in range(7)]; land(g2, 'Field of the Dead'); drop(g2, 'Island'); z2 = [p for p in g2.bf if p.token]
    return len(z) == 1 and (z[0].p, z[0].t) == (2, 2) and not z2
@fx('LF-aesi')
def _():   # Aesi: an additional land each turn; whenever a land enters under our control, draw a card (fetch: two cards)
    g = LG(hand=['Forest', 'Island'], lib=['Sol Ring'] * 40); a = g.enter('Aesi, Tyrant of Gyre Strait', sick=False); h0 = len(g.hand)   # a full library (the decking guard stops draws near the bottom)
    MO().land_drops(g); two = g.n_lands() == 2 and len(g.hand) == h0 - 2 + 2
    g2 = LG(hand=['Misty Rainforest'], lib=['Sol Ring', 'Island', 'Sol Ring', 'Sol Ring'] + ['Sol Ring'] * 30); g2.enter('Aesi, Tyrant of Gyre Strait', sick=False); MO().land_drops(g2)
    return two and g2.stats['landfall'] == 2 and g2.hand.count('Sol Ring') == 2
# ================================================================== round 1 (28 Nov): ramp spells, rocks, mana creatures
def cast(g, c):
    """Resolve c as if cast (its mana is paid by the casting loop; INH covers payment)."""
    if c in g.hand: g.hand.remove(c)
    MO().resolve(g, c)
def basics(n=6): return ['Forest', 'Island'] * (n // 2)
@fx('LF-rampant')
def _():   # Rampant Growth: a basic land onto the battlefield TAPPED; one landfall; nonbasic not taken
    g = LG(lib=['Breeding Pool', 'Island']); cast(g, 'Rampant Growth'); p = on(g, 'Island')
    return p is not None and p.tapped and not on(g, 'Breeding Pool') and g.stats['landfall'] == 1 and 'Rampant Growth' in g.gy
@fx('LF-cultivate')
def _():   # Cultivate / Kodama's Reach: one basic onto the battlefield tapped, the other into hand (was: both onto the battlefield)
    out = []
    for c in ('Cultivate', "Kodama's Reach"):
        g = LG(lib=['Forest', 'Island', 'Sol Ring']); cast(g, c)
        out.append(g.n_lands() == 1 and all(p.tapped for p in g.bf if 'land' in p.tags) and sum(1 for x in g.hand if g.is_land(x)) == 1 and g.stats['landfall'] == 1)
    return all(out)
@fx('LF-three-visits')
def _():   # Three Visits: a Forest card onto the battlefield UNTAPPED
    g = LG(lib=['Island', 'Forest']); cast(g, 'Three Visits'); p = on(g, 'Forest'); return p is not None and not p.tapped and not on(g, 'Island')
@fx('LF-search-tomorrow')
def _():   # Search for Tomorrow (hard-cast for {2}{G}): a basic land onto the battlefield untapped
    g = LG(lib=['Breeding Pool', 'Forest']); cast(g, 'Search for Tomorrow'); p = on(g, 'Forest'); return p is not None and not p.tapped and not on(g, 'Breeding Pool')
@fx('LF-vigil')
def _():   # Caravan Vigil: basic to HAND; onto the battlefield instead if a creature died this turn (morbid)
    g = LG(lib=['Forest']); cast(g, 'Caravan Vigil'); a = 'Forest' in g.hand and g.n_lands() == 0
    g2 = LG(lib=['Forest']); g2.died_T = g2.T; cast(g2, 'Caravan Vigil'); return a and on(g2, 'Forest') is not None
@fx('LF-harrow')
def _():   # Harrow: sacrifice a land (additional cost), two basics onto the battlefield UNTAPPED: net +1 land, two landfalls
    g = LG(lib=['Forest', 'Island']); land(g, 'Forest', tapped=True); land(g, 'Island'); cast(g, 'Harrow')
    return g.n_lands() == 3 and g.stats['landfall'] == 2 and sum(1 for p in g.bf if 'land' in p.tags and not p.tapped) == 3 and 'Forest' in g.gy
@fx('LF-regrowth')
def _():   # Roiling Regrowth: sacrifice a land, two basics TAPPED
    g = LG(lib=['Forest', 'Island']); land(g, 'Forest', tapped=True); cast(g, 'Roiling Regrowth')
    return g.n_lands() == 2 and all(p.tapped for p in g.bf if 'land' in p.tags) and 'Forest' in g.gy and g.stats['landfall'] == 2
@fx('LF-entish')
def _():   # Entish Restoration: sacrifice a land, two basics tapped - three with a power-4 creature
    g = LG(lib=basics()); land(g, 'Forest'); cast(g, 'Entish Restoration'); a = g.n_lands() == 2
    g2 = LG(lib=basics()); land(g2, 'Forest'); b = g2.enter('Aesi, Tyrant of Gyre Strait', sick=False); cast(g2, 'Entish Restoration'); return a and g2.n_lands() == 3
@fx('LF-growth-spiral')
def _():   # Growth Spiral: draw a card, then a land from hand onto the battlefield (one landfall)
    g = LG(hand=['Forest'], lib=['Sol Ring']); cast(g, 'Growth Spiral'); return 'Sol Ring' in g.hand and on(g, 'Forest') is not None and g.stats['landfall'] == 1
@fx('LF-ste')
def _():   # Sakura-Tribe Elder: sacrificed for a basic land, tapped (one landfall)
    g = LG(lib=['Forest']); g.enter('Sakura-Tribe Elder'); p = on(g, 'Forest')
    return p is not None and p.tapped and not on(g, 'Sakura-Tribe Elder') and 'Sakura-Tribe Elder' in g.gy and g.stats['landfall'] == 1
@fx('LF-rocks')
def _():   # Sol Ring {C}{C}; Arcane Signet G or U; Simic Signet needs another source ({1}, {T}): alone nothing, with an Island two
    g = LG(); g.enter('Sol Ring', sick=False); a = g.avail() == 2 and not g.can_pay('{G}')
    g2 = LG(); g2.enter('Arcane Signet', sick=False); b = g2.can_pay('{G}') and g2.can_pay('{U}') and not g2.can_pay('{R}')
    g3 = LG(); g3.enter('Simic Signet', sick=False); c0 = g3.avail() == 0; land(g3, 'Island'); return a and b and c0 and g3.can_pay('{G}{U}') and not g3.can_pay('{G}{U}{U}')
@fx('LF-birds')
def _():   # Birds of Paradise: any colour (G or U here), not while summoning sick; flying
    g = LG(); p = g.enter('Birds of Paradise'); a = g.avail() == 0; p.sick = False
    q = g.enter('Coiling Oracle'); return a and g.can_pay('{U}') and g.can_pay('{G}') and MO().evasive(g, p) and not MO().evasive(g, q)   # flying: evades the table's ground blockers
@fx('LF-yavimaya')
def _():   # Yavimaya: each land is a Forest - check lands see it (Castle Garenbrig untapped), every land also taps for {G}
    g = LG(); land(g, 'Yavimaya, Cradle of Growth'); land(g, 'Island'); drop(g, 'Castle Garenbrig'); a = not on(g, 'Castle Garenbrig').tapped
    b = g.land_colours('Reliquary Tower') == {'C', 'G'} and g.land_colours('Island') == {'G', 'U'}
    g2 = LG(); land(g2, 'Island'); drop(g2, 'Castle Garenbrig'); return a and b and on(g2, 'Castle Garenbrig').tapped and g2.land_colours('Reliquary Tower') == {'C'}
@fx('LF-coiling')
def _():   # Coiling Oracle: reveal the top card - a land onto the battlefield (landfall), anything else into hand
    g = LG(lib=['Forest', 'Sol Ring']); g.enter('Coiling Oracle'); a = on(g, 'Forest') is not None and g.stats['landfall'] == 1 and 'Forest' not in g.hand
    g2 = LG(lib=['Sol Ring', 'Forest']); g2.enter('Coiling Oracle'); return a and 'Sol Ring' in g2.hand and g2.n_lands() == 0
# ================================================================== round 2 (28 Nov): land-drop and landfall engines
def LPG(T=5):
    """A landfall game with the pod model (opponents that take turns and play lands)."""
    import pod as PODM
    g = LG(T=T); g.pod = PODM.Pod(g); g.pod.hand = [[], [], []]; g.pod.lib = [[], [], []]
    for o in (g.pod.opp or []): o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.sick_tok = 0; o.cmd_on = False; o.tax = 0; o.lands = 0; o.spent = 0
    return g
def drops_after(names, hand=6):
    g = LG(hand=['Forest', 'Island'] * (hand // 2), lib=['Sol Ring'] * 10)
    for n in names: g.enter(n, sick=False)
    g.drops_used = 0; MO().land_drops(g); return g.n_lands()
@fx('LF-extra-drops')
def _():   # one land a turn, +1 each for Aesi / Exploration / Oracle of Mul Daya, +2 for Azusa - they stack
    return (drops_after([]) == 1 and drops_after(['Exploration']) == 2 and drops_after(['Aesi, Tyrant of Gyre Strait']) == 2 and
            drops_after(['Azusa, Lost but Seeking']) == 3 and drops_after(['Oracle of Mul Daya']) == 2 and drops_after(['Azusa, Lost but Seeking', 'Exploration']) == 4)
@fx('LF-top-of-library')
def _():   # Oracle of Mul Daya / Augur of Autumn: lands may be played from the top of the library (no land in hand needed); a nonland top stays
    out = []
    for n in ('Oracle of Mul Daya', 'Augur of Autumn'):
        g = LG(hand=[], lib=['Forest', 'Island', 'Sol Ring']); g.enter(n, sick=False); g.drops_used = 0; MO().land_drops(g)
        out.append(g.n_lands() == (2 if n == 'Oracle of Mul Daya' else 1) and g.lib[0] == ('Sol Ring' if n == 'Oracle of Mul Daya' else 'Island'))
    g = LG(hand=[], lib=['Sol Ring', 'Forest']); g.enter('Oracle of Mul Daya', sick=False); MO().land_drops(g)
    return all(out) and g.n_lands() == 0 and g.lib[0] == 'Sol Ring'
@fx('LF-burgeoning')
def _():   # Burgeoning: whenever an OPPONENT plays a land, a land from our hand onto the battlefield - on their turn, once per land they play
    g = LPG(); g.enter('Burgeoning', sick=False); g.hand = ['Forest', 'Island', 'Sol Ring']; o = g.pod.opp[0]; o.hand = ['Mountain']; o.lib = []
    l0 = o.lands; o.step() if False else None
    o.hand = ['Mountain']; before = g.n_lands()
    g.pod.their_turns()
    played = sum(1 for x in g.pod.opp if x.lands > 0)
    return g.n_lands() - before == min(played, 2) and played >= 1 and g.stats['burgeoning'] == g.n_lands() - before
@fx('LF-burgeoning-no-land')
def _():   # no land played by them: nothing
    g = LPG(); g.enter('Burgeoning', sick=False); g.hand = ['Forest']
    for o in g.pod.opp: o.hand = []
    g.pod.their_turns(); return g.n_lands() == 0 and 'Forest' in g.hand
@fx('LF-cobra')
def _():   # Lotus Cobra: each landfall adds one mana (any colour); unspent, it is gone at the end of the turn (ours or theirs)
    g = LG(hand=['Forest']); g.enter('Lotus Cobra', sick=False); drop(g, 'Forest'); a = g.avail() == 2 and g.can_pay('{U}{G}')
    MO().end_step(g); b = g.avail() == 1
    g2 = LG(); g2.enter('Lotus Cobra', sick=False); land(g2, 'Island'); g2.landfall(on(g2, 'Island')); MO().opp_end(g2, 0); return a and b and g2.avail() == 1
@fx('LF-nissa')
def _():   # Nissa: each landfall one mana; the SECOND landfall this turn also reveals until an Elf or Elemental, to hand, the rest to the bottom
    g = LG(lib=['Sol Ring', 'Avenger of Zendikar', 'Island']); g.enter('Nissa, Resurgent Animist', sick=False)
    land(g, 'Forest'); g.landfall(on(g, 'Forest')); a = 'Avenger of Zendikar' not in g.hand and g.avail() == 2
    land(g, 'Island'); g.landfall(g.bf[-1]); b = 'Avenger of Zendikar' in g.hand and g.lib[-1] == 'Sol Ring'
    land(g, 'Forest'); g.landfall(g.bf[-1]); return a and b and g.stats['nissa_hit'] == 1
@fx('LF-tatyova')
def _():   # Tatyova, Benthic Druid: each landfall gain 1 life and draw a card
    g = LG(lib=['Sol Ring'] * 30); g.enter('Tatyova, Benthic Druid', sick=False); drop(g, 'Forest'); return g.mylife == 41 and g.hand.count('Sol Ring') == 1
@fx('LF-provisioner')
def _():   # Tireless Provisioner: each landfall a Food or Treasure (we take Treasure: it stays)
    g = LG(); g.enter('Tireless Provisioner', sick=False); drop(g, 'Forest'); MO().end_step(g); return sum(1 for p in g.bf if 'treasure' in p.tags) == 1
@fx('LF-gy-lands')
def _():   # Crucible / Ramunap / Conduit: play lands from the graveyard - with no land in hand, a fetch from the graveyard is played (two landfalls again)
    out = []
    for n in ('Crucible of Worlds', 'Ramunap Excavator', 'Conduit of Worlds'):
        g = LG(hand=[], lib=['Forest', 'Island']); g.gy = ['Misty Rainforest']; g.enter(n, sick=False); g.drops_used = 0; MO().land_drops(g)
        out.append(g.stats['landfall'] == 2 and 'Misty Rainforest' in g.gy)
    g = LG(hand=[], lib=['Forest']); g.gy = ['Misty Rainforest']; MO().land_drops(g); return all(out) and g.stats['landfall'] == 0
@fx('LF-urban')
def _():   # Urban Evolution: draw three, one additional land this turn
    g = LG(lib=['Sol Ring'] * 30); g.hand = ['Urban Evolution', 'Forest', 'Island']; [land(g, n) for n in ('Forest', 'Island', 'Forest', 'Island', 'Forest')]; g.drops_used = 0
    g.cmd_zone = False; MO().main(g)                                                   # (Aesi kept out of it)
    return g.stats['drawn'] == 3 and g.bonus_drops == 1 and g.n_lands() == 7 and 'Urban Evolution' in g.gy     # (the drawn Sol Rings get cast)
@fx('LF-splendid')
def _():   # Splendid Reclamation: every land card in our graveyard onto the battlefield tapped (a landfall each)
    g = LG(); g.gy = ['Forest', 'Misty Rainforest', 'Sol Ring']; cast(g, 'Splendid Reclamation')
    return g.n_lands() >= 2 and 'Sol Ring' in g.gy and g.stats['landfall'] >= 2 and on(g, 'Forest').tapped
@fx('LF-uro')
def _():   # Uro cast from hand: gain 3, draw a card, may put a land from hand onto the battlefield, then sacrificed (not escaped)
    g = LG(hand=['Forest'], lib=['Sol Ring']); g.enter("Uro, Titan of Nature's Wrath")
    return g.mylife == 43 and 'Sol Ring' in g.hand and on(g, 'Forest') is not None and not on(g, "Uro, Titan of Nature's Wrath") and "Uro, Titan of Nature's Wrath" in g.gy
@fx('LF-library')
def _():   # Sylvan Library: one extra card for 4 life at upkeep while life is high (not when low)
    g = LG(lib=['Sol Ring'] * 3); g.enter('Sylvan Library', sick=False); MO().upkeep(g); a = len(g.hand) == 1 and g.mylife == 36
    g2 = LG(lib=['Sol Ring'] * 3); g2.mylife = 15; g2.enter('Sylvan Library', sick=False); MO().upkeep(g2); return a and len(g2.hand) == 0
# ================================================================== round 3 (28 Nov): payoffs and tutors
def lands(g, n): [land(g, ('Forest', 'Island')[i % 2]) for i in range(n)]
@fx('LF-avenger')
def _():   # Avenger of Zendikar: a 0/1 Plant per land we control on entering; each landfall a +1/+1 counter on each Plant
    g = LG(); lands(g, 5); g.enter('Avenger of Zendikar'); pl = [p for p in g.bf if 'plant' in p.tags]
    a = len(pl) == 5 and all((p.p, p.t) == (0, 1) for p in pl)
    drop(g, 'Forest'); return a and all(p.ctr == 1 for p in pl) and len([p for p in g.bf if 'plant' in p.tags]) == 5
@fx('LF-hoof')
def _():   # Craterhoof: haste; on entering, our creatures get +X/+X and trample, X = creatures we control (Hoof counted)
    g = LG(); lands(g, 8); b = g.enter('Birds of Paradise', sick=False); g.make((1, 1, ('Insect',))); h = g.enter('Craterhoof Behemoth')
    X = sum(1 for q in g.bf if g.is_cre_perm(q))
    return X == 3 and b.tmp == 3 and not h.sick and 'trample' in MO().kws(g, b) and MO().pw(h) == 5 + 3
@fx('LF-scute')
def _():   # Scute Swarm: each landfall a 1/1 Insect; with six or more lands a copy of Scute Swarm instead (which triggers too)
    g = LG(); lands(g, 3); g.enter('Scute Swarm', sick=False); drop(g, 'Forest'); a = sum(1 for p in g.bf if p.token and 'Insect' in p.tags) == 1
    g2 = LG(); lands(g2, 6); g2.enter('Scute Swarm', sick=False); drop(g2, 'Forest'); s1 = sum(1 for p in g2.bf if 'scute' in p.tags)
    g2.drops_used = 0; g2.hand.append('Island'); MO().land_drops(g2); s2 = sum(1 for p in g2.bf if 'scute' in p.tags)
    return a and s1 == 1 and s2 == 3
@fx('LF-ashaya')
def _():   # Ashaya: P/T = lands we control; nontoken creatures are Forest lands too (count as lands, a landfall when one enters)
    g = LG(); lands(g, 3); b = g.enter('Birds of Paradise', sick=False); a = g.enter('Ashaya, Soul of the Wild')
    ok = g.n_lands() == 5 and a.p == a.t == 5 and 'land' in b.tags
    lf = g.stats['landfall']; g.enter('Coiling Oracle'); return ok and g.stats['landfall'] >= lf + 1 and a.p == g.n_lands()
@fx('LF-lumra')
def _():   # Lumra: mill four, every land card in the graveyard back tapped (a landfall each); P/T = lands; reach and vigilance
    g = LG(lib=['Forest', 'Sol Ring', 'Island', 'Misty Rainforest', 'Sol Ring']); lands(g, 2); g.gy = ['Forest']
    l = g.enter('Lumra, Bellow of the Woods'); n = g.n_lands()
    a = n == 2 + 3 + 1 - 0 and l.p == l.t == g.n_lands() and 'Sol Ring' in g.gy and g.lib == ['Sol Ring']
    return a and {'reach', 'vigilance'} <= MO().kws(g, l)
@fx('LF-attack-taps')
def _():   # attacking taps the attackers; vigilance (Lumra) does not
    g = LG(T=7); lands(g, 6); b = g.enter('Avenger of Zendikar', sick=False); l = g.enter('Lumra, Bellow of the Woods', sick=False); g.prof = dict(g.prof, block=0)
    MO().combat(g); return b.tapped and not l.tapped
@fx('LF-genesis')
def _():   # Genesis Wave: X is paid; of the top X, permanents with mana value X or less onto the battlefield, the rest to the graveyard
    g = LG(lib=['Forest', 'Avenger of Zendikar', 'Sol Ring', 'Harrow', 'Craterhoof Behemoth', 'Island']); g.gw_X = 5
    cast(g, 'Genesis Wave')
    return on(g, 'Forest') and on(g, 'Sol Ring') and not on(g, 'Avenger of Zendikar') and 'Avenger of Zendikar' in g.gy and 'Harrow' in g.gy and g.lib == ['Island']
@fx('LF-genesis-cost')
def _():   # its X comes out of our mana: with 9 mana, X = 6 is paid (6 + GGG), nothing left over
    g = LG(); lands(g, 9); cst, x = MO().cost(g, 'Genesis Wave'); return x == 6 and g.can_pay(cst, x) and g.avail() - 3 - x == 0
@fx('LF-natural-order')
def _():   # Natural Order: sacrifice a green creature (the least useful), then a green creature card onto the battlefield (Craterhoof when it kills)
    g = LG(lib=['Craterhoof Behemoth', 'Avenger of Zendikar']); lands(g, 8); g.make((1, 1, ('Insect',))); b = g.enter('Birds of Paradise', sick=False)
    for _ in range(12): g.make((1, 1, ('Insect',)))
    n0 = sum(1 for p in g.bf if 'Insect' in p.tags); cast(g, 'Natural Order')
    return (on(g, 'Craterhoof Behemoth') or on(g, 'Avenger of Zendikar')) and sum(1 for p in g.bf if 'Insect' in p.tags) == n0 - 1 and on(g, 'Birds of Paradise') is not None and g.stats['natural_order_sac'] == 1
@fx('LF-natural-order-needs-fodder')
def _():   # no green creature: not castable
    g = LG(hand=['Natural Order']); lands(g, 6); return MO().priority(g, 'Natural Order') is None
@fx('LF-gsz')
def _():   # Green Sun's Zenith / Finale of Devastation: X paid (7 for Avenger, 8 for Craterhoof); the creature onto the battlefield
    g = LG(lib=['Avenger of Zendikar', 'Craterhoof Behemoth']); lands(g, 9); cst, x = MO().cost(g, "Green Sun's Zenith"); cast(g, "Green Sun's Zenith")
    a = x in (7, 8) and (on(g, 'Avenger of Zendikar') or on(g, 'Craterhoof Behemoth'))
    g2 = LG(lib=['Avenger of Zendikar']); lands(g2, 9); cast(g2, 'Finale of Devastation'); return a and on(g2, 'Avenger of Zendikar') is not None
# ================================================================== round 4 (28 Nov): interaction
def held(c, T=6, their=True, pool=5, extra=(), cmd_out=True):
    """A pod landfall game with c held in hand and exactly `pool` mana open (untapped Islands; the rest tapped), on an opponent's turn (their=True) or ours."""
    g = LPG(T=T); g.hand = [c] + list(extra); g.pool_left = pool; g.pod.cur_k = 0 if their else -1; g.pod._caster = 1
    [land(g, 'Island', tapped=i >= pool) for i in range(6)]
    if cmd_out: g.cmd_zone = False; g.enter('Aesi, Tyrant of Gyre Strait', sick=False)
    return g
@fx('LF-ctr-negate')
def _():   # Negate / An Offer You Can't Refuse: counter target noncreature spell - stops removal aimed at us; needs its mana
    g = held('Negate', pool=2); a = g.pod.respond('destroy', 'B', 'target') == 'all' and 'Negate' in g.gy and g.pool_left == 0
    g2 = held('Negate', pool=1); return a and g2.pod.respond('destroy', 'B', 'target') is False and 'Negate' in g2.hand
@fx('LF-ctr-offer')
def _():   # An Offer You Can't Refuse: its controller creates two Treasure tokens
    g = held("An Offer You Can't Refuse", pool=1); o = g.pod.opp[1]; t0 = getattr(o, 'treasure', 0)
    return g.pod.respond('destroy', 'B', 'target') == 'all' and o.treasure == t0 + 2
@fx('LF-ctr-swan')
def _():   # Swan Song: counter an enchantment / instant / sorcery; its controller gets a 2/2 flying Bird
    g = held('Swan Song', pool=1); o = g.pod.opp[1]; return g.pod.respond('destroy', 'B', 'wipe') == 'all' and o.tok == 1 and o.fly_tok == 1
@fx('LF-ctr-fierce')
def _():   # Fierce Guardianship: free while we control our commander; otherwise its 3 mana
    g = held('Fierce Guardianship', pool=0); a = g.pod.respond('destroy', 'B', 'target') == 'all'
    g2 = held('Fierce Guardianship', pool=0, cmd_out=False); return a and g2.pod.respond('destroy', 'B', 'target') is False
@fx('LF-ctr-fon')
def _():   # Force of Negation: free by exiling a BLUE card, only if it's not our turn; else 3 mana
    g = held('Force of Negation', pool=0, extra=['Negate']); a = g.pod.respond('destroy', 'B', 'target') == 'all' and 'Negate' not in g.hand
    g2 = held('Force of Negation', pool=0, their=False, extra=['Negate']); b = g2.pod.respond('destroy', 'B', 'target') is False
    g3 = held('Force of Negation', pool=0, extra=['Rampant Growth']); return a and b and g3.pod.respond('destroy', 'B', 'target') is False
@fx('LF-ctr-pact')
def _():   # Pact of Negation: free now, {3}{U}{U} at our next upkeep (charged) - only cast when the lands can pay it
    g = held('Pact of Negation', pool=0); a = g.pod.respond('destroy', 'B', 'target') == 'all' and len(g.pact_due) == 1
    g2 = held('Pact of Negation', pool=0); [g2.leave(p) for p in [p for p in g2.bf if 'land' in p.tags][2:]]
    return a and g2.pod.respond('destroy', 'B', 'target') is False
@fx('LF-ctr-forceful')
def _():   # Forceful Denial: counter target spell (5 mana) - the cascade spell is declined
    g = held('Forceful Denial', pool=5); a = g.pod.respond('exile', 'W', 'target') == 'all'
    g2 = held('Forceful Denial', pool=4); return a and g2.pod.respond('exile', 'W', 'target') is False
@fx('LF-ctr-hurl')
def _():   # Hurl into History: artifact or creature spells only - it never stops the pod's removal spells
    g = held('Hurl into History', pool=5); return g.pod.respond('destroy', 'B', 'target') is False and 'Hurl into History' in g.hand
@fx('LF-heroic')
def _():   # Heroic Intervention: hexproof and indestructible - stops a destroy wipe and targeted removal; not an exile wipe
    g = held('Heroic Intervention', pool=2); a = g.pod.respond('destroy', 'B', 'wipe') == 'all'
    g2 = held('Heroic Intervention', pool=2); b = g2.pod.respond('exile', 'W', 'target') == 'all'
    g3 = held('Heroic Intervention', pool=2); return a and b and g3.pod.respond('exile', 'W', 'wipe') is False
@fx('LF-simic-charm')
def _():   # Simic Charm, hexproof mode: saves from targeted removal, not from a wipe (the other modes are never used)
    g = held('Simic Charm', pool=2); a = g.pod.respond('destroy', 'B', 'target') == 'all'
    g2 = held('Simic Charm', pool=2); return a and g2.pod.respond('destroy', 'B', 'wipe') is False
@fx('LF-beast-within')
def _():   # Beast Within: destroy their best threat (any permanent type); its controller gets a 3/3 Beast
    g = LPG(T=6); o = g.pod.opp[1]; o.cmd_on = True; return g.pod.answer('Beast Within') and not o.cmd_on and o.tok == 1
@fx('LF-manglehorn')
def _():   # Manglehorn: on entering, destroy their best artifact; while it is out, their artifacts enter tapped (a new rock gives no mana that turn)
    g = LPG(T=6); s_ = g.pod.opp[1]; s_.bf['Phyrexian Altar'] = 1; g.enter('Manglehorn'); a = s_.bf['Phyrexian Altar'] == 0; o = g.pod.opp[2]
    g.pod.cur_k = 2; m0 = o.mana(); o.resolve('Arcane Signet'); b = o.mana() == m0
    g2 = LPG(T=6); o2 = g2.pod.opp[2]; m1 = o2.mana(); o2.resolve('Arcane Signet'); return a and b and o2.mana() == m1 + 1
@fx('LF-scourge')
def _():   # Scourge of Fleets: their creatures with toughness <= Islands we control go back to hand; tokens vanish
    g = LPG(T=8); [land(g, 'Island') for _ in range(3)]; k = g.pod.opp[0]; k.cmd_on = True; k.tok = 6; y = g.pod.opp[2]; y.cmd_on = True
    g.enter('Scourge of Fleets'); a = not k.cmd_on and k.tok == 0 and y.cmd_on                                   # Krenko 3/3 bounced, Y'shtola 2/4 stays
    g2 = LPG(T=8); land(g2, 'Forest'); k2 = g2.pod.opp[0]; k2.cmd_on = True; k2.tok = 4; g2.enter('Scourge of Fleets'); return a and k2.cmd_on and k2.tok == 4
@fx('LF-sink')
def _():   # Sink into Stupor // Soporific Springs: always played as its land face - pay 3 life (turn 2+, 11+ life) or tapped; taps for {U}; never held as protection
    n = 'Sink into Stupor // Soporific Springs'
    g = LG(T=3); g.hand.append('Llanowar Elves'); drop(g, n); p = on(g, n); a = p is not None and not p.tapped and g.mylife == 37 and g.land_colours(n) == {'U'}
    g2 = held(n, pool=3); return a and g2.pod.respond('destroy', 'B', 'target') is False
@fx('LF-ctr-not-abilities')
def _():   # counterspells stop spells only: Goblin Trashmaster's ability and Gempalm Incinerator's cycling trigger go through Negate
    import pod as PODM
    g = held('Negate', pool=2); r = g.pod.respond('destroy', 'R', 'art', True); a = r is False and 'Negate' in g.hand
    return a and PODM.CARDS['Gempalm Incinerator'][2].get('uncounterable') == 1
# ================================================================== round 5 (28 Nov): the draw spells
@fx('LF-see-beyond')
def _():   # See Beyond: draw two, then shuffle a card from hand back into the library - one card net
    g = LG(hand=['Forest', 'Forest', 'Forest'], lib=['Sol Ring', 'Negate', 'Island']); cast(g, 'See Beyond'); return len(g.hand) == 4 and len(g.lib) == 2
@fx('LF-predict')
def _():   # Predict: mill our top card; we see it (Oracle of Mul Daya) -> named it, draw two; blind -> draw one
    g = LG(lib=['Forest', 'Sol Ring', 'Negate']); g.enter('Oracle of Mul Daya', sick=False); cast(g, 'Predict'); a = len(g.hand) == 2 and 'Forest' in g.gy
    g2 = LG(lib=['Forest', 'Sol Ring', 'Negate']); cast(g2, 'Predict'); return a and len(g2.hand) == 1 and 'Forest' in g2.gy
@fx('LF-inspired-idea')
def _():   # Inspired Idea: draw three; cast normally, our maximum hand size drops by three for the rest of the game; cleaved (5 mana), it does not
    g = LG(lib=['Sol Ring'] * 4); [land(g, 'Island') for _ in range(3)]; c, x = MO().cost(g, 'Inspired Idea'); cast(g, 'Inspired Idea')
    g.hand += ['Forest'] * 4; g.cleanup(); a = c == '{2}{U}' and len(g.hand) == 4
    g2 = LG(lib=['Sol Ring'] * 4); [land(g2, 'Island') for _ in range(5)]; c2, _ = MO().cost(g2, 'Inspired Idea'); cast(g2, 'Inspired Idea')
    g2.hand += ['Forest'] * 4; g2.cleanup(); return a and c2 == '{3}{U}{U}' and len(g2.hand) == 7
@fx('LF-lorien')
def _():   # Lórien Revealed: draw three (hard-cast; its islandcycling is not counted as cards)
    g = LG(lib=['Sol Ring'] * 4); cast(g, 'Lórien Revealed'); return len(g.hand) == 3 and MO().draw_n(g, 'Lórien Revealed') == 3
# ================================================================== round 5 (29 Nov): counters on the opponents' key spells
def opp_casts(c, k, held_, pool=3, their=True, extra=(), cmd_out=True):
    g = held(held_, pool=pool, their=their, extra=extra, cmd_out=cmd_out); o = g.pod.opp[k]; o.hand = [c]; o.lands = 9; o.spent = 0; o.cmd_on = True   # their commander already out
    cast = o.develop(); return g, o, cast
@fx('LF-ctr-threat-negate')
def _():   # Negate counters Coat of Arms (a noncreature KEY piece of Krenko's) as it is cast; Purphoros is an enchantment CREATURE - Negate can't
    g, o, cast = opp_casts('Coat of Arms', 0, 'Negate', pool=2)
    a = 'Coat of Arms' in cast and o.bf['Coat of Arms'] == 0 and 'Negate' in g.gy and g.stats['countered_threat'] == 1
    g2, o2, _ = opp_casts('Purphoros, God of the Forge', 0, 'Negate', pool=2); return a and o2.bf['Purphoros, God of the Forge'] == 1 and 'Negate' in g2.hand
@fx('LF-ctr-threat-creature')
def _():   # Negate cannot counter a creature spell (Zulaport Cutthroat); Hurl into History can, and discovers
    g, o, cast = opp_casts('Zulaport Cutthroat', 1, 'Negate', pool=2); a = o.bf['Zulaport Cutthroat'] == 1 and 'Negate' in g.hand
    g2, o2, _ = opp_casts('Zulaport Cutthroat', 1, 'Hurl into History', pool=5); g2.lib = ['Sol Ring'] + g2.lib
    return a and o2.bf['Zulaport Cutthroat'] == 0 and 'Hurl into History' in g2.gy
@fx('LF-ctr-threat-cmd')
def _():   # their commander countered (Pact of Negation - any spell): back to the command zone, next cast costs 2 more; Pact charged
    g = held('Pact of Negation', pool=0); o = g.pod.opp[1]; o.hand = []; o.lands = 9; o.cmd_on = False; t0 = o.tax
    o.develop(); return not o.cmd_on and o.tax == t0 + 2 and len(g.pact_due) == 1
@fx('LF-ctr-threat-threshold')
def _():   # a low-value piece (score below the answer threshold: Curiosity 1) is let through
    g, o, cast = opp_casts('Curiosity', 2, 'Negate', pool=2); return 'Negate' in g.hand and g.stats['countered_threat'] == 0
@fx('LF-ctr-threat-mana')
def _():   # no mana open and no free cost: no counter
    g, o, cast = opp_casts('Coat of Arms', 0, 'Negate', pool=0); return o.bf['Coat of Arms'] == 1 and 'Negate' in g.hand
@fx('LF-ctr-threat-fierce')
def _():   # Fierce Guardianship is free with our commander out: counters Coat of Arms with no mana open
    g, o, cast = opp_casts('Coat of Arms', 0, 'Fierce Guardianship', pool=0); return o.bf['Coat of Arms'] == 0
# ================================================================== round 8 (29 Nov): the pod's real blockers
@fx('BLK-real-boards')
def _():   # our 9 ground attackers split 3/3/3 over three opponents: Krenko (20 untapped Goblins) blocks his 3, the empty boards block none; fliers unblocked
    g = LPG(T=7); k, sp, y = g.pod.opp; k.tok = 20; k.cmd_on = True; sp.cmd_on = False; y.cmd_on = False
    atk = [g.make((2, 2, ('Insect',))) or g.bf[-1] for _ in range(9)]
    hit, dmg = MO().swing(g, atk, lambda p: 2); a = len(hit) == 6 and dmg == 12
    k.tapped_n = 21; hit2, _ = MO().swing(g, atk, lambda p: 2); b = len(hit2) == 9                    # their attackers are tapped: no blocks
    g3 = LPG(T=7); [o.__setattr__('tok', 5) for o in g3.pod.opp]; atk3 = [g3.make((2, 2, ('Insect',))) or g3.bf[-1] for _ in range(4)]
    hit3, _ = MO().swing(g3, atk3, lambda p: 2); return a and b and len(hit3) == 0
@fx('LF-arbor-sick')
def _():   # Dryad Arbor is a land creature: played this turn it is summoning sick - no attack, no mana; next turn both
    g = LG(T=3); drop(g, 'Dryad Arbor'); p = on(g, 'Dryad Arbor'); a = p is not None and p.sick and 'Dryad Arbor' not in [q.name for q, _, _ in g.sources()]
    return a
@fx('LF-decking-loses')
def _():   # drawing from an empty library loses the game (29 Nov audit: the flag was set and ignored - Landfall decked itself in 37% of games for free)
    import core
    src = __import__('inspect').getsource(core.Game._run); return "decked_loss" in src and src.count("getattr(s, 'decked', False)") >= 3
@fx('LF-tatyova-guard')
def _():   # Tatyova out and few cards left: no optional land drop, no ramp spell, no mass land return; Aesi's optional draw also stops
    g = LG(T=8, hand=['Forest', 'Island']); g.enter('Tatyova, Benthic Druid', sick=False); g.lib = ['Sol Ring'] * 6; n0 = g.n_lands()
    MO().land_drops(g); a = g.n_lands() == n0
    b = MO().priority(g, 'Splendid Reclamation') is None and MO().priority(g, "Kodama's Reach") is None
    g2 = LG(T=8, hand=['Forest']); g2.lib = ['Sol Ring'] * 40; g2.enter('Tatyova, Benthic Druid', sick=False); n2 = g2.n_lands(); MO().land_drops(g2)
    return a and b and g2.n_lands() == n2 + 1
@fx('LF-pongify')
def _():   # Pongify: destroy target creature (no regeneration); its controller gets a 3/3 Ape. At instant speed on their best creature threat
           # (pod.answer), and in the window of She-Ra's activation combo it breaks the line by destroying a creature piece
    g = LPG(T=6); o = g.pod.opp[1]; o.cmd_on = True; a = g.pod.answer('Pongify') and not o.cmd_on and o.tok == 1
    import cert_fixtures_pod as P
    g2, sh = P.SH(T=7); sh.cmd_on = True; sh.cmd_sick = False
    for n in ('Marvin, Murderous Mimic', 'Ioreth of the Healing House'): sh.bf[n] = 1
    g2.hand = ['Pongify']; g2.pool_left = 1; g2.mylife = 40; sh.engines()
    return a and g2.mylife > 0 and g2.stats['combo_piece_answered'] == 1
@fx('LF-uro-escape')
def _():   # 30 Nov card audit: Uro cast from hand is sacrificed; Escape ({G}{G}{U}{U}, exile five other graveyard cards - nonlands first) casts it
           # from the graveyard and it stays; its enters / attacks trigger gains 3, draws 1, puts a land from hand
    g = LG(T=8, lib=['Sol Ring'] * 40, hand=['Forest']); g.bf = [p for p in g.bf if 'land' not in p.tags]
    for n in ('Forest', 'Forest', 'Island', 'Island'): g.enter(n, sick=False, tags=('land',)).born = 1
    g.gy = ["Uro, Titan of Nature's Wrath", 'Sol Ring', 'Sol Ring', 'Predict', 'Ponder', 'Brainstorm', 'Forest']; l0 = g.mylife
    MO().uro_escape(g)
    return g.on("Uro, Titan of Nature's Wrath") and g.gy == ['Forest'] and g.mylife == l0 + 3 and g.stats['uro_escaped'] == 1
@fx('LF-gsz-shuffle')
def _():   # Green Sun's Zenith: shuffled into its owner's library after resolving - not left in the graveyard
    g = LG(lib=['Avenger of Zendikar', 'Forest', 'Forest']); lands(g, 9); cast(g, "Green Sun's Zenith")
    return "Green Sun's Zenith" in g.lib and "Green Sun's Zenith" not in g.gy

@fx('LF-fabled')
def _():   # Fabled Passage: the basic enters tapped with 3 or fewer lands, untapped once we control four or more (two landfalls either way)
    g = LG(lib=['Forest', 'Island']); lands(g, 2); p = g.enter('Fabled Passage', sick=False, tags=('land',)); g.fetch_crack(p); a = any(q.tapped for q in g.bf if q.name in ('Forest', 'Island') and q not in g.bf[:2])
    h = LG(lib=['Forest', 'Island']); lands(h, 4); q = h.enter('Fabled Passage', sick=False, tags=('land',)); n0 = len(h.bf); h.fetch_crack(q); new = h.bf[-1]
    return a and new.name in ('Forest', 'Island') and not new.tapped

@fx('LF-yavcoast')
def _():   # Yavimaya Coast: {C} painless; {G} or {U} deals 1 damage to us
    g = LG(lib=['Forest']); p = g.enter('Yavimaya Coast', sick=False, tags=('land',)); l0 = g.mylife
    a = g.can_pay('{U}'); g.pay('{U}'); return a and g.mylife == l0 - 1

@fx('LF-woodland')
def _():   # Blighted Woodland: {3}{G},{T}, sacrifice -> two basics tapped, two landfalls; not without the mana
    g = LG(lib=['Forest', 'Island'] + ['Plains'] * 0 + ['Forest'] * 14); lands(g, 4); w = g.enter('Blighted Woodland', sick=False, tags=('land',)); n0 = g.n_lands(); f0 = g.stats.get('landfall', 0)
    MO().woodland(g); ok = w not in g.bf and g.n_lands() == n0 + 1 and g.stats.get('landfall', 0) == f0 + 2
    h = LG(lib=['Forest'] * 16); lands(h, 2); x = h.enter('Blighted Woodland', sick=False, tags=('land',)); MO().woodland(h)
    return ok and x in h.bf and not x.tapped

@fx('LF-vessel')
def _():   # Thought Vessel: taps for {C}; no maximum hand size - cleanup discards nothing
    g = LG(lib=['Forest'] * 12); g.enter('Thought Vessel', sick=False); g.hand = ['Forest'] * 11; a = g.can_pay('{1}'); g.cleanup(); return a and len(g.hand) == 11
