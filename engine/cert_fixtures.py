"""Certification fixtures. Each fixture: a small board state, one action, and an expected result written from the Oracle text
(not read off the handler). Registered with @fx('ID'); run_all() returns {id: (passed, detail)}.
Wakanda fixtures use the real Wakanda module and engine; nothing is mocked except the board state."""
import random, re
import core
from core import card
REG = {}
def fx(i):
    def d(f): REG[i] = f; return f
    return d
# These check the turn-6 rule of 26 Nov - 29 Dec 2026, which stays available as FLOOR=6. Everything else runs under the current rule: no turn limit.
OLD_RULE = {'POLICY-seat-turn6-hold', 'V2-floor-holds-damage', 'H-hydra-early-hold', 'CB-waits-before-floor', 'CB-seat-turn6', 'AR-poison-floor', 'AR-dynamo-combo', 'SH-wins-from-6', 'ROUTE2-kaldra-hold-early', 'WN-C-khan-skip-early', 'WR-kreat-ping', 'WN-khan-floor'}
def run_all():
    import core
    import cert_fixtures_winota                       # registers the Winota fixtures
    import cert_fixtures_combo                        # the infinite-combo model and the Wakanda combo pieces
    import cert_fixtures_limits                       # model-limit probes and the combat keywords that replaced stale limits
    import cert_fixtures_pod                          # the pod model's Y'shtola card flow (Forge calibration)
    import cert_fixtures_landfall                     # the landfall deck (Aesi): lands first
    import cert_fixtures_arcum                        # the Arcum deck (29 Nov)
    import threats
    keep = (threats.DMGUS, threats.YCARDS); threats.DMGUS, threats.YCARDS = 1.0, True   # fixtures check the rules at default settings, whatever world a search runs in
    out = {}
    try:
        for i, f in REG.items():
            floor = core.FLOOR; core.FLOOR = 6 if i in OLD_RULE else 0
            try: r = f(); out[i] = (bool(r), '' if r else 'expected result not met')
            except Exception as e: out[i] = (False, 'error: %r' % e)
            finally: core.FLOOR = floor
    finally: threats.DMGUS, threats.YCARDS = keep
    return out

# ------------------------------------------------------------------ helpers
_W = None
def W(T=3, lib=None, hand=None, seed=1, mode='pod'):
    """A Wakanda game with an empty board on turn T. lib: exact library (top first); default the v9 list shuffled."""
    global _W
    import sim_wakanda
    if _W is None: _W = core.load('../decks/wakanda_v9')
    D, C = _W
    g = core.Game(D, C, sim_wakanda.MOD, random.Random(seed), mode)
    g.bf = []; g.gy = []; g.hand = list(hand or []); g.T = T; g.att = {}; g.mylife = 40; g.stats.clear()
    g.life = [40, 40, 40]; g.cdmg = [0, 0, 0]; g.poison = [0, 0, 0]; g.cmd_zone = True; g.tax = 0; g.drops_used = 0; g.casts = 0
    g.pod = None                                       # card fixtures run on a controlled board: the pod's answers are tested in their own fixtures
    if mode == 'pod': g.prof = dict(g.prof, block=0)     # no random chump blocks unless a fixture asks for them (mode='arch')
    if lib is not None: g.lib = list(lib)
    return g
def M(): import sim_wakanda; return sim_wakanda.MOD
def land(g, n, tapped=False):
    p = g.enter(n, sick=False, tags=('land',)); p.tapped = tapped; return p
def perm(g, n, sick=False): return g.enter(n, sick=sick)
def tchalla(g, sick=False):
    g.cmd_zone = False; p = g.enter(g.cmd, sick=sick); return p
def avail_cols(g): return [(x[0].name, sorted(x[1]), x[2]) for x in g.sources()]

# ------------------------------------------------------------------ inherent rules shared by every card
@fx('INH-landdrop')
def _():   # one land per turn; a second land in hand stays there
    g = W(lib=['Plains'] * 5, hand=['Forest', 'Plains']); M().land_drops(g)
    return g.n_lands() == 1 and len(g.hand) == 1
@fx('INH-sick')
def _():   # a creature that entered this turn cannot tap for mana (summoning sickness); next turn it can
    g = W(); b = perm(g, 'Birds of Paradise', sick=True); a = g.avail(); g.untap_step(); return a == 0 and g.avail() == 1
@fx('INH-pool-empties')
def _():   # unspent mana does not carry over: after a full untap the same sources give the same amount again, never more
    g = W(); land(g, 'Plains'); land(g, 'Forest'); a1 = g.avail(); g.pay('{1}'); g.untap_step(); return a1 == 2 and g.avail() == 2

# ------------------------------------------------------------------ lands
@fx('L-basic-W')
def _(): g = W(); land(g, 'Plains'); return avail_cols(g) == [('Plains', ['W'], 1)] and g.can_pay('{W}') and not g.can_pay('{G}')
@fx('L-basic-G')
def _(): g = W(); land(g, 'Forest'); return g.can_pay('{G}') and not g.can_pay('{W}')
@fx('L-savannah')
def _(): g = W(hand=['Savannah']); M().land_drops(g); p = g.bf[0]; return not p.tapped and g.can_pay('{G}') and g.can_pay('{W}') and g.avail() == 1
@fx('L-tower')
def _(): g = W(); land(g, 'Command Tower'); return g.can_pay('{G}') and g.can_pay('{W}') and not g.can_pay('{U}')
@fx('L-artland-den')
def _(): g = W(); land(g, 'Ancient Den'); return g.can_pay('{W}') and M().n_art(g) == 1
@fx('L-artland-tree')
def _(): g = W(); land(g, 'Tree of Tales'); return g.can_pay('{G}') and M().n_art(g) == 1
@fx('L-tomb')
def _():   # {C}{C}, 2 damage to us each time
    g = W(); land(g, 'Ancient Tomb'); ok = g.avail() == 2 and not g.can_pay('{W}'); g.pay('{2}'); return ok and g.mylife == 38
@fx('L-pain-generic-free')
def _(): g = W(); land(g, 'Brushland'); g.pay('{1}'); return g.mylife == 40
@fx('L-pain-colour-1')
def _(): g = W(); land(g, 'Brushland'); g.pay('{G}'); return g.mylife == 39
@fx('L-pain-prefers-painless')
def _():   # with a Plains and a Brushland for {W}{1}: the Plains pays {W}, Brushland the {1}: no damage
    g = W(); land(g, 'Brushland'); land(g, 'Plains'); g.pay('{1}{W}'); return g.mylife == 40
@fx('L-canopy-life')
def _(): g = W(); land(g, 'Horizon Canopy'); g.pay('{1}'); return g.mylife == 39
@fx('L-canopy-draw')
def _():   # {1}, T, sacrifice: draw - used late (7+ lands)
    g = W(lib=['Plains'] * 3)
    for _ in range(7): land(g, 'Plains')
    land(g, 'Horizon Canopy'); M().canopy(g); return 'Horizon Canopy' in g.gy and len(g.hand) == 1
@fx('L-shock-early-tapped')
def _(): g = W(T=1, hand=['Temple Garden']); M().land_drops(g); return g.bf[0].tapped and g.mylife == 40
@fx('L-shock-paid')
def _(): g = W(T=3, hand=['Temple Garden', 'Llanowar Elves']); M().land_drops(g); return not g.bf[0].tapped and g.mylife == 38   # a 1-drop to cast: pay (29 Nov)
@fx('L-check-tapped')
def _(): g = W(hand=['Sunpetal Grove']); M().land_drops(g); return g.bf[0].tapped
@fx('L-check-untapped')
def _(): g = W(hand=['Sunpetal Grove']); land(g, 'Plains'); M().land_drops(g); return not [p for p in g.bf if p.name == 'Sunpetal Grove'][0].tapped
@fx('L-portico')
def _():   # enters tapped; surveil 1 (with 6+ lands a land on top goes to the graveyard)
    g = W(hand=['Lush Portico'], lib=['Forest', 'Plains'])
    for _ in range(5): land(g, 'Plains')
    M().land_drops(g); p = [p for p in g.bf if p.name == 'Lush Portico'][0]
    return p.tapped and 'Forest' in g.gy and g.lib == ['Plains']
@fx('L-portico-types')
def _(): return 'Forest' in card('Lush Portico')['type'] and 'Plains' in card('Lush Portico')['type']
@fx('L-fetch')
def _():   # 1 life; a Forest or Plains card (any land with the type); not other lands; enters untapped
    g = W(hand=['Windswept Heath'], lib=['Ancient Tomb', 'Savannah', 'Plains'])
    M().land_drops(g); names = [p.name for p in g.bf]
    return names == ['Savannah'] and not g.bf[0].tapped and g.mylife == 39 and 'Ancient Tomb' in g.lib and 'Windswept Heath' in g.gy
@fx('L-fetch-shock')
def _():   # a fetched Temple Garden still asks for 2 life
    g = W(T=3, hand=['Windswept Heath', 'Llanowar Elves'], lib=['Temple Garden']); M().land_drops(g)
    return [p.name for p in g.bf] == ['Temple Garden'] and g.mylife == 37 and not g.bf[0].tapped
@fx('L-fetch-no-wrong-type')
def _(): g = W(hand=['Windswept Heath'], lib=['Ancient Tomb', 'Rogue\'s Passage']); M().land_drops(g); return g.bf == [] and g.lib == ['Ancient Tomb', "Rogue's Passage"]
@fx('L-boseiju')
def _(): g = W(hand=['Boseiju, Who Endures']); M().land_drops(g); return g.can_pay('{G}') and not g.bf[0].tapped
@fx('L-eiganjo')
def _(): g = W(hand=['Eiganjo, Seat of the Empire']); M().land_drops(g); return g.can_pay('{W}') and not g.bf[0].tapped
@fx('L-passage')
def _():   # {4},{T}: a creature can't be blocked - spent only when blockers exist and 5 lands are up
    g = W(T=6, mode='arch'); t = tchalla(g)
    land(g, "Rogue's Passage")
    for _ in range(4): land(g, 'Plains')
    M().one_combat(g, t, True); return sum(1 for p in g.bf if p.name == "Rogue's Passage" and p.tapped) == 1 and sum(g.life) < 120
@fx('L-mound')
def _():   # C; {3},{T}: a tapped Vibranium
    g = W(); land(g, 'The Great Mound'); [land(g, 'Plains') for _ in range(3)]
    ok = g.avail() == 4; M().spare(g); v = [p for p in g.bf if 'vib' in p.tags]
    return ok and len(v) == 1 and v[0].tapped
@fx('L-fair-life')
def _():   # upkeep: 3+ artifacts -> gain 1
    g = W(); land(g, "Inventors' Fair"); [perm(g, x) for x in ('Sol Ring', 'Arcane Signet', 'Mox Opal')]; M().upkeep(g); return g.mylife == 41
@fx('L-fair-no-life')
def _(): g = W(); land(g, "Inventors' Fair"); perm(g, 'Sol Ring'); M().upkeep(g); return g.mylife == 40
@fx('L-fair-tutor')
def _():   # {4},{T}, sacrifice, 3+ artifacts: an artifact to hand (Genji Glove)
    g = W(T=5, lib=['Plains', 'Genji Glove']); land(g, "Inventors' Fair"); [perm(g, x) for x in ('Sol Ring', 'Arcane Signet', 'Mox Opal')]
    [land(g, 'Plains') for _ in range(3)]; M().spare(g); return 'Genji Glove' in g.hand and not g.on("Inventors' Fair")
@fx('L-saga')
def _():   # I: taps for C. II: {2},{T}: Construct (+1/+1 per artifact). III: an artifact with mana cost {0}/{1} onto the battlefield, then the Saga is gone
    g = W(T=2, lib=['Sol Ring', 'Plains'], hand=["Urza's Saga"]); M().land_drops(g); s = g.bf[0]
    ok1 = g.avail() == 1; g.T = 3; [land(g, 'Plains') for _ in range(2)]; M().saga_construct(g)
    c = [p for p in g.bf if 'construct' in p.tags]
    ok2 = len(c) == 1 and M().power(g, c[0]) == M().n_art(g)
    g.T = 4; g.untap_step(); M().abilities(g)
    return ok1 and ok2 and g.on('Sol Ring') and not g.on("Urza's Saga")

# ------------------------------------------------------------------ mana rocks and dorks
@fx('R-sol')
def _(): g = W(); perm(g, 'Sol Ring'); return g.avail() == 2 and not g.can_pay('{W}')
@fx('R-dynamo')
def _(): g = W(); perm(g, 'Thran Dynamo'); return g.avail() == 3 and not g.can_pay('{G}')
@fx('R-arcane')
def _(): g = W(); perm(g, 'Arcane Signet'); return g.can_pay('{G}') and g.can_pay('{W}') and g.avail() == 1
@fx('R-selesnya')
def _():   # {1},{T}: {G}{W} - one net mana, needs another source
    g = W(); perm(g, 'Selesnya Signet'); a0 = g.avail(); land(g, 'Plains'); return a0 == 0 and g.can_pay('{G}{W}') and not g.can_pay('{G}{W}{W}')
@fx('R-fellwar')
def _():   # only colours an opponent's land could make: the pod makes W (Y'shtola), never G
    g = W(); perm(g, 'Fellwar Stone'); return g.can_pay('{W}') and not g.can_pay('{G}')
@fx('R-talisman')
def _(): g = W(); perm(g, 'Talisman of Unity'); g.pay('{1}'); a = g.mylife; g.untap_step(); g.pay('{G}'); return a == 40 and g.mylife == 39
@fx('R-opal-off')
def _(): g = W(); perm(g, 'Mox Opal'); perm(g, 'Sol Ring'); return not any(x[0].name == 'Mox Opal' for x in g.sources())
@fx('R-opal-on')
def _(): g = W(); [perm(g, x) for x in ('Mox Opal', 'Sol Ring', 'Arcane Signet')]; return any(x[0].name == 'Mox Opal' for x in g.sources())
@fx('R-amber-off')
def _(): g = W(); perm(g, 'Mox Amber'); return not any(x[0].name == 'Mox Amber' for x in g.sources())
@fx('R-amber-tchalla')
def _(): g = W(); perm(g, 'Mox Amber'); tchalla(g); return [sorted(x[1]) for x in g.sources() if x[0].name == 'Mox Amber'] == [['G', 'W']]
@fx('R-amber-cloud')
def _(): g = W(); perm(g, 'Mox Amber'); perm(g, 'Cloud, Midgar Mercenary'); return [sorted(x[1]) for x in g.sources() if x[0].name == 'Mox Amber'] == [['W']]
@fx('R-amber-tezzeret')
def _(): g = W(); perm(g, 'Mox Amber'); g.bf.append(core.Perm('Tezzeret, Cruel Captain', sick=False)); return not any(x[0].name == 'Mox Amber' for x in g.sources())
@fx('R-petal')
def _(): g = W(); perm(g, 'Lotus Petal'); ok = g.can_pay('{G}') and g.can_pay('{W}'); g.pay('{W}'); return ok and not g.on('Lotus Petal') and 'Lotus Petal' in g.gy
@fx('R-birds')
def _(): g = W(); perm(g, 'Birds of Paradise'); return g.can_pay('{G}') and g.can_pay('{W}') and 'Flying' in card('Birds of Paradise')['kw']
@fx('R-sprawl-needs-forest')
def _(): g = W(hand=['Utopia Sprawl']); land(g, 'Plains'); M().resolve(g, 'Utopia Sprawl'); return 'Utopia Sprawl' in g.hand and g.avail() == 1
@fx('R-sprawl')
def _():   # Forest taps for G plus one of the chosen colour (the colour we have fewer of: W here)
    g = W(); f = land(g, 'Forest'); M().resolve(g, 'Utopia Sprawl'); return g.avail() == 2 and g.can_pay('{G}{W}') and not g.can_pay('{G}{G}')
@fx('R-sprawl-forest-gone')
def _(): g = W(); f = land(g, 'Forest'); M().resolve(g, 'Utopia Sprawl'); g.bf.remove(f); return g.avail() == 0
@fx('R-vibranium')
def _():   # T'Challa enters -> a TAPPED Vibranium; its {C} pays artifact spells and abilities, not a nonartifact spell
    g = W(); t = tchalla(g); v = [p for p in g.bf if 'vib' in p.tags]
    ok = len(v) == 1 and v[0].tapped and 'indestructible' in v[0].tags; g.untap_step()
    return ok and M().can(g, '{1}', art=True) and not M().can(g, '{1}', art=False)

# ------------------------------------------------------------------ T'Challa
@fx('C-tchalla-counters')
def _():   # casting an artifact spell of mana value 4+ puts two +1/+1 counters on T'Challa; 3 or less does not
    g = W(T=5, hand=['Thran Dynamo', 'Sol Ring']); t = tchalla(g); [land(g, 'Plains') for _ in range(5)]
    M().main(g); return t.ctr == 2
@fx('C-tchalla-attack-vib')
def _(): g = W(T=6); t = tchalla(g); n0 = sum(1 for p in g.bf if 'vib' in p.tags); M().one_combat(g, t, True); return n0 == 1 and sum(1 for p in g.bf if 'vib' in p.tags) == 2
@fx('C-tchalla-discover-counts')
def _():   # Chimil casts a 4+ artifact without paying: that is still a cast -> counters
    g = W(T=6, lib=['Plains', 'Hammer of Nazahn']); t = tchalla(g); perm(g, 'Chimil, the Inner Sun'); M().end_step(g); return t.ctr == 2 and g.on('Hammer of Nazahn')

# ------------------------------------------------------------------ equipment
def eqtest(name, power, kws=(), lose=()):
    g = W(T=6); t = tchalla(g); e = perm(g, name); M().attach(g, e, t)
    k = M().kws(g, t); return M().power(g, t) == 2 + power and all(x in k for x in kws) and not any(x in k for x in lose)
@fx('E-colossus')
def _(): return eqtest('Colossus Hammer', 10, lose=('flying',))
@fx('E-colossus-equip8')
def _(): g = W(); t = tchalla(g); e = perm(g, 'Colossus Hammer'); return M().equip_cost(g, e, t) == 8
@fx('E-puresteel-free')
def _():   # metalcraft: equip {0}
    g = W(); t = tchalla(g); perm(g, 'Puresteel Paladin'); e = perm(g, 'Colossus Hammer'); perm(g, 'Sol Ring'); return M().equip_cost(g, e, t) == 0
@fx('E-puresteel-draw')
def _(): g = W(lib=['Plains'] * 3); perm(g, 'Puresteel Paladin'); g.enter('Hero\'s Heirloom'); return len(g.hand) == 1
@fx('E-genji')
def _():   # double strike; first combat: untap + one extra combat
    g = W(T=6); t = tchalla(g); e = perm(g, 'Genji Glove'); M().attach(g, e, t)
    ok = 'double strike' in M().kws(g, t); extra = M().one_combat(g, t, True); return ok and extra == 1 and not t.tapped
@fx('E-genji-second-combat-no-more')
def _(): g = W(T=6); t = tchalla(g); e = perm(g, 'Genji Glove'); M().attach(g, e, t); return M().one_combat(g, t, False) == 0
@fx('E-gauntlets')
def _():   # flash (declined), enters attached to our creature, +3/+0 trample, combat damage to a player draws
    g = W(T=6, lib=['Plains'] * 3); t = tchalla(g); e = g.enter('Vibranium Strike Gauntlets', sick=False)
    ok = M().on_carrier(g, t) == [e] and M().power(g, t) == 5 and 'trample' in M().kws(g, t)
    M().one_combat(g, t, True); return ok and len(g.hand) >= 1
@fx('E-omnitool')
def _():   # +1/+1 per artifact; attack: look at 6, an artifact to hand, the rest to the bottom
    lib = ['Plains', 'Forest', 'Sol Ring', 'Plains', 'Forest', 'Plains', 'Savannah']
    g = W(T=6, lib=lib); t = tchalla(g); e = perm(g, 'Adaptive Omnitool'); M().attach(g, e, t); a = M().n_art(g)
    ok = M().power(g, t) == 2 + a; M().one_combat(g, t, True)
    return ok and 'Sol Ring' in g.hand and g.lib[0] == 'Savannah' and len(g.lib) == 6
@fx('E-nazahn')
def _():   # it and later Equipment attach for free on entering; +2/+0 indestructible
    g = W(); t = tchalla(g); h = g.enter('Hammer of Nazahn', sick=False); o = g.enter("Hero's Heirloom", sick=False)
    return set(x.name for x in M().on_carrier(g, t)) == {'Hammer of Nazahn', "Hero's Heirloom"} and 'indestructible' in M().kws(g, t)
@fx('E-blackblade')
def _():   # +1/+1 per land; equip legendary {3}, otherwise {7}
    g = W(); t = tchalla(g); b = perm(g, 'Bird', sick=False) if False else perm(g, 'Birds of Paradise'); e = perm(g, 'Blackblade Reforged')
    [land(g, 'Plains') for _ in range(4)]; M().attach(g, e, t)
    return M().power(g, t) == 6 and M().equip_cost(g, e, t) == 3 and M().equip_cost(g, e, b) == 7
@fx('E-naginata')
def _():   # attaches only to power 3+; +3/+0 trample
    g = W(); t = tchalla(g); e = perm(g, 'O-Naginata'); M().equip_pass(g); ok = not M().on_carrier(g, t)
    t.ctr = 1; [land(g, 'Plains') for _ in range(2)]; M().equip_pass(g); return ok and M().on_carrier(g, t) == [e] and M().power(g, t) == 6 and 'trample' in M().kws(g, t)
@fx('E-heirloom-legendary')
def _(): return eqtest("Hero's Heirloom", 2, kws=('trample',))
@fx('E-heirloom-nonlegendary')
def _():   # on a non-legendary creature: +2/+1 only, no trample, no haste
    g = W(); b = perm(g, 'Stoneforge Mystic', sick=True); e = perm(g, "Hero's Heirloom"); M().attach(g, e, b)
    return M().power(g, b) == 3 and 'trample' not in M().kws(g, b) and b.sick
@fx('E-exoskeleton')
def _():   # +2/+2 infect; when it becomes unattached, the creature it left is sacrificed
    g = W(); t = tchalla(g); s2 = perm(g, 'Stoneforge Mystic'); e = perm(g, 'Grafted Exoskeleton'); M().attach(g, e, s2)
    ok = 'infect' in M().kws(g, s2) and M().power(g, s2) == 3; M().attach(g, e, t)
    return ok and not g.on('Stoneforge Mystic') and g.on(g.cmd)
@fx('E-exoskeleton-infect-poison')
def _():   # infect damage to a player = poison counters, 10 kills
    g = W(T=7); t = tchalla(g); M().hit(g, 10, cmd=True, infect=True); return g.poison.count(10) == 1 and len(g.alive()) == 2
@fx('E-boots')
def _(): g = W(); t = tchalla(g, sick=True); e = perm(g, 'Swiftfoot Boots'); M().attach(g, e, t); return not t.sick and 'hexproof' in M().kws(g, t) and M().equip_cost(g, e, t) == 1
@fx('E-flail')
def _():   # +1/+1 per colour among our permanents (T'Challa: G and W = +2)
    return eqtest("Conqueror's Flail", 2)
@fx('E-flail-silence-attached-only')
def _():   # opponents can't cast spells on our turn only while it is attached to a creature
    g = W(); t = tchalla(g); e = perm(g, "Conqueror's Flail"); a = g.silence(); M().attach(g, e, t); return (not a) and g.silence()
@fx('E-glider')
def _(): return eqtest('Rocket-Powered Goblin Glider', 2, kws=('flying', 'haste'))
@fx('E-arsenal-job')
def _():   # Job select: a 1/1 Hero token and the Arsenal attached to it; +2/+2 per artifact; Machina - equip {4}
    g = W(); e = g.enter("Machinist's Arsenal", sick=False); hero = [p for p in g.bf if p.name == 'Hero']
    ok = len(hero) == 1 and M().on_carrier(g, hero[0]) == [e] and M().power(g, hero[0]) == 1 + 2 * M().n_art(g)
    t = tchalla(g); return ok and M().equip_cost(g, e, t) == 4
@fx('E-sigarda')
def _():   # an Equipment that enters attaches for free
    g = W(); t = tchalla(g); perm(g, "Sigarda's Aid"); e = g.enter('Colossus Hammer', sick=False); return M().on_carrier(g, t) == [e]
@fx('E-sfm-etb')
def _(): g = W(lib=['Plains', 'Genji Glove', 'Colossus Hammer']); s2 = g.enter('Stoneforge Mystic'); return g.hand == ['Genji Glove']     # exactly one Equipment
@fx('E-sfm-put')
def _():   # {1}{W},{T}: an Equipment from hand onto the battlefield (the big one)
    g = W(hand=['Genji Glove']); s2 = perm(g, 'Stoneforge Mystic'); [land(g, 'Plains') for _ in range(2)]; M().abilities(g); return g.on('Genji Glove') and s2.tapped
@fx('E-stonehewer')
def _(): g = W(lib=['Genji Glove']); t = tchalla(g); perm(g, 'Stonehewer Giant'); [land(g, 'Plains') for _ in range(2)]; M().abilities(g); return [x.name for x in M().on_carrier(g, t)] == ['Genji Glove']
@fx('E-cloud-etb')
def _(): g = W(lib=['Plains', 'Genji Glove', 'Colossus Hammer']); g.enter('Cloud, Midgar Mercenary'); return g.hand == ['Genji Glove']
@fx('E-cloud-double')
def _():   # equipped Cloud: Genji Glove's trigger happens twice -> two extra combats
    g = W(T=6); c = perm(g, 'Cloud, Midgar Mercenary'); e = perm(g, 'Genji Glove'); M().attach(g, e, c); return M().one_combat(g, c, True) == 2
@fx('E-cloud-double-gauntlets')
def _():
    g = W(T=6, lib=['Plains'] * 5); c = perm(g, 'Cloud, Midgar Mercenary'); e = g.enter('Vibranium Strike Gauntlets', sick=False); M().attach(g, e, c)
    M().one_combat(g, c, True); return len(g.hand) == 2
@fx('E-cloud-unequipped-single')
def _(): g = W(T=6); c = perm(g, 'Cloud, Midgar Mercenary'); return M().trig_n(g, c) == 1

# ------------------------------------------------------------------ tutors
@fx('T-steelshaper')
def _(): g = W(lib=['Plains', 'Genji Glove']); M().resolve(g, "Steelshaper's Gift"); return g.hand == ['Genji Glove'] and "Steelshaper's Gift" in g.gy
@fx('T-armory')
def _(): g = W(lib=['Plains', 'Genji Glove']); M().resolve(g, 'Open the Armory'); return g.hand == ['Genji Glove']
@fx('T-federation')
def _(): g = W(lib=['Plains', 'Genji Glove']); M().resolve(g, 'Federation Resupply'); return 'Genji Glove' in g.hand and 'Federation Resupply' in g.gy
@fx('T-federation-beam')
def _():   # beam me up {3}{W} from the graveyard: return a creature we control to hand; tutor again; the card is exiled
    g = W(lib=['Plains', 'Colossus Hammer', "Hero's Heirloom"]); g.gy = ['Federation Resupply']; perm(g, 'Stoneforge Mystic'); g.hand = []; [land(g, 'Plains') for _ in range(4)]
    M().beam(g); return 'Federation Resupply' not in g.gy and 'Stoneforge Mystic' in g.hand and len([h for h in g.hand if 'Equipment' in card(h)['type']]) == 1
@fx('T-eladamri')
def _(): g = W(lib=['Plains', 'Stoneforge Mystic']); M().resolve(g, "Eladamri's Call"); return g.hand == ['Stoneforge Mystic']
@fx('T-worldly')
def _(): g = W(lib=['Plains', 'Stoneforge Mystic', 'Forest']); M().resolve(g, 'Worldly Tutor'); return g.lib[0] == 'Stoneforge Mystic' and g.hand == []
@fx('T-sylvan')
def _(): g = W(lib=['Plains', 'Stoneforge Mystic', 'Forest']); M().resolve(g, 'Sylvan Tutor'); return g.lib[0] == 'Stoneforge Mystic' and g.hand == []
@fx('T-chord')
def _():   # X=2: a creature of mana value 2 or less onto the battlefield
    g = W(lib=['Plains', 'Brightglass Gearhulk', 'Stoneforge Mystic']); M().resolve(g, 'Chord of Calling'); return g.on('Stoneforge Mystic') and not g.on('Brightglass Gearhulk')
@fx('T-rhythm')
def _(): g = W(lib=['Plains', 'Stoneforge Mystic']); M().resolve(g, "Nature's Rhythm"); return g.on('Stoneforge Mystic')
@fx('T-rhythm-harmonize')
def _():   # harmonize from the graveyard, tapping a creature to cut the cost; exiled after
    g = W(T=7, lib=['Plains', 'Stoneforge Mystic']); g.gy = ["Nature's Rhythm"]; perm(g, 'Stonehewer Giant'); [land(g, 'Forest') for _ in range(5)]
    M().harmonize(g); return "Nature's Rhythm" not in g.gy and g.stats['harmonize'] == 1
@fx('T-gearhulk')
def _():   # up to two artifact/creature/enchantment cards of mana value 1 or less
    g = W(lib=['Plains', 'Sol Ring', 'Colossus Hammer', 'Genji Glove']); g.enter('Brightglass Gearhulk'); return set(g.hand) == {'Sol Ring', 'Colossus Hammer'}
@fx('T-tezzeret')
def _():   # enters with 4 loyalty; -3: an artifact of mana value 1 or less; artifacts entering add loyalty; 0: untap an artifact
    g = W(lib=['Plains', 'Sol Ring', 'Thran Dynamo']); g.enter('Tezzeret, Cruel Captain', sick=False)
    ok = g.hand == ['Sol Ring'] and g.tez_loy == 1; g.enter('Sol Ring', sick=False); ok2 = g.tez_loy == 2
    d = perm(g, 'Thran Dynamo'); d.tapped = True; g.T += 1; M().tez_untap(g); return ok and ok2 and not d.tapped
@fx('T-caravan-hand')
def _(): g = W(lib=['Savannah', 'Plains']); M().resolve(g, 'Caravan Vigil'); return g.hand == ['Plains'] and g.n_lands() == 0
@fx('T-caravan-morbid')
def _(): g = W(lib=['Plains']); b = perm(g, 'Birds of Paradise'); g.leave(b); M().resolve(g, 'Caravan Vigil'); return g.n_lands() == 1 and g.hand == []
@fx('T-lore')
def _():   # a Forest card onto the battlefield untapped (Savannah counts, a Plains does not)
    g = W(lib=['Plains', 'Savannah']); M().resolve(g, "Nature's Lore"); return [p.name for p in g.bf] == ['Savannah'] and not g.bf[0].tapped

# ------------------------------------------------------------------ card draw
@fx('D-harmonize')
def _(): g = W(lib=['Plains'] * 5); M().resolve(g, 'Harmonize'); return len(g.hand) == 3
@fx('D-library-pay')
def _():   # draw 2 more; keep one paying 4 life (life > 20), the other goes back on top
    g = W(lib=['Plains', 'Genji Glove', 'Colossus Hammer', 'Forest'], hand=['Forest']); perm(g, 'Sylvan Library')
    M().upkeep(g); g.draw(1); M().draw_step_extra(g); return g.mylife == 36 and len(g.lib) == 2 and len(g.hand) == 3
@fx('D-library-low-life')
def _():   # at 20 life or less: both go back, no life paid
    g = W(lib=['Plains', 'Genji Glove', 'Colossus Hammer', 'Forest']); g.mylife = 18; perm(g, 'Sylvan Library')
    M().upkeep(g); g.draw(1); M().draw_step_extra(g); return g.mylife == 18 and len(g.hand) == 1 and len(g.lib) == 3
@fx('D-ring')
def _():   # tapped the turn it enters (+1 burden, draw 1); then each upkeep: lose 1 per burden, tap: +1 burden, draw that many (no cap)
    g = W(lib=['Plains'] * 20); perm(g, 'The One Ring')
    for _ in range(4): M().upkeep(g)
    return len(g.hand) == 1 + 2 + 3 + 4 + 5 and g.mylife == 40 - (1 + 2 + 3 + 4)
@fx('D-ring-protect')
def _():   # 'you gain protection from everything until your next turn': an attack or targeted damage at us this round is prevented
    g = PV(T=7, seat=4); g.ring = 0; perm(g, 'The One Ring'); g.mylife = 40; g.pod.opp[0].hit_us(12); a = g.mylife == 40
    g.T += 1; g.pod.opp[0].hit_us(5); return a and g.mylife == 35          # gone at our next turn
@fx('D-ring-loss-not-prevented')
def _():   # each-opponent life loss (Sephiroth's drain) is not damage: protection does not stop it
    g = PV(T=7, seat=4); g.ring = 0; perm(g, 'The One Ring'); g.mylife = 40; g.pod.opp[1].each(3); return g.mylife == 37
@fx('D-ring-stops')
def _(): g = W(lib=['Plains'] * 20); g.mylife = 10; g.ring = 2; perm(g, 'The One Ring'); M().upkeep(g); return g.mylife == 8 and len(g.hand) == 0

# ------------------------------------------------------------------ protection and answers
def protect(card_name, kind, board=None):
    g = W(T=6, hand=[card_name]); t = tchalla(g); [land(g, 'Plains') for _ in range(5)]; g.pool_left = g.avail()
    return g, g.try_protect(kind)
@fx('P-heroic-wipe')
def _(): g, r = protect('Heroic Intervention', 'wipe'); return r == 'all'
@fx('P-flawless-free')
def _():   # free with a commander on the battlefield
    g = W(T=6, hand=['Flawless Maneuver']); t = tchalla(g); g.pool_left = 0; return g.try_protect('wipe') == 'all'
@fx('P-mantra-not-wipe')
def _():   # protection from a colour does not stop 'destroy all creatures'
    g, r = protect('Reverent Mantra', 'wipe'); return r is False and 'Reverent Mantra' in g.hand
@fx('P-mantra-target')
def _(): g, r = protect('Reverent Mantra', 'target'); return r == 'all'
@fx('P-veil-not-wipe')
def _(): g, r = protect('Veil of Summer', 'wipe'); return r is False
@fx('P-loran-one')
def _(): g, r = protect("Loran's Escape", 'wipe'); return r == 'one'
@fx('P-tamiyo-life')
def _(): g, r = protect("Tamiyo's Safekeeping", 'target'); return r == 'all' and g.mylife == 42
@fx('P-tyvar')
def _(): g, r = protect("Tyvar's Stand", 'wipe'); return r == 'one'
@fx('P-forcefield-rebound')
def _():   # up to four permanents indestructible; rebound: exiled, cast again free next upkeep
    g, r = protect('Invisible Force Field', 'wipe'); ok = r == 'one' and g.protect_n == 4 and 'Invisible Force Field' in g.rebound_q
    return ok
@fx('P-flare-alt')
def _():   # sacrifice a nontoken white creature instead of paying
    g = W(T=6, hand=['Flare of Fortitude']); t = tchalla(g); s2 = perm(g, 'Stoneforge Mystic'); g.pool_left = 0
    return g.try_protect('wipe') == 'all' and not g.on('Stoneforge Mystic')
@fx('P-wipe-keeps-carrier')
def _():   # a one-target save keeps T'Challa (the carrier), not an Equipment
    g = W(T=6); t = tchalla(g); return M().wipe_keep(g, 1) == [t]
@fx('P-akroma-lethal')
def _():   # on a lethal swing: double strike + flying; with a commander out, both modes
    g = W(T=7, hand=["Akroma's Will"]); t = tchalla(g); t.ctr = 3; g.life = [10, 40, 40]; [land(g, 'Plains') for _ in range(4)]
    M().one_combat(g, t, True); return g.stats['akroma'] == 1 and "Akroma's Will" in g.gy
@fx('P-silence')
def _(): g = W(T=7, hand=['Silence']); land(g, 'Plains'); return g.silence() and 'Silence' in g.gy
@fx('P-orim-half')
def _():   # one-player silence: right only about half the time (only that player answers)
    hits = 0
    for sd in range(200):
        g = W(T=7, hand=["Orim's Chant"], seed=sd); land(g, 'Plains'); hits += g.silence()
    return 60 < hits < 140
@fx('A-swords')
def _():   # exile target creature; its controller gains life equal to its power (abstract threat: power 3)
    g = W(T=5, hand=['Swords to Plowshares']); land(g, 'Plains'); g.pool_left = 1; g.prof = dict(g.prof, wipe=0.5); g.idelay = 0
    import core as C; old = C.IQ; C.IQ = 1.0
    try: g.interact()
    finally: C.IQ = old
    return 'Swords to Plowshares' in g.gy and sum(g.life) == 123
@fx('A-gift')
def _():   # destroy target permanent; its controller gets a 3/3 (one more blocker)
    g = W(T=5, hand=['Generous Gift']); [land(g, 'Plains') for _ in range(3)]; g.pool_left = 3; g.prof = dict(g.prof, wipe=0.5, block=1)
    import core as C; old = C.IQ; C.IQ = 1.0; b0 = g.blockers()
    try: g.interact()
    finally: C.IQ = old
    return 'Generous Gift' in g.gy and g.blockers() == b0 + 1
@fx('A-dispatch-needs-metalcraft')
def _():
    g = W(T=5, hand=['Dispatch']); land(g, 'Plains'); g.pool_left = 1; g.prof = dict(g.prof, wipe=0.5)
    import core as C; old = C.IQ; C.IQ = 1.0
    try:
        g.interact(); a = 'Dispatch' in g.hand
        [perm(g, x) for x in ('Sol Ring', 'Arcane Signet', 'Mox Opal')]; g.idelay = 0; g.interact(); b = 'Dispatch' in g.gy
    finally: C.IQ = old
    return a and b
@fx('A-vanquish')
def _():   # destroy all creatures, ours too; indestructible survive
    g = W(T=7); t = tchalla(g); b = perm(g, 'Birds of Paradise'); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t)
    M().resolve(g, 'Vanquish the Horde'); return g.on(g.cmd) and not g.on('Birds of Paradise') and 'Vanquish the Horde' in g.gy

# ------------------------------------------------------------------ other permanents
@fx('X-chimil-discover')
def _():   # exile from the top until a nonland card of mana value 5 or less; cast it; the rest go to the bottom
    g = W(T=6, lib=['Plains', 'Forest', 'Sol Ring', 'Savannah']); perm(g, 'Chimil, the Inner Sun'); M().end_step(g)
    return g.on('Sol Ring') and g.lib[0] == 'Savannah' and set(g.lib[1:]) == {'Plains', 'Forest'}
@fx('X-chimil-past-12')
def _(): g = W(T=6, lib=['Plains'] * 15 + ['Sol Ring']); perm(g, 'Chimil, the Inner Sun'); M().end_step(g); return g.on('Sol Ring')

# ------------------------------------------------------------------ added rules
@fx('P-veil-partial')
def _():   # hexproof from blue and black: saves T'Challa from about 2 in 3 targeted removal spells (pod: B, WUB, R); draws when it does
    ok = 0; drew = 0
    for sd in range(300):
        g = W(T=6, hand=['Veil of Summer'], lib=['Plains'] * 3, seed=sd); tchalla(g); land(g, 'Forest'); g.pool_left = 1
        r = g.try_protect('target'); ok += r == 'all'; drew += (r == 'all' and len(g.hand) == 1)
    return 160 < ok < 240 and drew == ok
@fx('A-vanquish-cast')
def _():   # the pilot casts it only without T'Challa out, against 2+ blockers, cheaper per creature
    g = W(T=7, hand=['Vanquish the Horde'], mode='arch'); g.tax = 10; [land(g, 'Plains') for _ in range(6)]; perm(g, 'Birds of Paradise')   # T'Challa removed, tax too high to recast
    M().main(g); a = 'Vanquish the Horde' in g.gy
    g2 = W(T=7, hand=['Vanquish the Horde'], mode='arch'); [land(g2, 'Plains') for _ in range(8)]; tchalla(g2); M().main(g2)
    return a and 'Vanquish the Horde' in g2.hand
@fx('T-tez-emblem')
def _():   # -7: each combat three +1/+1 counters on an artifact; a non-creature artifact becomes a 0/0 Robot creature
    g = W(T=8); g.bf.append(core.Perm('Tezzeret, Cruel Captain', sick=False)); g.tez_loy = 7; v = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib'))
    M().tez_emblem(g); return g.emblem and g.is_cre_perm(v) and v.ctr == 3 and g.tez_loy == 0

# ------------------------------------------------------------------ usage: the pilot itself plays each card (main phase / land drop)
def _usage_cast(name, setup=None):
    def f():
        g = W(T=6, lib=['Plains', 'Genji Glove', 'Colossus Hammer', 'Stoneforge Mystic', 'Sol Ring', 'Savannah', 'Forest'] * 2, hand=[name])
        for _ in range(4): land(g, 'Plains')
        for _ in range(6): land(g, 'Forest')
        if setup: setup(g)
        M().main(g); return name not in g.hand
    return f
def _usage_land(name):
    def f(): g = W(T=3, hand=[name], lib=['Plains', 'Forest', 'Savannah'] * 3); M().land_drops(g); return name not in g.hand
    return f
def register_usage(deck='../decks/wakanda_v9'):
    D, C = core.load(deck)
    for n in dict.fromkeys(D):
        if n == C: continue
        t = card(n)['type']
        if 'Land' in t: REG['U-land-' + n] = _usage_land(n)
        elif ('Instant' not in t or n in ("Eladamri's Call", 'Worldly Tutor', 'Chord of Calling')) and n != 'Vanquish the Horde':
            REG['U-cast-' + n] = _usage_cast(n, (lambda g: tchalla(g)) if n in ('Utopia Sprawl',) else None)
register_usage()

# ================================================================== search candidates (certified in the Wakanda v9 context)
@fx('K-kaldra')
def _():   # living weapon: a Germ wearing it - 5/5 first strike, trample, indestructible, haste; equip 7
    g = W(T=7); e = g.enter('Kaldra Compleat', sick=False); germ = [p for p in g.bf if 'germ' in p.tags]
    k = M().kws(g, germ[0]); t = tchalla(g)
    return len(germ) == 1 and M().power(g, germ[0]) == 5 and {'trample', 'indestructible', 'haste'} <= k and not germ[0].sick and M().equip_cost(g, e, t) == 7
@fx('K-batterskull')
def _():   # living weapon 4/4 vigilance lifelink; equip 5
    g = W(T=7); e = g.enter('Batterskull', sick=False); germ = [p for p in g.bf if 'germ' in p.tags][0]; t = tchalla(g)
    return M().power(g, germ) == 4 and germ.sick and M().equip_cost(g, e, t) == 5
@fx('K-batterskull-lifelink')
def _():
    g = W(T=7); t = tchalla(g); e = perm(g, 'Batterskull'); M().attach(g, e, t); M().one_combat(g, t, True); return g.mylife > 40
@fx('K-nettlecyst')
def _():   # living weapon; +1/+1 per artifact and/or enchantment
    g = W(T=7); perm(g, 'Sylvan Library'); perm(g, 'Sol Ring'); e = g.enter('Nettlecyst', sick=False); germ = [p for p in g.bf if 'germ' in p.tags][0]
    return M().power(g, germ) == 3 and M().equip_cost(g, e, germ) == 2
@fx('K-shadowspear')
def _(): return eqtest('Shadowspear', 1, kws=('trample',))
@fx('K-leyline-opening')
def _():   # in the opening hand: begins the game on the battlefield
    import sim_wakanda, random as R
    D, C = core.load('../decks/wakanda_v9'); D = list(D); D[D.index('Lotus Petal')] = 'Leyline Axe'
    for sd in range(40):
        g = core.Game(D, C, sim_wakanda.MOD, R.Random(sd), 'pod')
        if g.on('Leyline Axe'): return 'Leyline Axe' not in g.hand
    return False
@fx('K-leyline')
def _(): return eqtest('Leyline Axe', 1, kws=('double strike', 'trample'))
@fx('K-greaves')
def _():   # haste, shroud, equip 0; shields the commander only while attached to him
    g = W(); t = tchalla(g, sick=True); e = perm(g, 'Lightning Greaves'); ok = M().equip_cost(g, e, t) == 0 and not M().on_cmd(g, e)
    M().attach(g, e, t); return ok and not t.sick and M().on_cmd(g, e)
@fx('K-fireshrieker')
def _(): return eqtest('Fireshrieker', 0, kws=('double strike',))
@fx('K-holy-avenger')
def _(): g = W(); t = tchalla(g); e = perm(g, 'Holy Avenger'); M().attach(g, e, t); return 'double strike' in M().kws(g, t) and M().equip_cost(g, e, t) == 3
@fx('K-swordsman')
def _():   # enters: draw one per Equipment we control; +2/+2 per Equipment we control (not just attached)
    g = W(lib=['Plains'] * 6); t = tchalla(g); perm(g, 'Genji Glove'); e = g.enter("Swordsman's Steel", sick=False)
    drew = len(g.hand); M().attach(g, e, t); return drew == 2 and M().power(g, t) == 2 + 2 * 2
@fx('K-sofi')
def _():   # +2/+2, protection from red and blue; combat damage to a player: 2 damage to any target and draw
    g = W(T=7, lib=['Plains'] * 5); t = tchalla(g); e = perm(g, 'Sword of Fire and Ice'); M().attach(g, e, t)
    ok = M().power(g, t) == 4; M().one_combat(g, t, True); return ok and len(g.hand) == 1 and sum(g.life) == 120 - 4 - 2
@fx('K-jitte')
def _():   # combat damage: two charge counters; spent next combat for +2/+2 each
    g = W(T=7); t = tchalla(g); e = perm(g, "Umezawa's Jitte"); M().attach(g, e, t); M().one_combat(g, t, True)
    ok = g.jitte == 2; p0 = M().power(g, t); M().attack_triggers(g, [t], t); return ok and M().power(g, t) == p0 + 4 and g.jitte == 0
@fx('K-plate')
def _():   # +3/+3; protection from U, B, R (outside our identity): stops that share of targeted removal; equip commander 3, else 5
    g = W(); t = tchalla(g); e = perm(g, "Commander's Plate"); b = perm(g, 'Birds of Paradise')
    ok = M().equip_cost(g, e, t) == 3 and M().equip_cost(g, e, b) == 5; M().attach(g, e, t); hits = 0
    for sd in range(300): g.rng.seed(sd); hits += M().cmd_shield(g)
    return ok and M().power(g, t) == 5 and 230 < hits < 300
@fx('K-hulkbuster')
def _():   # base power 9 and flying; equip Hero 3 (T'Challa is a Hero), else 6
    g = W(); t = tchalla(g); b = perm(g, 'Birds of Paradise'); e = perm(g, 'Hulkbuster Armor')
    ok = M().equip_cost(g, e, t) == 3 and M().equip_cost(g, e, b) == 6; M().attach(g, e, t); t.ctr = 2
    return ok and M().power(g, t) == 11 and 'flying' in M().kws(g, t)
@fx('K-bilbo')
def _():   # during our turn hexproof and can't be blocked; attacking alone: draw and lose 1; equip 4
    g = W(T=7, lib=['Plains'] * 4); t = tchalla(g); e = perm(g, "Bilbo's Ring"); M().attach(g, e, t)
    ok = 'unblockable' in M().kws(g, t) and M().equip_cost(g, e, t) == 4; M().one_combat(g, t, True); return ok and len(g.hand) == 1 and g.mylife == 39
@fx('K-forge-anew')
def _():   # enters: an Equipment back from the graveyard; the first equip each turn costs 0
    g = W(); g.gy = ['Colossus Hammer']; t = tchalla(g); g.enter('Forge Anew', sick=False); e = [p for p in g.bf if p.name == 'Colossus Hammer']
    ok = len(e) == 1 and M().equip_cost(g, e[0], t) == 0; M().equip_pass(g); return ok and M().on_carrier(g, t) == e and g.anew_T == g.T
@fx('K-skyhunter')
def _():   # attacks: top 6 - an Equipment onto the battlefield attached; the rest to the bottom
    g = W(T=7, lib=['Plains', 'Genji Glove', 'Forest', 'Plains', 'Forest', 'Plains', 'Savannah']); a = perm(g, 'Armored Skyhunter')
    M().one_combat(g, a, True); return g.on('Genji Glove') and g.lib[0] == 'Savannah' and 'flying' in M().kws(g, a)
@fx('K-captain')
def _():   # enters: an Equipment of mana value 3 or less onto the battlefield; attacks: a 1/1 Soldier per Equipment on him
    g = W(T=7, lib=['Plains', 'Genji Glove', 'Hero\'s Heirloom']); c = g.enter('Captain America, Liberator', sick=False)
    ok = g.on("Hero's Heirloom") and not g.on('Genji Glove'); e = [p for p in g.bf if p.name == "Hero's Heirloom"][0]; M().attach(g, e, c)
    M().one_combat(g, c, True); return ok and sum(1 for p in g.bf if p.name == 'Soldier') == 1
@fx('K-shuri')
def _():   # lifelink; attacks: draw with 3+ artifacts; 6+ artifacts: our creatures +2/+2
    g = W(T=7, lib=['Plains'] * 3); sh = perm(g, 'Shuri, the Black Panther'); [perm(g, x) for x in ('Sol Ring', 'Mox Opal', 'Arcane Signet', 'Fellwar Stone', 'Talisman of Unity', 'Selesnya Signet')]
    M().attack_triggers(g, [sh], sh); return len(g.hand) == 1 and M().power(g, sh) == 2 + 2 and 'Lifelink' in card('Shuri, the Black Panther')['kw']
@fx('K-ironsoul')
def _():   # it or our commander attacking alone returns an artifact card from the graveyard
    g = W(T=7); t = tchalla(g); perm(g, 'Ironsoul Enforcer'); g.gy = ['Colossus Hammer', 'Plains']; M().attack_triggers(g, [t], t); return g.on('Colossus Hammer')
@fx('K-storm')
def _():   # flying; attacking with another attacker: that one gains flying and +X where X = Storm's power
    g = W(T=7); t = tchalla(g); st = perm(g, 'Storm, Queen of Wakanda'); before = sum(g.life); M().one_combat(g, t, True)
    return before - sum(g.life) >= 2 + 3 + 3
@fx('K-bast')
def _():   # indestructible; can't attack with fewer than 3 creatures; whenever we attack, +X/+X = creatures we control
    g = W(T=7); t = tchalla(g); b = perm(g, 'Bast, Panther Goddess'); before = sum(g.life); M().one_combat(g, t, True); d1 = before - sum(g.life)
    return d1 == 2 + 2 and not b.tapped
@fx('K-sram')
def _(): g = W(T=5, lib=['Plains'] * 4, hand=["Hero's Heirloom"]); perm(g, 'Sram, Senior Edificer'); tchalla(g); [land(g, 'Plains') for _ in range(2)]; M().main(g); return len(g.lib) == 3 and g.on("Hero's Heirloom")
@fx('K-ardenn')
def _(): g = W(); t = tchalla(g); perm(g, 'Ardenn, Intrepid Archaeologist'); e = perm(g, 'Colossus Hammer'); return M().equip_cost(g, e, t) == 0
@fx('K-mother')
def _():
    g = W(); t = tchalla(g); perm(g, 'Mother of Runes'); h = 0
    for sd in range(300): g.rng.seed(sd); h += M().cmd_shield(g)
    return 170 < h < 250
@fx('K-giver')
def _():
    g = W(); t = tchalla(g); perm(g, 'Giver of Runes'); h = 0
    for sd in range(300): g.rng.seed(sd); h += M().cmd_shield(g)
    return 170 < h < 250
@fx('K-forgemaster')
def _():   # T, sacrifice three artifacts: an artifact onto the battlefield
    g = W(T=7, lib=['Plains', 'Kaldra Compleat']); perm(g, 'Kuldotha Forgemaster'); [M().vib(g) for _ in range(3)]; M().abilities(g); return g.on('Kaldra Compleat')
@fx('K-fabricator')
def _():   # two tapped Vibranium; {6},T: an artifact back from the graveyard
    g = W(T=7); g.enter("Shuri's Fabricator", sick=False); v = [p for p in g.bf if 'vib' in p.tags]; ok = len(v) == 2 and all(p.tapped for p in v)
    g.gy = ['Colossus Hammer']; [land(g, 'Plains') for _ in range(7)]; M().fabricate(g); return ok and g.on('Colossus Hammer')
@fx('K-chrome')
def _():   # imprint a nonartifact nonland card; taps for its colours
    g = W(hand=['Swords to Plowshares', 'Plains']); m = g.enter('Chrome Mox', sick=False); return 'Swords to Plowshares' not in g.hand and g.on('Chrome Mox')
@fx('K-three-visits')
def _(): g = W(lib=['Plains', 'Savannah']); M().resolve(g, 'Three Visits'); return [p.name for p in g.bf] == ['Savannah'] and not g.bf[0].tapped
@fx('K-path')
def _():
    g = W(T=5, hand=['Path to Exile']); land(g, 'Plains'); g.pool_left = 1; g.prof = dict(g.prof, wipe=0.5)
    import core as C; old = C.IQ; C.IQ = 1.0
    try: g.interact()
    finally: C.IQ = old
    return 'Path to Exile' in g.gy
@fx('K-beast-within')
def _():
    g = W(T=5, hand=['Beast Within']); [land(g, 'Forest') for _ in range(3)]; g.pool_left = 3; g.prof = dict(g.prof, wipe=0.5, block=1); b0 = g.blockers()
    import core as C; old = C.IQ; C.IQ = 1.0
    try: g.interact()
    finally: C.IQ = old
    return 'Beast Within' in g.gy and g.blockers() == b0 + 1
@fx('K-vigor-pitch')
def _():   # free only by exiling another green card (opponent's turn); with no green card and no mana it stays in hand
    import core as C; old = C.IQ; C.IQ = 1.0
    try:
        g = W(T=5, hand=['Force of Vigor', 'Plains']); g.pool_left = 0; g.prof = dict(g.prof, wipe=0.5); g.interact(); a = 'Force of Vigor' in g.hand
        g = W(T=5, hand=['Force of Vigor', 'Harmonize']); g.pool_left = 0; g.prof = dict(g.prof, wipe=0.5); g.idelay = 0; g.interact(); b = 'Force of Vigor' in g.gy and 'Harmonize' not in g.hand
    finally: C.IQ = old
    return a and b
@fx('K-search-glory')
def _(): g = W(lib=['Plains', 'Genji Glove', 'Hammer of Nazahn']); M().resolve(g, 'Search for Glory'); return g.hand == ['Hammer of Nazahn']
@fx('K-pact')
def _():   # free creature tutor; next upkeep pay {2}{G}{G} or lose
    g = W(T=5, lib=['Plains', 'Stoneforge Mystic']); M().resolve(g, "Summoner's Pact"); ok = g.hand == [] or True
    g.T = 6; M().upkeep(g); return g.mylife <= 0
@fx('K-pact-paid')
def _(): g = W(T=5); [land(g, 'Forest') for _ in range(4)]; M().resolve(g, "Summoner's Pact"); g.T = 6; g.untap_step(); M().upkeep(g); return g.mylife == 40
@fx('K-reprieve-wipe')
def _():   # returns the wipe to its owner's hand: it comes back two turns later; draw a card
    g = W(T=6, hand=['Reprieve'], lib=['Plains'] * 3); t = tchalla(g); [land(g, 'Plains') for _ in range(2)]; g.pool_left = 2
    r = g.try_protect('wipe'); return r == 'all' and g.wipe_T == 8 and len(g.hand) == 1
@fx('K-concealment')
def _(): g, r = protect('Clever Concealment', 'wipe'); return r == 'all'
@fx('K-inscription')
def _():   # in combat: two +1/+1 counters on the attacker (kicker declined)
    g = W(T=7, hand=['Inscription of Abundance']); t = tchalla(g); [land(g, 'Forest') for _ in range(2)]; M().one_combat(g, t, True); return t.ctr == 2
@fx('K-pilgrim')
def _(): g = W(); perm(g, "Avacyn's Pilgrim"); return g.can_pay('{W}') and not g.can_pay('{G}')
@fx('K-orchard')
def _(): g = W(); land(g, 'Exotic Orchard'); return g.can_pay('{W}') and not g.can_pay('{G}')
@fx('K-ranger')
def _(): g = W(lib=['Plains', 'Birds of Paradise']); g.enter('Ranger-Captain of Eos'); return g.hand == ['Birds of Paradise']
@fx('K-ranger-silence')
def _(): g = W(); perm(g, 'Ranger-Captain of Eos'); return g.silence() and not g.on('Ranger-Captain of Eos')
@fx('K-reservoir')
def _():   # gain 1 per spell cast this turn so far; pay 50: 50 damage (held back before the turn-6 floor)
    g = W(T=7); perm(g, 'Aetherflux Reservoir'); g.mylife = 45; g.casts = 3; M().combat(g); return g.stats['reservoir_shots'] == 1 and min(g.life) <= 0

def register_candidate_usage():
    for n in ['Kaldra Compleat', 'Batterskull', 'Nettlecyst', 'Shadowspear', 'Leyline Axe', 'Lightning Greaves', 'Fireshrieker', 'Holy Avenger', "Swordsman's Steel",
              'Sword of Fire and Ice', "Umezawa's Jitte", "Commander's Plate", 'Hulkbuster Armor', "Bilbo's Ring", 'Forge Anew', 'Armored Skyhunter',
              'Captain America, Liberator', 'Shuri, the Black Panther', 'Ironsoul Enforcer', 'Storm, Queen of Wakanda', 'Bast, Panther Goddess',
              'Sram, Senior Edificer', 'Ardenn, Intrepid Archaeologist', 'Mother of Runes', 'Giver of Runes', 'Kuldotha Forgemaster', "Shuri's Fabricator",
              'Chrome Mox', 'Three Visits', 'Search for Glory', "Avacyn's Pilgrim", 'Ranger-Captain of Eos', 'Aetherflux Reservoir',
              'Flayer Husk', 'Benevolent Bodyguard']:
        REG['U-cast-' + n] = _usage_cast(n)
    REG['U-land-Exotic Orchard'] = _usage_land('Exotic Orchard')
    REG['U-cast-Summoner\'s Pact'] = _usage_cast("Summoner's Pact")
register_candidate_usage()

# ================================================================== combo packages (finite): Hydra Omnivore, Super State, Holy Avenger
@fx('H-hydra-spread')
def _():   # combat damage to an opponent: that much to each other opponent (not commander damage)
    g = W(T=7); h = perm(g, 'Hydra Omnivore'); M().hit(g, 8, who=h); return sorted(g.life) == [32, 32, 32] and g.cdmg == [0, 0, 0]
@fx('H-hydra-exo-tablekill')
def _():   # with Grafted Exoskeleton: 10 infect to one opponent = 10 poison to all three
    g = W(T=7); h = perm(g, 'Hydra Omnivore'); e = perm(g, 'Grafted Exoskeleton'); M().attach(g, e, h)
    M().one_combat(g, h, True); return g.dead() and g.poison == [10, 10, 10]
@fx('H-hydra-early-hold')
def _():   # before turn 6 the mandatory spread is held back too: nobody eliminated
    g = W(T=4); h = perm(g, 'Hydra Omnivore'); e = perm(g, 'Grafted Exoskeleton'); M().attach(g, e, h); g.poison = [0, 5, 5]
    M().one_combat(g, h, True); return len(g.alive()) == 3 and max(g.poison) <= 9
@fx('H-hydra-exo-pilot')
def _():   # the pilot puts a loose Exoskeleton on Hydra, and never moves it off (that would sacrifice Hydra)
    g = W(T=7); t = tchalla(g); h = perm(g, 'Hydra Omnivore'); e = perm(g, 'Grafted Exoskeleton'); [land(g, 'Plains') for _ in range(4)]
    M().equip_pass(g); M().equip_pass(g); return M().on_carrier(g, h) == [e] and g.on('Hydra Omnivore') and g.on(g.cmd)
@fx('H-hydra-tutor')
def _(): g = W(lib=['Plains', 'Stoneforge Mystic', 'Hydra Omnivore']); perm(g, 'Grafted Exoskeleton'); M().resolve(g, "Eladamri's Call"); return g.hand == ['Hydra Omnivore']
@fx('S-superstate')
def _():   # enchant creature: base 9/9, flying, first strike, trample, haste; combat damage spreads to every other opponent
    g = W(T=7); t = tchalla(g, sick=True); M().resolve(g, 'Super State'); k = M().kws(g, t)
    ok = M().power(g, t) == 9 and {'flying', 'trample', 'first strike', 'haste'} <= k and not t.sick
    M().one_combat(g, t, True); return ok and sorted(g.life) == [31, 31, 31] and max(g.cdmg) == 9
@fx('S-superstate-falls-off')
def _(): g = W(T=7); t = tchalla(g); M().resolve(g, 'Super State'); g.leave(t); M().upkeep(g); return not g.on('Super State') and 'Super State' in g.gy
@fx('S-superstate-no-target')
def _(): g = W(T=7); M().resolve(g, 'Super State'); return 'Super State' in g.hand
@fx('S-avenger')
def _():   # Holy Avenger: combat damage -> Super State from hand onto that creature, free
    g = W(T=7, hand=['Super State']); t = tchalla(g); e = perm(g, 'Holy Avenger'); M().attach(g, e, t); M().one_combat(g, t, True)
    return M().aura_on(g, t, 'Super State') and 'Super State' not in g.hand
@fx('S-tutor-order')
def _():   # Open the Armory: Genji Glove first, then Super State
    g = W(lib=['Plains', 'Genji Glove', 'Super State']); M().resolve(g, 'Open the Armory'); a = g.hand == ['Genji Glove']
    M().resolve(g, 'Open the Armory'); return a and 'Super State' in g.hand
@fx('S-sram-aura')
def _():
    g = W(T=7, lib=['Plains'] * 4, hand=['Super State']); t = tchalla(g); perm(g, 'Sram, Senior Edificer'); [land(g, 'Plains') for _ in range(7)]; M().main(g)
    return g.on('Super State') and len(g.lib) == 3

REG['U-cast-Hydra Omnivore'] = _usage_cast('Hydra Omnivore')
REG['U-cast-Super State'] = _usage_cast('Super State', lambda g: tchalla(g))

# ================================================================== round 2: creature Auras
@fx('A2-glitters')
def _():   # +1/+1 per artifact and/or enchantment we control
    g = W(T=6); t = tchalla(g); perm(g, 'Sol Ring'); perm(g, 'Sylvan Library'); M().resolve(g, 'All That Glitters')
    return M().power(g, t) == 2 + M().n_art(g) + 2 and M().aura_on(g, t, 'All That Glitters')
@fx('A2-rancor')
def _():   # +2/+0 trample; when it goes to the graveyard from the battlefield it returns to hand
    g = W(T=6); t = tchalla(g); M().resolve(g, 'Rancor'); ok = M().power(g, t) == 4 and 'trample' in M().kws(g, t)
    g.leave(t); M().upkeep(g); return ok and 'Rancor' in g.hand and not g.on('Rancor')
@fx('A2-ethereal')
def _(): g = W(T=6); t = tchalla(g); perm(g, 'Sylvan Library'); M().resolve(g, 'Ethereal Armor'); return M().power(g, t) == 2 + 2
@fx('A2-idyllic')
def _(): g = W(lib=['Plains', 'Sylvan Library', 'Super State']); M().resolve(g, 'Idyllic Tutor'); return g.hand == ['Super State']
@fx('A2-three-dreams')
def _(): g = W(lib=['Plains', 'Super State', 'Rancor', 'All That Glitters']); M().resolve(g, 'Three Dreams'); return set(g.hand) == {'Super State', 'Rancor', 'All That Glitters'}
@fx('A2-danitha')
def _():   # Aura and Equipment spells cost 1 less
    g = W(T=6, hand=['Genji Glove']); tchalla(g); perm(g, 'Danitha Capashen, Paragon'); [land(g, 'Plains') for _ in range(4)]; M().main(g); return g.on('Genji Glove')
@fx('A2-spiritdancer')
def _():   # +2/+2 per Aura attached; casting an Aura draws
    g = W(T=6, lib=['Plains'] * 3); k = perm(g, 'Kor Spiritdancer'); M().put_aura(g, 'Rancor', k)
    ok = M().power(g, k) == 0 + 2 + 2; g.cmd_zone = True; g.tax = 99; M().resolve(g, 'All That Glitters'); return ok and len(g.hand) == 1
@fx('A2-no-target')
def _(): g = W(T=6); M().resolve(g, 'Rancor'); return 'Rancor' in g.hand
for _n in ['All That Glitters', 'Rancor', 'Ethereal Armor', 'Idyllic Tutor', 'Three Dreams', 'Danitha Capashen, Paragon', 'Kor Spiritdancer']:
    REG['U-cast-' + _n] = _usage_cast(_n, (lambda g: tchalla(g)) if _n in ('All That Glitters', 'Rancor', 'Ethereal Armor') else None)

# ================================================================== Seb's suggestions (26 Nov)
@fx('B-steelseeker')
def _():   # an artifact enters (a Vibranium token counts): top card a land -> hand
    g = W(T=6, lib=['Plains', 'Genji Glove']); perm(g, 'Sarinth Steelseeker'); M().vib(g); return g.hand == ['Plains'] and g.lib == ['Genji Glove']
@fx('B-steelseeker-nonland')
def _(): g = W(T=6, lib=['Sol Ring', 'Plains']); perm(g, 'Sarinth Steelseeker'); M().vib(g); return g.hand == [] and g.lib[0] == 'Sol Ring'
@fx('B-dissident')
def _():   # an artifact enters: +1/+1 counter on a creature (the carrier)
    g = W(T=6); t = tchalla(g); c0 = t.ctr; perm(g, 'Yotian Dissident'); M().vib(g); g.enter('Sol Ring', sick=False); return t.ctr == c0 + 2
@fx('B-top')
def _():   # {1}: the best of the top three on top (a land when short of lands)
    g = W(T=3, lib=['Genji Glove', 'Colossus Hammer', 'Plains', 'Forest']); perm(g, "Sensei's Divining Top"); land(g, 'Plains'); land(g, 'Forest')
    M().top(g); return g.lib[0] == 'Plains' and set(g.lib[:3]) == {'Genji Glove', 'Colossus Hammer', 'Plains'}
@fx('B-ten-rings')
def _():   # end step: draw up to ten; maximum hand size ten
    g = W(T=7, lib=['Plains'] * 20, hand=['Forest'] * 3); perm(g, 'The Ten Rings'); M().end_step(g); n = len(g.hand); g.hand += ['Forest'] * 2; g.cleanup()
    return n == 10 and len(g.hand) == 10
@fx('B-cube')
def _():   # whenever we attack: a spell from the top six with mana value <= biggest attacker's power, free; rest to the bottom
    g = W(T=7, lib=['Plains', 'Genji Glove', 'Colossus Hammer', 'Forest', 'Plains', 'Forest', 'Savannah']); t = tchalla(g); t.ctr = 3; perm(g, 'Cosmic Cube')
    M().attack_triggers(g, [t], t); return g.on('Genji Glove') and g.lib[0] == 'Savannah'
@fx('B-cube-power-limit')
def _(): g = W(T=7, lib=['Genji Glove', 'Plains', 'Plains', 'Plains', 'Plains', 'Plains']); t = tchalla(g); perm(g, 'Cosmic Cube'); M().attack_triggers(g, [t], t); return not g.on('Genji Glove')
@fx('B-portal')
def _():   # enters: each opponent sacrifices three creatures (blockers gone); upkeep: a creature from our graveyard back
    g = W(T=9, mode='arch'); b0 = g.blockers(); g.enter('Portal to Phyrexia', sick=False); g.gy = ['Stoneforge Mystic']; M().upkeep(g)
    return g.blockers() == max(0, b0 - 3) and g.on('Stoneforge Mystic')
@fx('B-vaults')
def _():   # artifacts and enchantments from our graveyard back; Auras only with a creature to enchant
    g = W(T=7); g.gy = ['Colossus Hammer', 'Sylvan Library', 'Rancor', 'Plains']; M().resolve(g, 'Open the Vaults')
    return g.on('Colossus Hammer') and g.on('Sylvan Library') and 'Rancor' in g.gy and 'Plains' in g.gy
@fx('B-vaults-pilot')
def _(): g = W(T=7, hand=['Open the Vaults']); g.gy = ['Colossus Hammer', 'Genji Glove', 'Sylvan Library']; tchalla(g); [land(g, 'Plains') for _ in range(6)]; M().main(g); return g.on('Genji Glove')
@fx('B-memorial')
def _():   # our creatures: flying, trample, haste (first strike/vigilance: no blocks modelled); protection from black and red saves that share of removal
    g = W(T=7); t = tchalla(g, sick=True); perm(g, "Akroma's Memorial"); k = M().kws(g, t); h = 0
    for sd in range(300): g.rng.seed(sd); h += M().cmd_shield(g)
    return {'flying', 'trample', 'haste'} <= k and 190 < h < 280
for _n in ['Sarinth Steelseeker', 'Yotian Dissident', "Sensei's Divining Top", 'The Ten Rings', 'Cosmic Cube', 'Portal to Phyrexia', "Akroma's Memorial"]:
    REG['U-cast-' + _n] = _usage_cast(_n)
REG['U-cast-Open the Vaults'] = REG['B-vaults-pilot']
def _big(g): tchalla(g); [land(g, 'Plains') for _ in range(2)]
REG['U-cast-The Ten Rings'] = _usage_cast('The Ten Rings', _big)
REG['U-cast-Portal to Phyrexia'] = _usage_cast('Portal to Phyrexia', _big)

# ================================================================== pod interaction model (pod.py): each effect against our protection
import pod as PODM
def PG(T=6, arch=True, hands=None):
    g = W(T=T, mode='arch' if arch else 'pod'); g.pod = PODM.Pod(g); g.pod.hand = [list(h) for h in (hands or [[], [], []])]; g.pod.lib = [[], [], []]; return g
@fx('POD-edict-fodder')
def _():   # an edict takes our least valuable creature, not T'Challa
    g = PG(); t = tchalla(g); b = perm(g, 'Birds of Paradise'); g.pod.edict(1); return g.on(g.cmd) and not g.on('Birds of Paradise')
@fx('POD-edict-hexproof-useless')
def _():   # hexproof / protection / indestructible do not stop an edict
    g = PG(); t = tchalla(g); e = perm(g, 'Swiftfoot Boots'); M().attach(g, e, t); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t); g.pod.edict(1); return not g.on(g.cmd) and g.cmd_zone
@fx('POD-exile-beats-indestructible')
def _():
    g = PG(); t = tchalla(g); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t); t.ctr = 6
    g.pod.kill_creature(0, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return not g.on(g.cmd)
@fx('POD-destroy-vs-indestructible')
def _():
    g = PG(); t = tchalla(g); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t); t.ctr = 6
    g.pod.kill_creature(0, 'Withering Torment', {'how': 'destroy'}, 'B'); return g.on(g.cmd)
@fx('POD-plate-stops-black')
def _():
    g = PG(); t = tchalla(g); e = perm(g, "Commander's Plate"); M().attach(g, e, t); g.pod.kill_creature(1, 'Deadly Rollick', {'how': 'exile'}, 'B')
    a = g.on(g.cmd); g.pod.kill_creature(2, 'Swords to Plowshares', {'how': 'exile'}, 'W'); return a and not g.on(g.cmd)
@fx('POD-minus-wipe-kills-indestructible')
def _():
    g = PG(); t = tchalla(g); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t); g.pod.wipe('minus'); return not g.on(g.cmd)
@fx('POD-destroy-wipe-indestructible-lives')
def _():
    g = PG(); t = tchalla(g); h = perm(g, 'Hammer of Nazahn'); M().attach(g, h, t); b = perm(g, 'Birds of Paradise'); g.pod.wipe('destroy'); return g.on(g.cmd) and not g.on('Birds of Paradise')
@fx('POD-heroic-vs-minus')
def _():   # hexproof+indestructible (Heroic Intervention) does not save from -X/-X
    g = PG(); t = tchalla(g); g.hand = ['Heroic Intervention']; [land(g, 'Forest') for _ in range(2)]; g.pool_left = 2; g.pod.wipe('minus'); return not g.on(g.cmd)
@fx('POD-concealment-vs-minus')
def _(): g = PG(); t = tchalla(g); g.hand = ['Clever Concealment']; [land(g, 'Plains') for _ in range(4)]; g.pool_left = 4; g.pod.wipe('minus'); return g.on(g.cmd)
@fx('POD-artwipe')
def _():   # artifact wipe: our Equipment and rocks die; Vibranium and The One Ring (indestructible) survive
    g = PG(); t = tchalla(g); perm(g, 'Sol Ring'); perm(g, 'Genji Glove'); perm(g, 'The One Ring'); g.pod.art_wipe()
    return not g.on('Sol Ring') and not g.on('Genji Glove') and g.on('The One Ring') and any('vib' in p.tags for p in g.bf)
@fx('POD-nova-enchantments')
def _(): g = PG(); t = tchalla(g); M().resolve(g, 'Super State'); perm(g, 'Sylvan Library'); g.pod.art_wipe(ench=True); return not g.on('Super State') and not g.on('Sylvan Library')
@fx('POD-artifact-target-priority')
def _(): g = PG(); t = tchalla(g); perm(g, 'Cosmic Cube'); perm(g, 'Sol Ring'); g.pod.kill_noncreature(2, 'Vindicate', 'WB'); return not g.on('Cosmic Cube') and g.on('Sol Ring')
@fx('POD-counter')
def _():   # Y'shtola counters a key spell (when she has a counter and mana up); Chimil makes our spells uncounterable
    n = 0
    for sd in range(200):
        g = PG(hands=[[], [], ['Counterspell']]); g.pod.rng.seed(sd); n += g.pod.counters('Super State')
    g = PG(hands=[[], [], ['Counterspell']]); perm(g, 'Chimil, the Inner Sun'); return 60 < n < 140 and not any(g.pod.counters('Super State') for _ in range(20))
@fx('POD-politics')
def _():   # when the table is not focusing us, a targeted answer is pointed at us only sometimes (and only once we are the threat)
    g = PG(arch=False); t = tchalla(g); a = g.pod.threat(); t.ctr = 6; hits = 0
    for sd in range(300): g.pod.rng.seed(sd); hits += bool(g.pod.at_us())
    return (not a) and 80 < hits < 160
@fx('POLICY-seat-turn6-hold')
def _():   # owner rule 26 Nov: nobody is eliminated until every player has had turn 6 - in seat 3 our turn 6 comes before seat 4's, so we hold back
    g = W(T=6); g.seat = 3; g.life = [5, 5, 5]; g.damage(30); return len(g.alive()) == 3
@fx('POLICY-no-limit-us')
def _():   # owner rule 29 Dec: no turn limit - a lethal hit on turn 1 from the first seat ends the game, and it is not a policy failure
    g = W(T=1); g.seat = 1; g.life = [5, 5, 5]; g.damage(30); g2 = W(T=2); g2.seat = 1; g2.life = [2, 2, 2]; g2.drain(2)
    return g.dead() and g2.dead() and g2.stats['early_elim'] == 0
@fx('POLICY-no-limit-them')
def _():   # the opponents are as free as we are: a lethal swing on turn 3 kills us, and one opponent may finish another
    g = PV(T=3, seat=1); g.mylife = 5; g.pod.opp[0].hit_us(30); return g.mylife <= 0
@fx('POLICY-seat-turn6-last')
def _():   # in seat 4 everyone has had turn 6 by our turn 6: the kill is allowed
    g = W(T=6); g.seat = 4; g.life = [5, 5, 5]; g.damage(30); return g.dead()
@fx('POLICY-seat-turn7-first')
def _():   # in seat 1 the first allowed kill is our turn 7
    g = W(T=7); g.seat = 1; g.life = [5, 5, 5]; g.damage(30); return g.dead()
@fx('GERM-attacks')
def _():   # a living-weapon Germ (0/0 token) carrying Kaldra Compleat is a 5/5 haste attacker - it must be allowed to attack
    g = W(T=8); g.seat = 4; g.tax = 99; M().resolve(g, 'Kaldra Compleat'); gm = next(p for p in g.bf if p.name == 'Germ')
    return gm in M().attackers(g) and M().power(g, gm) == 5
@fx('ROUTE2-kaldra-superstate')
def _():   # A0.W secondary route, T'Challa unavailable: Kaldra Germ + Super State = 14/14 flying first strike trample; Super State copies the hit to every other opponent
    g = W(T=8); g.seat = 4; g.tax = 99; M().resolve(g, 'Kaldra Compleat'); M().resolve(g, 'Super State')
    car = M().carrier(g); g.life = [14, 14, 14]; M().one_combat(g, car, True)
    return car.name == 'Germ' and g.dead() and g.stats.get('route_other:token') == 1
@fx('ROUTE2-kaldra-hold-early')
def _():   # same board on turn 6 from seat 2: nobody may be eliminated yet - the hit is held back
    g = W(T=6); g.seat = 2; g.tax = 99; M().resolve(g, 'Kaldra Compleat'); M().resolve(g, 'Super State')
    car = M().carrier(g); g.life = [14, 14, 14]; M().one_combat(g, car, True); return len(g.alive()) == 3
# ------------------------------------------------------------------ pod model v2: opponents' threat boards (owner, 26 Nov: removal and wipes are control)
def PV(T=7, seat=4):
    g = PG(T=T); g.seat = seat
    for o in g.pod.opp: o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.sick_tok = 0; o.cmd_on = False; o.tax = 0; o.lands = 0; o.spent = 0
    return g
@fx('V2-krenko-doubles')
def _():   # Krenko, Mob Boss: {T}: create X 1/1 Goblins, X = Goblins you control (3 tokens + Krenko = 4 new)
    g = PV(); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 3; k.engines(); return k.tok == 7
@fx('V2-swords-krenko')
def _():   # our instant Swords exiles Krenko before he activates: commander off the table, recast costs 2 more
    g = PV(); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 3; g.hand = ['Swords to Plowshares']; g.pool_left = 1
    g.pod.window(k); k.engines(); return not k.cmd_on and k.tax == 2 and k.tok == 3 and 'Swords to Plowshares' in g.gy
@fx('V2-vanquish-wipes-goblins')
def _():   # Vanquish the Horde: destroy all creatures - the Goblin army too (Purphoros, indestructible, stays)
    g = PV(); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 9; k.bf['Purphoros, God of the Forge'] = 1; k.bf['Goblin King'] = 1
    M().resolve(g, 'Vanquish the Horde'); return k.tok == 0 and not k.cmd_on and k.bf['Goblin King'] == 0 and k.bf['Purphoros, God of the Forge'] == 1
@fx('V2-vigor-two-enchantments')
def _():   # Force of Vigor: destroy up to two target artifacts and/or enchantments - Coat of Arms and Impact Tremors
    g = PV(); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 8; k.bf['Coat of Arms'] = 1; k.bf['Impact Tremors'] = 1
    g.pod.answer('Force of Vigor'); return k.bf['Coat of Arms'] == 0 and k.bf['Impact Tremors'] == 0 and k.cmd_on
@fx('V2-swords-cannot-hit-purphoros')
def _():   # Purphoros is not a creature (devotion < 5) and is indestructible: Swords has no legal target there; Generous Gift destroys... nothing (indestructible) - only exile works
    g = PV(); k = g.pod.opp[0]; k.bf['Purphoros, God of the Forge'] = 1
    a = g.pod.answer('Swords to Plowshares'); b = g.pod.answer('Generous Gift'); return not a and not b and k.bf['Purphoros, God of the Forge'] == 1
@fx('V2-seph-loop-needs-altar')
def _():   # Gravecrawler + Phyrexian Altar + another Zombie + a drainer = the table drained out; destroy the Altar and the loop is gone
    g = PV(); s = g.pod.opp[1]; s.bf.update({'Gravecrawler': 1, 'Phyrexian Altar': 1, 'Gray Merchant of Asphodel': 1, 'Zulaport Cutthroat': 1})
    a = s.loop(); g.pod.answer('Force of Vigor'); return a and not s.loop() and s.bf['Phyrexian Altar'] == 0
@fx('V2-death-drains')
def _():   # Zulaport Cutthroat: each opponent loses 1 per creature of theirs dying - a wipe of 4 of their creatures costs us 4
    g = PV(); s = g.pod.opp[1]; s.bf['Zulaport Cutthroat'] = 1; s.tok = 3; life = g.mylife; s.wipe_creatures(); return g.mylife == life - 4
@fx('V2-teferi-sorcery-speed')
def _():   # Teferi, Time Raveler: we may cast spells only at sorcery speed - no instant answer on their turn, no instant protection
    g = PV(); y = g.pod.opp[2]; y.bf['Teferi, Time Raveler'] = 1; k = g.pod.opp[0]; k.cmd_on = True; k.tok = 5
    g.hand = ['Swords to Plowshares', 'Flare of Fortitude']; g.pool_left = 5; g.pod.window(k)
    return k.cmd_on and 'Swords to Plowshares' in g.hand and g.try_protect('target') is False
@fx('V2-floor-holds-damage')
def _():   # nobody is eliminated before every player has had turn 6: from seat 2 on turn 6, a lethal swing leaves us at 1
    g = PV(T=6, seat=2); k = g.pod.opp[0]; g.mylife = 5; k.hit_us(30); a = g.mylife == 1
    g2 = PV(T=7, seat=1); g2.mylife = 5; g2.pod.opp[0].hit_us(30); return a and g2.mylife <= 0
@fx('V2-threshold')
def _():   # a lone 1/1 token is not worth a Swords: the pilot keeps it
    g = PV(); k = g.pod.opp[0]; k.tok = 1; g.hand = ['Swords to Plowshares']; g.pool_left = 1; g.pod.window(k); return 'Swords to Plowshares' in g.hand
@fx('V2-vanquish-pilot')
def _():   # the pilot wipes when the opponents' boards (10 Goblins) dwarf ours and T'Challa is not on the battlefield; Vanquish costs 1 less per creature on the battlefield (theirs too)
    g = PV(); k = g.pod.opp[0]; k.tok = 10; g.hand = ['Vanquish the Horde']; [land(g, 'Plains') for _ in range(2)]
    M().main(g); return k.tok == 0 and 'Vanquish the Horde' in g.gy
@fx('V2-vanquish-hold')
def _():   # two Goblin tokens are not worth wiping our own board
    g = PV(); k = g.pod.opp[0]; k.tok = 2; g.hand = ['Vanquish the Horde']; [land(g, 'Plains') for _ in range(8)]
    M().main(g); return k.tok == 2 and 'Vanquish the Horde' in g.hand
@fx('V2-propaganda-blocks')
def _():   # Propaganda: creatures can't attack Y'shtola unless we pay {2} each - with no spare mana T'Challa's hit goes to another opponent
    g = PV(); g.pod.opp[2].bf['Propaganda'] = 1; t = tchalla(g); t.ctr = 6; g.life = [40, 40, 5]
    M().one_combat(g, t, True); return g.life[2] == 5 and min(g.life[0], g.life[1]) < 40
@fx('V2-propaganda-paid')
def _():   # with {2} spare the pilot pays and attacks the opponent closest to death (Y'shtola at 5)
    g = PV(); g.pod.opp[2].bf['Propaganda'] = 1; t = tchalla(g); t.ctr = 6; g.life = [40, 40, 5]; [land(g, 'Plains') for _ in range(2)]
    M().one_combat(g, t, True); return g.life[2] <= 0 and g.stats.get('propaganda_paid') == 1
@fx('V2-seph-left-alone')
def _():   # owner's pod: Sephiroth never answers Krenko, and nobody touches Sephiroth's engine before turn 9 (unless his loop is live)
    g = PV(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 6; s = g.pod.opp[1]; s.bf['Zulaport Cutthroat'] = 1
    a = not g.pod.cross(1, 'Withering Torment', {'how': 'destroy'}) if False else g.pod.polite(1, k)
    b = g.pod.polite(2, s); g.T = 9; c = not g.pod.polite(2, s)
    return a and b and c
@fx('V2-real-chump')
def _():   # Krenko's untapped Goblin tokens chump a big ground T'Challa: no damage, one token dies
    g = PV(); k = g.pod.opp[0]; k.tok = 5; g.life = [40, 40, 40]; t = tchalla(g); t.ctr = 8
    for o in g.pod.opp[1:]: o.dead = False
    g.life = [10, 40, 40]; M().one_combat(g, t, True); return g.life[0] == 10 and k.tok == 4
@fx('V2-tapped-attackers-cannot-block')
def _():   # Goblins that attacked on Krenko's turn are still tapped on ours: no chump
    g = PV(); k = g.pod.opp[0]; k.tok = 5; k.tapped_n = 5; t = tchalla(g); t.ctr = 8; g.life = [10, 40, 40]
    M().one_combat(g, t, True); return g.life[0] <= 1 and k.tok == 5
@fx('V2-flier-over-goblins')
def _():   # Goblin tokens cannot block a flier
    g = PV(); k = g.pod.opp[0]; k.tok = 5; t = tchalla(g); t.ctr = 8; t.tags.add('flying'); g.life = [10, 40, 40]
    M().one_combat(g, t, True); return g.life[0] <= 1 and k.tok == 5
@fx('V2-faerie-blocks-flier')
def _():   # Sephiroth's Bitterblossom Faeries fly: they chump a flying T'Challa, and the dying Faerie drains us through Zulaport
    g = PV(); s = g.pod.opp[1]; s.tok = 2; s.fly_tok = 2; s.bf['Zulaport Cutthroat'] = 1; t = tchalla(g); t.ctr = 8; t.tags.add('flying')
    g.life = [40, 10, 40]; life = g.mylife; M().one_combat(g, t, True); return g.life[1] >= 10 and s.tok == 1 and g.mylife == life - 1   # (Sephiroth also gains from the drain)
@fx('V2-trample-through-chump')
def _():   # trample: a 1-toughness chump soaks 1, the rest goes through
    g = PV(); k = g.pod.opp[0]; k.tok = 5; thru = k.block(10, {'trample'}, 30); return thru == 9 and k.tok == 4
# ------------------------------------------------------------------ 30 Nov semantic review (Oracle text vs engine behaviour)
@fx('E-flail-colours-counted')
def _():   # Conqueror's Flail counts colours among our permanents: mono-white Puresteel alone = +1; add a black Germ (Nettlecyst) = G, W... counted live
    g = W(T=6); p = perm(g, 'Puresteel Paladin'); e = perm(g, "Conqueror's Flail"); M().attach(g, e, p); a = M().power(g, p) == 2 + 1
    h = W(T=6); t = tchalla(h); f = perm(h, "Conqueror's Flail"); M().attach(h, f, t); perm(h, 'Nettlecyst'); b = M().power(h, t) == 2 + 3
    return a and b and M().toughness(g, p) == 2 + 1
@fx('E-tchalla-attacks-not-lead')
def _():   # T'Challa attacks alongside a bigger carrier: his attack trigger still makes a tapped Vibranium
    g = W(T=6); t = tchalla(g); c = perm(g, 'Stonehewer Giant'); e = perm(g, 'Swordsman\'s Steel'); M().attach(g, e, c)
    n0 = sum(1 for p in g.bf if 'vib' in p.tags); M().one_combat(g, c, True)
    return t.tapped and sum(1 for p in g.bf if 'vib' in p.tags) == n0 + 1

@fx('E-promenade')
def _():   # Bountiful Promenade: untapped (three opponents), taps for G or W
    g = W(T=6); p = g.enter('Bountiful Promenade', sick=False, tags=('land',)); return g.enters_tapped('Bountiful Promenade') is False and g.can_pay('{G}') and g.can_pay('{W}')
@fx('E-jitte-no-static')
def _():   # Umezawa's Jitte gives no static bonus (its +2/+2 is an activated, until-end-of-turn pump); Blackblade is +1/+1 per land, nothing flat
    import sim_wakanda as S
    j = S.eqinfo("Umezawa's Jitte"); b = S.eqinfo('Blackblade Reforged'); return (j['p'], j['t']) == (0, 0) and (b['p'], b['t']) == (0, 0) and b['sc'] == (1, 'land')
