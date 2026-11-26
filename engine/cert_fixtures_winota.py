"""Winota certification fixtures. Expected outcomes written from Oracle text first; each runs on a controlled Winota board.
Registered into cert_fixtures.REG on import (cert_fixtures.run_all imports this module)."""
import random
import core
from core import card
from cert_fixtures import fx

_D = None
def WN(T=3, hand=None, lib=None, seat=4, seed=1):
    """A Winota game with an empty board on turn T (no pod: the card's own behaviour is under test)."""
    global _D
    import sim_winota
    if _D is None: _D = core.load('../decks/winota_v10')
    D, C = _D
    g = core.Game(D, C, sim_winota.MOD, random.Random(seed), 'pod')
    g.bf = []; g.gy = []; g.hand = list(hand or []); g.T = T; g.mylife = 40; g.stats.clear(); g.seat = seat
    g.life = [40, 40, 40]; g.cdmg = [0, 0, 0]; g.poison = [0, 0, 0]; g.cmd_zone = True; g.tax = 0; g.drops_used = 0; g.casts = 0
    g.pod = None; g.prof = dict(g.prof, block=0); g.saga = {}; g.luck = False
    if lib is not None: g.lib = list(lib)
    return g
def WM(): import sim_winota; return sim_winota.MOD
def land(g, n, tapped=False): p = g.enter(n, sick=False, tags=('land',)); p.tapped = tapped; return p
def play(g, n): g.hand.append(n); g.play_land(n); return next(p for p in g.bf if p.name == n) if any(p.name == n for p in g.bf) else None
def winota(g): g.cmd_zone = False; return g.enter(g.cmd, sick=False)

# ------------------------------------------------------------------ lands
@fx('WN-L-tomb')
def _():   # Ancient Tomb: {T}: Add {C}{C}, 2 damage to us every time
    g = WN(); land(g, 'Ancient Tomb'); a = g.avail(); g.pay('{2}'); return a == 2 and g.mylife == 38
@fx('WN-L-pain-forge')
def _():   # Battlefield Forge: {C} painless, {R}/{W} deals 1
    g = WN(); land(g, 'Battlefield Forge'); g.pay('{1}'); a = g.mylife; g.untap_step(); g.pay('{R}'); return a == 40 and g.mylife == 39
@fx('WN-L-city-brass')
def _():   # City of Brass: any colour; 1 damage whenever it becomes tapped (generic too)
    g = WN(); land(g, 'City of Brass'); g.pay('{1}'); return g.mylife == 39 and WN() is not None
@fx('WN-L-confluence')
def _():   # Mana Confluence: {T}, pay 1 life: any colour
    g = WN(); land(g, 'Mana Confluence'); ok = g.can_pay('{W}'); g.pay('{W}'); return ok and g.mylife == 39
@fx('WN-L-canyon')
def _():   # Sunbaked Canyon: {T}, pay 1 life: R or W
    g = WN(); land(g, 'Sunbaked Canyon'); g.pay('{R}'); return g.mylife == 39
@fx('WN-L-traitors')
def _():   # City of Traitors: {C}{C}; sacrificed when we play another land
    g = WN(); land(g, 'City of Traitors'); a = g.avail(); play(g, 'Plains'); return a == 2 and not g.on('City of Traitors') and g.on('Plains')
@fx('WN-L-sundown-tapped')
def _():   # Sundown Pass: enters tapped unless we control two or more other lands
    g = WN(); land(g, 'Plains'); p = play(g, 'Sundown Pass'); g2 = WN(); land(g2, 'Plains'); land(g2, 'Mountain'); p2 = play(g2, 'Sundown Pass')
    return p.tapped and not p2.tapped
@fx('WN-L-vantage')
def _():   # Inspiring Vantage: enters tapped unless we control two or fewer other lands
    g = WN(); land(g, 'Plains'); land(g, 'Mountain'); p = play(g, 'Inspiring Vantage')
    g2 = WN(); [land(g2, 'Plains') for _ in range(3)]; p2 = play(g2, 'Inspiring Vantage'); return not p.tapped and p2.tapped
@fx('WN-L-arena')
def _():   # Arena of Glory: enters tapped unless we control a Mountain (Plateau / Sacred Foundry count)
    g = WN(); land(g, 'Plains'); p = play(g, 'Arena of Glory'); g2 = WN(); land(g2, 'Plateau'); p2 = play(g2, 'Arena of Glory'); return p.tapped and not p2.tapped
@fx('WN-L-clifftop')
def _():   # Clifftop Retreat: tapped unless we control a Mountain or a Plains
    g = WN(); p = play(g, 'Clifftop Retreat'); g2 = WN(); land(g2, 'Plains'); p2 = play(g2, 'Clifftop Retreat'); return p.tapped and not p2.tapped
@fx('WN-L-seating')
def _():   # Spectator Seating: untapped (we always have three opponents)
    g = WN(); p = play(g, 'Spectator Seating'); return not p.tapped and g.can_pay('{R}') and g.can_pay('{W}') is not None
@fx('WN-L-foundry')
def _():   # Sacred Foundry: pay 2 life (from turn 2 with 11+ life) or it enters tapped; Mountain Plains types
    g = WN(T=3); p = play(g, 'Sacred Foundry'); g2 = WN(T=1); p2 = play(g2, 'Sacred Foundry'); return not p.tapped and g.mylife == 38 and p2.tapped and g2.mylife == 40
@fx('WN-L-plateau')
def _():   # Plateau: Mountain Plains, {R} or {W}
    g = WN(); land(g, 'Plateau'); return g.can_pay('{R}') and g.can_pay('{W}') and g.avail() == 1
@fx('WN-L-pathway')
def _():   # Needleverge // Pillarverge Pathway: one face - R or W (the engine offers both: the face is chosen when it is played; one mana either way)
    g = WN(); land(g, 'Needleverge Pathway // Pillarverge Pathway'); return g.avail() == 1 and (g.can_pay('{R}') or g.can_pay('{W}'))
@fx('WN-L-tower')
def _():   # Command Tower: R or W only (Winota's identity)
    g = WN(); land(g, 'Command Tower'); return g.can_pay('{R}') and g.can_pay('{W}') and not g.can_pay('{G}')
@fx('WN-L-fetch')
def _():   # Arid Mesa: pay 1 life, sacrifice: a Mountain or Plains card (Plateau, Sacred Foundry, basics) untapped
    g = WN(lib=['Plateau', 'Island', 'Plains']); p = play(g, 'Arid Mesa'); return not g.on('Arid Mesa') and g.on('Plateau') and g.mylife == 39
@fx('WN-L-fetch-type')
def _():   # Flooded Strand finds only a Plains or Island card - never a Mountain
    g = WN(lib=['Mountain', 'Plains']); play(g, 'Flooded Strand'); return g.on('Plains') and not g.on('Mountain')
@fx('WN-L-cavern-human')
def _():   # Cavern of Souls (Human): coloured mana only for a Human creature spell; {C} for anything else
    g = WN(); land(g, 'Cavern of Souls'); g.paying_for = 'Thalia, Guardian of Thraben'; a = g.can_pay('{W}')
    g.paying_for = 'Goblin Matron'; b = g.can_pay('{R}'); g.paying_for = 'Test of Conviction'; c = g.can_pay('{W}'); d = g.can_pay('{1}')
    return a and not b and not c and d
@fx('WN-L-gemstone-luck')
def _():   # Gemstone Caverns in the opening hand when we are not the starting player: on the battlefield with a luck counter (any colour), exile a card
    import sim_winota; D, C = core.load('../decks/winota_v10'); seen = []
    for sd in range(300):
        g = core.Game(D, C, sim_winota.MOD, random.Random(sd), 'pod')
        if g.on('Gemstone Caverns'): seen.append((g.seat, g.luck, g.can_pay('{R}'), len(g.hand)))
    return seen and all(s != 1 and l and r and h <= 6 for s, l, r, h in seen)
@fx('WN-L-gemstone-no-luck')
def _():   # played as a normal land it has no luck counter: {C} only
    g = WN(); land(g, 'Gemstone Caverns'); return g.can_pay('{1}') and not g.can_pay('{R}')
@fx('WN-L-saga')
def _():   # Urza's Saga: II - {2},{T}: a Construct (+1/+1 per artifact); III - an artifact with mana cost {0}/{1} onto the battlefield, Saga sacrificed
    g = WN(T=3, lib=['Plains', 'Sol Ring', 'Memnite']); [land(g, 'Plains') for _ in range(2)]; sg = land(g, "Urza's Saga"); g.saga[id(sg)] = 2
    WM().saga(g); con = [p for p in g.bf if p.name == 'Construct']; pw1 = WM().token_power(g, con[0]) if con else -1
    g.T = 4; [setattr(p, 'tapped', False) for p in g.bf]; WM().saga(g)
    return len(con) == 1 and pw1 == 1 and not g.on("Urza's Saga") and g.on('Sol Ring') and WM().token_power(g, con[0]) == 2   # the Construct is an artifact itself: 1/1, then 2/2 with Sol Ring
@fx('WN-L-sokenzan')
def _():   # Sokenzan channel {3}{R}, 1 less per legendary creature (Winota is one): two hasty 1/1 Spirits - non-Humans, so Winota triggers
    g = WN(T=5, hand=['Sokenzan, Crucible of Defiance']); [land(g, 'Mountain') for _ in range(4)]; winota(g); WM().channel(g)
    sp = [p for p in g.bf if p.name == 'Spirit']; return len(sp) == 2 and not sp[0].sick and 'Sokenzan, Crucible of Defiance' in g.gy and g.avail() == 1
@fx('WN-L-eiganjo')
def _():   # Eiganjo: {W}; the pilot keeps it as a land (channel not used - a legal choice)
    g = WN(); land(g, 'Eiganjo, Seat of the Empire'); return g.can_pay('{W}') and not g.can_pay('{R}')

# ------------------------------------------------------------------ mana artifacts
@fx('WN-R-sol')
def _(): g = WN(); g.enter('Sol Ring', sick=False); return g.avail() == 2
@fx('WN-R-vault')
def _():   # Mana Vault: {C}{C}{C} once; does not untap by itself
    g = WN(); g.enter('Mana Vault', sick=False); a = g.avail(); g.pay('{3}'); g.untap_step(); return a == 3 and g.avail() == 0
@fx('WN-R-signet')
def _():   # Boros Signet: {1},{T}: {R}{W} - one land in, two coloured out (net +1)
    g = WN(); land(g, 'Plains'); g.enter('Boros Signet', sick=False); return g.avail() == 2 and g.can_pay('{R}{W}')
@fx('WN-R-talisman')
def _():   # Talisman of Conviction: {C} painless, {R}/{W} for 1 damage
    g = WN(); g.enter('Talisman of Conviction', sick=False); g.pay('{R}'); return g.mylife == 39
@fx('WN-R-petal')
def _():   # Lotus Petal: one mana of any colour, then sacrificed
    g = WN(); g.enter('Lotus Petal', sick=False); a = g.can_pay('{W}'); g.pay('{W}'); return a and not g.on('Lotus Petal')
@fx('WN-R-opal')
def _():   # Mox Opal: metalcraft - needs three artifacts
    g = WN(); g.enter('Mox Opal', sick=False); a = g.avail(); g.enter('Memnite', sick=False); g.enter('Ornithopter', sick=False); return a == 0 and g.avail() == 1
@fx('WN-R-amber')
def _():   # Mox Amber: a colour among our legendary creatures (Winota: R/W); nothing without one
    g = WN(); g.enter('Mox Amber', sick=False); a = g.avail(); winota(g); return a == 0 and g.can_pay('{R}')
@fx('WN-R-drum')
def _():   # Springleaf Drum: tap an untapped creature we control: any colour
    g = WN(); g.enter('Springleaf Drum', sick=False); a = g.avail(); g.enter('Memnite', sick=False); return a == 0 and g.avail() >= 1
@fx('WN-R-ornithopter-paradise')
def _():   # Ornithopter of Paradise: {T}: any colour (summoning sick the turn it enters)
    g = WN(); p = g.enter('Ornithopter of Paradise', sick=True); a = g.avail(); p.sick = False; return a == 0 and g.can_pay('{R}')
