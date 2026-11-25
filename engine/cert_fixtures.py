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
def run_all():
    out = {}
    for i, f in REG.items():
        try: r = f(); out[i] = (bool(r), '' if r else 'expected result not met')
        except Exception as e: out[i] = (False, 'error: %r' % e)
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
def _(): g = W(T=3, hand=['Temple Garden']); M().land_drops(g); return not g.bf[0].tapped and g.mylife == 38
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
    g = W(T=3, hand=['Windswept Heath'], lib=['Temple Garden']); M().land_drops(g)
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
    g = W(); perm(g, 'Selesnya Signet'); a0 = g.avail(); land(g, 'Plains'); return a0 == 1 and g.can_pay('{G}{W}') and not g.can_pay('{G}{W}{W}')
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
def _():   # each turn: lose 1 per burden, then tap: +1 burden, draw that many (no cap)
    g = W(lib=['Plains'] * 20); perm(g, 'The One Ring')
    for _ in range(4): M().upkeep(g)
    return len(g.hand) == 1 + 2 + 3 + 4 and g.mylife == 40 - (0 + 1 + 2 + 3)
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
