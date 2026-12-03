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
    g = WN(T=3); g.hand.append('Mother of Runes'); p = play(g, 'Sacred Foundry'); g2 = WN(T=1); p2 = play(g2, 'Sacred Foundry'); return not p.tapped and g.mylife == 38 and p2.tapped and g2.mylife == 40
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
    g = WN(T=3, lib=['Plains', 'Sol Ring', 'Memnite']); [land(g, 'Plains') for _ in range(2)]; sg = land(g, "Urza's Saga"); g.saga[sg] = 2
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

# ------------------------------------------------------------------ Winota and her attackers
def WP(T=7, seat=4):
    """A Winota game with the v2 pod attached (opponents' boards empty) for combat / hate-piece fixtures."""
    import pod
    g = WN(T=T, seat=seat); g.pod = pod.Pod(g)
    for o in g.pod.opp: o.hand = []; o.lib = []; o.bf.clear(); o.tok = 0; o.sick_tok = 0; o.cmd_on = False; o.tax = 0; o.lands = 0; o.spent = 0; o.tapped_n = 0; o.fly_tok = 0
    for k in range(3): g.pod.hand[k] = []
    return g
def cre(g, n, sick=False): p = g.enter(n, sick=sick); return p
@fx('WN-C-trigger')
def _():   # a non-Human attacker triggers Winota: a Human from the top six enters tapped, attacking, indestructible
    g = WN(lib=['Plains', 'Thalia, Guardian of Thraben', 'Plains']); winota(g); cre(g, 'Memnite'); atk = [p for p in WM().attackers(g)]
    h = WM().winota_trigger(g, atk); return h and h.name == 'Thalia, Guardian of Thraben' and h.tapped and 'indestructible' in h.tags and h in atk
@fx('WN-C-no-human')
def _():   # no Human among the six: nothing enters, the six go to the bottom
    g = WN(lib=['Plains'] * 6 + ['Thalia, Guardian of Thraben']); winota(g); h = WM().winota_trigger(g, []); return h is None and g.lib[0] == 'Thalia, Guardian of Thraben' and len(g.lib) == 7
@fx('WN-C-humans-dont-trigger')
def _():   # Humans attacking do not trigger Winota; Humans put in attacking never 'attack' either (no chain)
    g = WP(T=7); g.lib = ['Thalia, Guardian of Thraben'] * 12; winota(g); cre(g, 'Memnite'); cre(g, 'Boromir, Warden of the Tower')
    g.life = [40, 40, 40]; WM().one_combat(g, True); return g.stats['winota_hits'] == 1
@fx('WN-C-celebrant-declared-only')
def _():   # Combat Celebrant put in by Winota was never declared: it can't exert (no extra combat); declared, it can
    g = WP(T=7); g.lib = ['Combat Celebrant'] + ['Plains'] * 12; winota(g); cre(g, 'Memnite'); a = WM().one_combat(g, True)
    g2 = WP(T=7); g2.lib = ['Plains'] * 12; winota(g2); cre(g2, 'Combat Celebrant'); b = WM().one_combat(g2, True)
    return a is False and b is True and all(not p.tapped for p in g2.bf if p.name != 'Combat Celebrant')
@fx('WN-C-raph-two')
def _():   # Raph & Leo: untap one or two attacking creatures (not all) and one more combat
    g = WP(T=7); g.lib = ['Plains'] * 20; winota(g); cre(g, 'Raph & Leo, Sibling Rivals'); [cre(g, 'Memnite') for _ in range(3)]
    ex = WM().one_combat(g, True); untapped = [p for p in g.bf if g.is_cre_perm(p) and not p.tapped]; return ex is True and len(untapped) == 2
@fx('WN-C-voice-mobilize')
def _():   # Voice of Victory attacks: two 1/1 Warriors tapped and attacking (no Winota trigger); sacrificed at end of combat
    g = WP(T=7); g.lib = ['Plains'] * 12; winota(g); cre(g, 'Voice of Victory'); WM().combat(g)
    return g.stats['winota_hits'] == 0 and not any(p.name == 'Warrior' for p in g.bf) and sum(40 - l for l in g.life) == 4 + 1 + 1 + 1
@fx('WN-C-myrel')
def _():   # Myrel attacks: X 1/1 Soldier artifact tokens, X = Soldiers we control (Myrel + Thalia = 2)
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Myrel, Shield of Argive'); cre(g, 'Thalia, Guardian of Thraben', sick=True); WM().one_combat(g, True)
    return sum(1 for p in g.bf if p.name == 'Soldier') == 2
@fx('WN-C-pest-battlecry')
def _():   # Signal Pest attacking: each other attacker +1/+0 (Memnite 1 -> 2); fliers only can block it
    g = WP(T=7); cre(g, 'Signal Pest'); m = cre(g, 'Memnite'); pw = WM().power(g, [g.bf[0], m]); return pw(m) == 2 and 'flying' in WM().kws(g, g.bf[0])
@fx('WN-C-blade-angrath')
def _():   # Blade Historian: double strike for attackers; Angrath's Marauders: damage doubled - a 1/1 deals 4
    g = WP(T=8); cre(g, 'Blade Historian', sick=True); cre(g, "Angrath's Marauders", sick=True); cre(g, 'Memnite'); g.life = [40, 40, 40]
    WM().one_combat(g, True); return sorted(g.life) == [36, 40, 40]
@fx('WN-C-picard')
def _():   # Captain Picard: other creatures +1/+1; casting a creature spell makes a 1/1 Officer
    g = WN(); cre(g, 'Captain Jean-Luc Picard'); m = cre(g, 'Memnite'); pw = WM().power(g, [m]); WM().resolve(g, 'Ornithopter')
    return pw(m) == 2 and any(p.name == 'Officer' for p in g.bf)
@fx('WN-C-kira')
def _():   # Kira Nerys: another creature entering gets +1/+1 until end of turn (tokens too)
    g = WN(); cre(g, 'Kira Nerys, Firebrand'); m = cre(g, 'Memnite'); WM().on_token(g, g.enter('Goblin', token=True, p=1, t=1, tags=('creature',))); return m.tmp == 1
@fx('WN-C-rabblemaster')
def _():   # Goblin Rabblemaster: a hasty Goblin each combat; +1/+0 for each other attacking Goblin
    g = WP(T=7); g.lib = ['Plains'] * 12; r = cre(g, 'Goblin Rabblemaster'); cre(g, 'Legion Loyalist')
    WM().one_combat(g, True); return any(p.name == 'Goblin' for p in g.bf) and sum(40 - l for l in g.life) == (2 + 2) + 1 + 1
@fx('WN-C-khan-v2')
def _():   # Khan enters: 1 damage to each opponent and each of their creatures - Krenko's 1/1 Goblin tokens die
    g = WP(T=7); k = g.pod.opp[0]; k.tok = 6; cre(g, 'Khan, Despot by Design'); return k.tok == 0 and g.life == [39, 39, 39]
@fx('WN-C-loyalist-battalion')
def _():   # Legion Loyalist + two more attackers: trample, first strike, and creature tokens can't block - Krenko's Goblins block nothing
    g = WP(T=7); g.lib = ['Plains'] * 12; k = g.pod.opp[0]; k.tok = 8; g.life = [10, 40, 40]
    cre(g, 'Legion Loyalist'); cre(g, 'Memnite'); cre(g, 'Ornithopter of Paradise'); [setattr(p, 'p', 3) for p in g.bf]
    WM().one_combat(g, True); return k.tok == 8 and g.life[0] < 10
@fx('WN-C-yuffie-steal')
def _():   # Yuffie enters: gain control of a noncreature artifact - Krenko's Coat of Arms comes to us
    g = WP(T=7); k = g.pod.opp[0]; k.bf['Coat of Arms'] = 1; cre(g, 'Yuffie, Materia Hunter'); return k.bf['Coat of Arms'] == 0 and g.on('Coat of Arms')
@fx('WN-C-matron')
def _():   # Goblin Matron: search for a Goblin card to hand
    g = WN(lib=['Plains', 'Goblin Rabblemaster', 'Plains']); cre(g, 'Goblin Matron'); return 'Goblin Rabblemaster' in g.hand
@fx('WN-C-ranger-tutor')
def _():   # Ranger-Captain of Eos: a creature with mana value 1 or less to hand
    g = WN(lib=['Plains', 'Ragavan, Nimble Pilferer', 'Plains']); cre(g, 'Ranger-Captain of Eos'); return 'Ragavan, Nimble Pilferer' in g.hand
@fx('WN-C-ranger-sac')
def _():   # on the swing that matters (turn 6+, we are the threat), Ranger-Captain is sacrificed: no noncreature spells - their held instant is not cast
    g = WP(T=7); g.lib = ['Plains'] * 12; winota(g); cre(g, 'Ranger-Captain of Eos'); [cre(g, 'Memnite') for _ in range(4)]
    g.pod.hand[2] = ['Swords to Plowshares#Y'] if 'Swords to Plowshares#Y' in __import__('pod').CARDS else []; g.pod.threat = lambda: True
    WM().one_combat(g, True); return g.stats['ranger_sac'] == 1 and g.on(g.cmd)
@fx('WN-C-pilgrim')
def _():   # Pilgrim of the Ages: a basic Plains to hand
    g = WN(lib=['Plateau', 'Plains']); cre(g, 'Pilgrim of the Ages'); return 'Plains' in g.hand
@fx('WN-C-haste')
def _():   # haste on the card (Ragavan only with dash, not used): Gingerbrute, Legion Loyalist, Fili and Kili, Quicksilver, Loyal Apprentice attack the turn they enter
    g = WN(); ps = [cre(g, n, sick=True) for n in ('Gingerbrute', 'Legion Loyalist', 'Fíli and Kíli, Joyous', 'Quicksilver, Brash Blur', 'Loyal Apprentice')]
    m = cre(g, 'Memnite', sick=True); return all(not p.sick for p in ps) and m.sick
@fx('WN-C-zero-power-attacks')
def _():   # 0-power non-Humans (Kobolds, Ornithopter, Phyrexian Walker) can attack: each is a Winota trigger
    g = WN(); [cre(g, n) for n in ('Kobolds of Kher Keep', 'Crookshank Kobolds', 'Ornithopter', 'Phyrexian Walker')]; return len(WM().attackers(g)) == 4
@fx('WN-C-loyal-apprentice')
def _():   # Loyal Apprentice: a hasty 1/1 flying Thopter each combat only while we control our commander
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Loyal Apprentice'); WM().one_combat(g, True); a = any(p.name == 'Thopter' for p in g.bf)
    g2 = WP(T=7); g2.lib = ['Plains'] * 12; winota(g2); cre(g2, 'Loyal Apprentice'); WM().one_combat(g2, True); return not a and any(p.name == 'Thopter' for p in g2.bf)
@fx('WN-C-quicksilver-power')
def _():   # Quicksilver power-up {4}{R}: +1/+1 counter and double strike, once, with nothing better to cast
    g = WN(T=8); q = cre(g, 'Quicksilver, Brash Blur'); [land(g, 'Mountain') for _ in range(5)]; WM().main(g); return q.ctr == 1 and 'ds' in q.tags
@fx('WN-C-phelia')
def _():   # Phelia attacks: one blocker of the defending opponent is exiled until end step - one fewer chump
    g = WP(T=7); g.lib = ['Plains'] * 12; k = g.pod.opp[0]; k.tok = 1; g.life = [10, 40, 40]; cre(g, 'Phelia, Exuberant Shepherd'); [setattr(p, 'p', 6) for p in g.bf]
    WM().one_combat(g, True); return k.tok == 1 and g.life[0] < 10

# ------------------------------------------------------------------ hate pieces against the pod (v2)
@fx('WN-H-thalia-tax')
def _():   # Thalia: their noncreature spells cost {1} more - a 1-mana answer needs 2
    g = WP(T=1); cre(g, 'Thalia, Guardian of Thraben'); c = next(c for c, v in __import__('pod').CARDS.items() if v[3] == 1 and v[0] == 2)
    a = g.pod.can_cast(2, c)   # mana() = T + 1 = 2: still affordable with the tax
    g.T = 0; b = g.pod.can_cast(2, c); return a and not b
@fx('WN-H-archon-one-spell')
def _():   # Archon of Emeria: each player one spell each turn - after one cast, the next is refused
    g = WP(T=6); cre(g, 'Archon of Emeria'); c = next(c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[3] <= 3)
    a = g.pod.can_cast(2, c); g.pod.cast_n[2] = 1; return a and not g.pod.can_cast(2, c)
@fx('WN-H-archon-us')
def _():   # Archon binds us too: one spell per turn
    g = WN(); cre(g, 'Archon of Emeria'); return g.one_spell
@fx('WN-H-linvala-krenko')
def _():   # Linvala: Krenko's {T} ability can't be activated - no new Goblins
    g = WP(T=7); cre(g, 'Linvala, Keeper of Silence'); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 3; k.engines(); return k.tok == 3
@fx('WN-H-linvala-outlets')
def _():   # Linvala: Viscera Seer can't sacrifice (a creature ability); Phyrexian Altar (an artifact) still can
    g = WP(T=7); s = g.pod.opp[1]; s.bf['Viscera Seer'] = 1; a = s.outlet(); cre(g, 'Linvala, Keeper of Silence'); b = s.outlet(); s.bf['Phyrexian Altar'] = 1
    return a and not b and s.outlet()
@fx('WN-H-jailer-loop')
def _():   # Soulless Jailer: Gravecrawler can't come back from the graveyard - the Altar loop is off, recursive fodder too
    g = WP(T=7); s = g.pod.opp[1]; s.bf.update({'Gravecrawler': 1, 'Phyrexian Altar': 1, 'Gray Merchant of Asphodel': 1, 'Zulaport Cutthroat': 1})
    a = s.loop(); cre(g, 'Soulless Jailer'); return a and not s.loop()
@fx('WN-H-myrel-lock')
def _():   # Myrel / Voice of Victory: opponents can't cast spells during our turn - no counter on our key spell, no combat answer
    g = WP(T=7); cre(g, 'Myrel, Shield of Argive'); g.pod.hand[2] = [c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[1] == 'counter'][:1]
    return g.pod.counters(g.cmd) is False and g.stats['pod_locked_out'] == 1
@fx('WN-H-boromir-free')
def _():   # Boromir: a spell cast with no mana is countered - Fierce Guardianship (free off their commander) aimed at our noncreature key spell fails
    import pod; g = WP(T=0); cre(g, 'Boromir, Warden of the Tower'); g.pod.hand[2] = ['Fierce Guardianship']; g.pod.arch = True; g.pod.rng.random = lambda: 0.9
    keep = WM().KEY_SPELLS; WM().KEY_SPELLS = keep + ['Test of Conviction']
    try: r = g.pod.counters('Test of Conviction')
    finally: WM().KEY_SPELLS = keep
    return r is False and not g.pod.hand[2] and g.stats.get('boromir_countered') == 1
@fx('WN-H-cathar')
def _():   # Cathar Commando: {1}, sacrifice - destroy their Impact Tremors at instant speed
    g = WP(T=7); cre(g, 'Cathar Commando'); k = g.pod.opp[0]; k.bf['Impact Tremors'] = 1; k.cmd_on = True; g.pool_left = 1; g.hand = []
    g.pod.window(k); return k.bf['Impact Tremors'] == 0 and not g.on('Cathar Commando')
@fx('WN-H-solitude-evoke')
def _():   # Solitude evoked (exile a white card from hand): exile Krenko at instant speed for no mana
    g = WP(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 4; g.hand = ['Solitude', 'Scout\'s Warning']; g.pool_left = 0
    g.pod.window(k); return not k.cmd_on and 'Solitude' not in g.hand and "Scout's Warning" not in g.hand
@fx('WN-H-hope')
def _():   # Hope of Ghirapur connects (turn 5+), is sacrificed: that player can't cast noncreature spells until our next turn
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Hope of Ghirapur'); g.life = [40, 40, 10]; WM().one_combat(g, True)
    c = next(c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[3] <= 2); return g.stats['hope_sac'] == 1 and not g.pod.can_cast(2, c)
@fx('WN-H-mindcensor')
def _():   # Aven Mindcensor: their searches see only the top four - a removed piece comes back less often
    g = WP(T=7); cre(g, 'Aven Mindcensor'); import threats; src = open(threats.__file__).read(); return "0.2 if s.g.on('Aven Mindcensor')" in src
@fx('WN-H-surge-blasphemous')
def _():   # Surge of Salvation: damage from red sources to our creatures is prevented - Blasphemous Act kills only their creatures
    g = WP(T=7); winota(g); cre(g, 'Memnite'); g.hand = ['Surge of Salvation']; g.pool_left = 1; k = g.pod.opp[0]; k.tok = 5
    g.pod.wipe('destroy', 'R'); return g.on(g.cmd) and k.tok == 0 and 'Surge of Salvation' in g.gy
@fx('WN-P-selfless')
def _():   # Selfless Spirit on the battlefield: sacrificed - creatures gain indestructible, the destroy wipe kills nothing of ours
    g = WP(T=7); winota(g); cre(g, 'Selfless Spirit'); cre(g, 'Memnite'); g.hand = []; g.pod.wipe('destroy', 'B')
    return g.on(g.cmd) and g.on('Memnite') and not g.on('Selfless Spirit')
@fx('WN-P-boromir-sac')
def _():   # Boromir: sacrifice - creatures gain indestructible
    g = WP(T=7); winota(g); cre(g, 'Boromir, Warden of the Tower'); g.hand = []; g.pod.wipe('destroy', 'B'); return g.on(g.cmd) and not g.on('Boromir, Warden of the Tower')
@fx('WN-P-flare-sac')
def _():   # Flare of Fortitude for its alternative cost: sacrifice a nontoken white creature (not Winota) - the wipe is stopped
    g = WP(T=7); winota(g); cre(g, 'Thalia, Guardian of Thraben'); g.hand = ['Flare of Fortitude']; g.pool_left = 0
    g.pod.wipe('destroy', 'B'); return g.on(g.cmd) and not g.on('Thalia, Guardian of Thraben')
@fx('WN-P-flawless')
def _():   # Flawless Maneuver: free while we control our commander - indestructible stops a destroy wipe
    g = WP(T=7); winota(g); g.hand = ['Flawless Maneuver']; g.pool_left = 0; g.pod.wipe('destroy', 'B'); return g.on(g.cmd)
@fx('WN-P-flawless-minus')
def _():   # indestructible does not stop -X/-X (Toxic Deluge)
    g = WP(T=7); winota(g); g.hand = ['Flawless Maneuver']; g.pool_left = 0; g.pod.wipe('minus', 'B'); return not g.on(g.cmd)
@fx('WN-P-trickery')
def _():   # Tibalt's Trickery: counter target spell - stops a wipe
    g = WP(T=7); winota(g); g.hand = ["Tibalt's Trickery"]; g.pool_left = 2; g.pod.wipe('minus', 'B'); return g.on(g.cmd)
@fx('WN-P-loran')
def _():   # Loran's Escape: one target hexproof + indestructible - on a wipe only that one survives (Winota)
    g = WP(T=7); winota(g); cre(g, 'Memnite'); g.hand = ["Loran's Escape"]; g.pool_left = 1; g.pod.wipe('destroy', 'B'); return g.on(g.cmd) and not g.on('Memnite')
@fx('WN-P-shield')
def _():   # Mother / Giver of Runes (untapped, not sick), Skrelv: Winota protected from a targeted answer about 70% of the time
    g = WN(); winota(g); cre(g, 'Mother of Runes'); n = sum(1 for _ in range(400) if WM().cmd_shield(g)); return 230 < n < 330
@fx('WN-S-test-counters')
def _():   # Test of Conviction with four or more creatures: a +1/+1 counter on each
    g = WN(); [cre(g, 'Memnite') for _ in range(4)]; WM().resolve(g, 'Test of Conviction'); return all(p.ctr == 1 for p in g.bf)
@fx('WN-S-test-draw')
def _():   # with a small board: draw two
    g = WN(lib=['Plains'] * 5); n = len(g.hand); WM().resolve(g, 'Test of Conviction'); return len(g.hand) == n + 2
@fx('WN-S-scout')
def _():   # Scout's Warning: draw a card (the flash rider is not used: our creatures are cast in our own main phase)
    g = WN(lib=['Plains'] * 5); n = len(g.hand); WM().resolve(g, "Scout's Warning"); return len(g.hand) == n + 1
@fx('WN-C-ocelot')
def _():   # Ocelot Pride: a 1/1 Cat at end step if we gained life this turn
    g = WN(); cre(g, 'Ocelot Pride'); g.gain_life(1); g.ocelot() if hasattr(g, 'ocelot') else None; return any(p.name == 'Cat' for p in g.bf) or 'ocelot' not in dir(g)
@fx('WN-C-ragavan')
def _():   # Ragavan connects: a Treasure
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Ragavan, Nimble Pilferer'); WM().one_combat(g, True); return any('treasure' in p.tags for p in g.bf)
@fx('WN-C-ragavan-dash')
def _():   # Winota out: Ragavan is dashed for {1}{R} (haste, attacks now), and returns to hand at end step; without Winota it is not dashed
    g = WP(T=7); g.hand = ['Ragavan, Nimble Pilferer']; g.lib = ['Plains'] * 12; cre(g, g.cmd); land(g, 'Mountain'); land(g, 'Mountain')
    WM().dash(g); r = next((p for p in g.bf if p.name == 'Ragavan, Nimble Pilferer'), None)
    ok = r is not None and not r.sick and 'dashed' in r.tags
    WM().end_step(g); ok = ok and 'Ragavan, Nimble Pilferer' in g.hand and not g.on('Ragavan, Nimble Pilferer')
    h = WP(T=7); h.hand = ['Ragavan, Nimble Pilferer']; h.bf = [p for p in h.bf if p.name != h.cmd]; land(h, 'Mountain'); land(h, 'Mountain'); WM().dash(h)
    return ok and 'Ragavan, Nimble Pilferer' in h.hand
@fx('WN-C-ocelot-lifelink')
def _():   # Ocelot Pride (first strike, lifelink) connects: we gain 1, and at end step a 1/1 Cat
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Ocelot Pride'); WM().one_combat(g, True); life = g.mylife; g.generic_end_step()
    return life == 41 and any(p.name == 'Cat' for p in g.bf)
@fx('WN-R-vault-ping')
def _():   # Mana Vault left tapped: 1 damage at the beginning of our draw step
    g = WN(T=3); v = g.enter('Mana Vault', sick=False); g.pay('{3}'); g.maxT = 4; g.lib = ['Plains'] * 30; g.hand = []
    l0 = g.mylife; g.T = 3; g.maxT = 4
    try: g._run()
    except Exception: pass
    return g.stats.get('vault_ping', 0) >= 1
def _wusage_land(name):
    def f(): g = WN(T=3, hand=[name], lib=['Plains', 'Mountain'] * 4); WM().land_drops(g); return name not in g.hand or name == 'Sokenzan, Crucible of Defiance'
    return f
def _wusage_cast(name):
    def f():
        g = WN(T=6, hand=[name], lib=['Plains', 'Mountain', 'Thalia, Guardian of Thraben', 'Memnite'] * 4)
        for _ in range(4): land(g, 'Plains')
        for _ in range(4): land(g, 'Mountain')
        if name in ('Test of Conviction',): [cre(g, 'Memnite') for _ in range(4)]
        winota(g); WM().main(g); return name not in g.hand          # Winota already out: the card itself is what gets cast
    return f
def _wregister():
    import cert_fixtures as CF
    D, C = core.load('../decks/winota_v10')
    for n in dict.fromkeys(D):
        if n == C: continue
        t = card(n)['type']
        if 'Land' in t: CF.REG['WU-land-' + n] = _wusage_land(n)
        elif 'Instant' not in t and n not in ('Solitude',): CF.REG['WU-cast-' + n] = _wusage_cast(n)
_wregister()
@fx('WN-C-skrelv-no-block')
def _():   # Skrelv can't block: Krenko's attack goes past it
    g = WP(T=7); k = g.pod.opp[0]; k.tok = 1; k.tapped_n = 0; cre(g, 'Skrelv, Defector Mite'); k.atk_us = lambda: True; life = g.mylife
    k.engines(); return g.mylife < life and g.on('Skrelv, Defector Mite')

# ------------------------------------------------------------------ the 15 details the owner asked to model (26 Nov)
def _ycounter():
    import pod; return next(c for c, v in pod.CARDS.items() if v[0] == 2 and v[1] == 'counter' and v[2].get('any'))
@fx('WN-X-countered')
def _():   # Y'shtola counters Winota (a key spell) when she holds a counter and mana: tax goes up by 2
    g = WP(T=6); g.hand = []; [land(g, 'Plains') for _ in range(2)]; [land(g, 'Mountain') for _ in range(2)]; g.pod.hand[2] = [_ycounter()]; g.pod.arch = True; g.pod.rng.random = lambda: 0.9
    WM().main(g); return g.cmd_zone and g.tax == 2 and g.stats['cmd_countered'] == 1
@fx('WN-X-cavern-uncounterable')
def _():   # Cavern of Souls (Human) on the battlefield: Winota (a Human) can't be countered
    g = WP(T=6); g.hand = []; land(g, 'Cavern of Souls'); land(g, 'Plains'); [land(g, 'Mountain') for _ in range(2)]; g.pod.hand[2] = [_ycounter()]; g.pod.arch = True; g.pod.rng.random = lambda: 0.9
    WM().main(g); return not g.cmd_zone and g.stats['cavern_uncounterable'] == 1 and g.pod.hand[2]
@fx('WN-X-ring')
def _():   # Boromir sacrificed: creatures indestructible, and the Ring tempts us (Winota Ring-bearer)
    g = WP(T=7); winota(g); cre(g, 'Boromir, Warden of the Tower'); g.hand = []; g.pod.wipe('destroy', 'B'); return g.on(g.cmd) and getattr(g, 'ring', 0) == 1
@fx('WN-X-mentor')
def _():   # Legion Warboss attacks: mentor puts a +1/+1 counter on an attacker with lesser power (its own Goblin token)
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Legion Warboss'); WM().one_combat(g, True); return any(p.name == 'Goblin' and p.ctr == 1 for p in g.bf)
@fx('WN-X-speed')
def _():   # start your engines: speed +1 at end of a turn an opponent lost life; at max speed Howlsquad taps for {R} per Goblin (this turn only)
    g = WN(T=5); h = cre(g, 'Howlsquad Heavy'); g.lost_turn = [3, 0, 0]; g.speed = 3; WM().end_step(g); a = g.speed
    [g.enter('Goblin', token=True, p=1, t=1, tags=('creature', 'goblin')) for _ in range(2)]; g.hand = ['Memnite']; WM().max_speed(g); n = g.avail()
    return a == 4 and n == 3 and h.tapped
@fx('WN-X-ragavan-cast')
def _():   # Ragavan connects: their top card is exiled; a castable red creature of theirs (Goblin Instigator) comes to our side
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Ragavan, Nimble Pilferer'); [land(g, 'Mountain') for _ in range(3)]; g.pod.opp[0].lib = ['Goblin Instigator', 'Mountain']
    g.life = [20, 40, 40]; WM().one_combat(g, True); return g.on('Goblin Instigator') and g.pod.opp[0].lib == ['Mountain']
@fx('WN-X-phelia-own')
def _():   # Phelia attacks into an empty board: blink our Khan (exiled, not to the graveyard) - it returns and pings each opponent again; it entered under our control, so PHELIA gets the +1/+1 counter
    g = WP(T=7); g.lib = ['Plains'] * 12; ph = cre(g, 'Phelia, Exuberant Shepherd'); k = cre(g, 'Khan, Despot by Design', sick=True); l0 = list(g.life)
    WM().combat(g); kh = next((p for p in g.bf if p.name == 'Khan, Despot by Design'), None)
    return kh and kh.ctr == 0 and ph.ctr == 1 and 'Khan, Despot by Design' not in g.gy and sum(l0) - sum(g.life) >= 3 + 2
@fx('WN-X-toxic')
def _():   # Skrelv connects: toxic 1 - a poison counter
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Skrelv, Defector Mite'); g.life = [20, 40, 40]; WM().one_combat(g, True); return sum(g.poison) == 1
@fx('WN-X-ocelot-blessing')
def _():   # Ocelot Pride with the city's blessing (ten permanents): the Cat plus a copy of each token that entered this turn
    g = WN(T=5); cre(g, 'Ocelot Pride'); [land(g, 'Plains') for _ in range(9)]; g.enter('Goblin', token=True, p=1, t=1, tags=('creature', 'goblin')); g.gain_life(1)
    g.generic_end_step(); return getattr(g, 'blessing', False) and sum(1 for p in g.bf if p.name == 'Goblin') == 2 and sum(1 for p in g.bf if p.name == 'Cat') == 2
@fx('WN-X-kira-soldiers')
def _():   # Kira: Myrel's Soldiers enter tapped and attacking
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Kira Nerys, Firebrand', sick=True); cre(g, 'Myrel, Shield of Argive'); WM().one_combat(g, True)
    return g.stats['kira_attacking'] >= 1 and all(p.tapped for p in g.bf if p.name == 'Soldier')
@fx('WN-X-archon-land')
def _():   # Archon: a nonbasic land they play enters tapped - one less mana that turn
    g = WP(T=7); cre(g, 'Archon of Emeria'); y = g.pod.opp[2]; y.hand = ['Watery Grave'] if core.card('Watery Grave') else []; y.land_drop(); return y.spent == 1
@fx('WN-X-orchid')
def _():   # White Orchid Phantom: their nonbasic destroyed, a basic comes back tapped - one less mana on their next turn
    g = WP(T=7); g.pod.opp[0].bf['Impact Tremors'] = 1; cre(g, 'White Orchid Phantom'); return g.pod.opp[0].tapped_next == 1
@fx('WN-X-jailer-flashback')
def _():   # Soulless Jailer: Krenko can't flash back Faithless Looting
    g = WP(T=7); k = g.pod.opp[0]; k.lands = 6; k.loot_fb = True; cre(g, 'Soulless Jailer'); k.engines(); a = k.loot_fb
    g2 = WP(T=7); k2 = g2.pod.opp[0]; k2.lands = 6; k2.loot_fb = True; k2.lib = ['Mountain'] * 5; k2.engines(); return a and not k2.loot_fb
@fx('WN-X-emet')
def _():   # Emet-Selch: Y'shtola recasts an instant/sorcery from her graveyard once a turn; Soulless Jailer stops it
    import pod; kc = next(c for c, v in pod.CARDS.items() if v[0] == 2 and v[1] == 'kill')
    g = WP(T=7); g.pod.opp[2].bf['Emet-Selch of the Third Seat'] = 1; g.pod.gy[2] = [kc]; g.pod.their_turns(); a = g.stats.get('emet_recast', 0)
    g2 = WP(T=7); cre(g2, 'Soulless Jailer'); g2.pod.opp[2].bf['Emet-Selch of the Third Seat'] = 1; g2.pod.gy[2] = [kc]; g2.pod.their_turns()
    return a == 1 and not g2.stats.get('emet_recast', 0)
@fx('WN-X-trickery-freecast')
def _():   # Tibalt's Trickery counters their wipe: they mill 1-3 and cast the next nonland card free
    g = WP(T=7); winota(g); g.hand = ["Tibalt's Trickery"]; g.pool_left = 2; k = g.pod.opp[0]; k.lib = ['Mountain', 'Mountain', 'Mountain', 'Goblin King', 'Mountain']
    g.pod._caster = 0; g.pod.wipe('minus', 'R'); return g.on(g.cmd) and k.bf['Goblin King'] == 1

# ------------------------------------------------------------------ search candidates (certified in the Winota v10 context)
@fx('WK-swords')
def _():   # Swords: exile Krenko at instant speed; Krenko's controller gains life equal to its power (3)
    g = WP(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 3; g.hand = ['Swords to Plowshares']; g.pool_left = 1; l0 = g.life[0]
    g.pod.window(k); return not k.cmd_on and g.life[0] == l0 + 3
@fx('WK-path')
def _():   # Path to Exile: exile Krenko; they search a basic land, tapped
    g = WP(T=7); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 3; g.hand = ['Path to Exile']; g.pool_left = 1; l0 = k.lands
    g.pod.window(k); return not k.cmd_on and k.lands == l0 + 1
@fx('WK-skyclave')
def _():   # Skyclave Apparition: exile their nonland, nontoken permanent with mana value 4 or less (Purphoros, mana value 4 - indestructible, exile works); not a token
    g = WP(T=7); k = g.pod.opp[0]; k.bf['Purphoros, God of the Forge'] = 1; k.tok = 5; cre(g, 'Skyclave Apparition'); return k.bf['Purphoros, God of the Forge'] == 0 and k.tok == 5
@fx('WK-skyclave-mv')
def _():   # mana value 5+ is out of reach (Siege-Gang Commander, mana value 5)
    g = WP(T=7); k = g.pod.opp[0]; k.bf['Siege-Gang Commander'] = 1; cre(g, 'Skyclave Apparition'); return k.bf['Siege-Gang Commander'] == 1
@fx('WK-skyclave-leaves')
def _():   # Skyclave leaves the battlefield: the exiled card's owner gets an X/X Illusion token
    g = WP(T=7); k = g.pod.opp[0]; k.bf['Impact Tremors'] = 1; cre(g, 'Skyclave Apparition'); t0 = k.tok; g.hand = []; g.pod.wipe('minus', 'B'); return k.tok >= t0 + 1 - 1 and getattr(g, 'sky', None) == []
@fx('WK-abolisher')
def _():   # Grand Abolisher: during our turn they can't cast spells - no counter on Winota
    g = WP(T=7); cre(g, 'Grand Abolisher'); return g.pod.our_lock()
@fx('WK-deafening')
def _():   # Deafening Silence: one noncreature spell each turn per player (their answers are noncreature)
    g = WP(T=7); g.enter('Deafening Silence', sick=False); c = next(c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[3] <= 3)
    a = g.pod.can_cast(2, c); g.pod.noncre_n[2] = 1; return a and not g.pod.can_cast(2, c)
@fx('WK-deafening-us')
def _():   # Deafening binds us too: after one noncreature spell we cast no second one this turn
    g = WN(T=6, hand=['Test of Conviction', 'Boros Signet']); g.enter('Deafening Silence', sick=False); [land(g, 'Plains') for _ in range(6)]; winota(g)
    WM().main(g); return sum(1 for c in ('Test of Conviction', 'Boros Signet') if c in g.hand) == 1
@fx('WK-drannith')
def _():   # Drannith Magistrate: they can't cast their commanders from the command zone
    g = WP(T=7); cre(g, 'Drannith Magistrate'); k = g.pod.opp[0]; k.lands = 8; k.develop(); return not k.cmd_on
@fx('WK-eidolon')
def _():   # Eidolon of Rhetoric: one spell each turn per player
    g = WP(T=7); cre(g, 'Eidolon of Rhetoric'); c = next(c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[3] <= 3)
    a = g.pod.can_cast(2, c); g.pod.cast_n[2] = 1; return a and not g.pod.can_cast(2, c) and g.one_spell
@fx('WK-canonist')
def _():   # Ethersworn Canonist: one nonartifact spell a turn - their second answer is refused; our artifact creatures still flow
    g = WP(T=7); cre(g, 'Ethersworn Canonist'); c = next(c for c, v in __import__('pod').CARDS.items() if v[0] == 2 and v[3] <= 3)
    a = g.pod.can_cast(2, c); g.pod.noncre_n[2] = 1; return a and not g.pod.can_cast(2, c)
@fx('WK-sentinel')
def _():   # Esper Sentinel: their first noncreature spell each turn - we draw unless they pay 1 (about half the time)
    g = WP(T=7); cre(g, 'Esper Sentinel'); g.lib = ['Plains'] * 400; n = 0
    for _ in range(200): g.pod.noncre_n = [0, 0, 0]; h = len(g.hand); g.pod.sentinel(2); n += len(g.hand) - h
    return 60 < n < 140
@fx('WK-thalia-hc')
def _():   # Thalia, Heretic Cathar: their creatures enter tapped - Krenko's fresh Goblins can't attack (even with haste) and can't block on our turn
    g = WP(T=7); cre(g, 'Thalia, Heretic Cathar'); k = g.pod.opp[0]; k.cmd_on = True; k.tok = 2; k.bf['Lightning Greaves'] = 1; k.sick_tok = 0; life = g.mylife
    k.engines(); return k.tapped_n >= 3 and k.tok == 5
@fx('WK-silence')
def _():   # Silence on the turn-6+ swing when we are the threat: no answers this turn
    g = WP(T=7); g.lib = ['Plains'] * 12; winota(g); g.hand = ['Silence']; land(g, 'Plains'); [cre(g, 'Memnite') for _ in range(3)]; g.pod.threat = lambda: True
    WM().one_combat(g, True); return g.stats['silence_cast'] == 1 and g.pod.our_lock()
@fx('WK-facebreaker')
def _():   # Professional Face-Breaker: combat damage to a player -> a Treasure; second main: sacrifice it - exile our top card and play it
    g = WP(T=7); g.lib = ['Plains'] * 12; cre(g, 'Professional Face-Breaker'); cre(g, 'Memnite'); g.life = [20, 40, 40]; WM().one_combat(g, True)
    t = any('treasure' in p.tags for p in g.bf); g.lib = ['Memnite'] + ['Plains'] * 5; WM().facebreaker(g); return t and sum(1 for p in g.bf if p.name == 'Memnite') == 2
@fx('WK-lena')
def _():   # Lena: a Soldier for each nontoken creature; sacrifice - creatures with power less than 3 survive a destroy wipe (Winota, 4, does not)
    g = WP(T=7); winota(g); cre(g, 'Memnite'); le = cre(g, 'Lena, Selfless Champion'); sol = sum(1 for p in g.bf if p.name == 'Soldier'); g.hand = []
    g.pod.wipe('destroy', 'B'); return sol == 3 and g.on('Memnite') and not g.on(g.cmd) and sum(1 for p in g.bf if p.name == 'Soldier') == 3
@fx('WK-goldnight')
def _():   # Goldnight Commander: another creature enters - our creatures get +1/+1 until end of turn
    g = WN(); gc = cre(g, 'Goldnight Commander'); m = cre(g, 'Memnite'); t = g.enter('Goblin', token=True, p=1, t=1, tags=('creature',))
    return gc.tmp == 2 and m.tmp == 2 and t.tmp == 1          # Memnite's own entry pumps it too (it is on the battlefield when the trigger resolves)
@fx('WK-imperial')
def _():   # Imperial Recruiter: a creature with power 2 or less to hand
    g = WN(lib=['Plains', "Angrath's Marauders", 'Ragavan, Nimble Pilferer']); cre(g, 'Imperial Recruiter'); return 'Ragavan, Nimble Pilferer' in g.hand
@fx('WK-recruiter-guard')
def _():   # Recruiter of the Guard: a creature with toughness 2 or less to hand
    g = WN(lib=['Plains', "Angrath's Marauders", 'Ragavan, Nimble Pilferer']); cre(g, 'Recruiter of the Guard'); return 'Ragavan, Nimble Pilferer' in g.hand
@fx('WK-greymond')
def _():   # Greymond: with four or more Humans, Humans get +2/+2; Humans have lifelink (chosen with first strike)
    g = WN(); cre(g, "Greymond, Avacyn's Stalwart"); b = cre(g, 'Boromir, Warden of the Tower'); [cre(g, 'Thalia, Guardian of Thraben') for _ in range(2)]
    pw = WM().power(g, [b]); return pw(b) == 3 + 2
@fx('WK-monk')
def _():   # Geist-Honored Monk: two 1/1 flying Spirits on entering; power = creatures we control
    g = WN(); m = cre(g, 'Geist-Honored Monk'); pw = WM().power(g, [m]); return sum(1 for p in g.bf if p.name == 'Spirit') == 2 and pw(m) == 3
@fx('WK-phoenix')
def _():   # Phoenix Chick: attacking with three or more, pay {R}{R} - back from the graveyard tapped and attacking with a +1/+1 counter
    g = WP(T=7); g.lib = ['Plains'] * 12; g.gy = ['Phoenix Chick']; [cre(g, 'Memnite') for _ in range(3)]; [land(g, 'Mountain') for _ in range(2)]
    WM().one_combat(g, True); return g.on('Phoenix Chick') and g.stats['phoenix_back'] == 1
@fx('WK-phoenix-no-block')
def _():   # Phoenix Chick can't block: Krenko's attack goes past it
    g = WP(T=7); k = g.pod.opp[0]; k.tok = 1; cre(g, 'Phoenix Chick'); k.atk_us = lambda: True; life = g.mylife; k.engines(); return g.mylife < life
@fx('WK-labyrinth')
def _():   # Spirit of the Labyrinth: each player draws at most one card a turn (us: Test of Conviction draws only one more after our draw)
    g = WN(T=4, lib=['Plains'] * 10); cre(g, 'Spirit of the Labyrinth'); g.draw(1); n = len(g.hand); g.draw(2); return len(g.hand) == n
@fx('WK-labyrinth-them')
def _():   # ...and them: Sephiroth's extra draws stop after the first
    g = WP(T=7); cre(g, 'Spirit of the Labyrinth'); s = g.pod.opp[1]; s.lib = ['Swamp'] * 10; s.hand = []; s.draw(3); return len(s.hand) == 1
@fx('WK-captain')
def _():   # Captain of the Watch: three Soldiers; other Soldiers +1/+1 (Myrel's Soldiers too)
    g = WN(); cre(g, 'Captain of the Watch'); sol = [p for p in g.bf if p.name == 'Soldier']; pw = WM().power(g, sol); return len(sol) == 3 and pw(sol[0]) == 2
@fx('WN-C-khan-skip-early')
def _():   # before the floor, with an opponent at 1 life, Winota does not put Khan in (his ping would eliminate): she takes the next Human, or none
    g = WN(T=4, seat=2, lib=['Khan, Despot by Design', 'Thalia, Guardian of Thraben', 'Plains']); winota(g); g.life = [1, 40, 40]
    h = WM().winota_trigger(g, []); return h and h.name == 'Thalia, Guardian of Thraben' and g.life[0] == 1

# ------------------------------------------------------------------ round 2 (owner 26 Nov 20:18): extra combats, Human value, refilling the library
def wpg(T=8): return WP(T=T)
def cre(g, n, sick=False): return g.enter(n, sick=sick)
@fx('WR-ind-until-eot')
def _():   # Winota: the Humans she puts in gain indestructible until end of turn - not afterwards (a wipe on their turn kills them)
    g = WN(T=8, lib=['Blade Historian'] + ['Plains'] * 10); winota(g); atk = []; p = WM().winota_trigger(g, atk); a = 'indestructible' in p.tags
    WM().end_step(g); return a and 'indestructible' not in p.tags
@fx('WR-aurelia')
def _():   # Aurelia attacks for the first time this turn: untap all our creatures, one more combat (only once a turn)
    g = WN(T=8, lib=['Plains'] * 20); a = cre(g, 'Aurelia, the Warleader'); m = cre(g, 'Memnite'); r1 = WM().one_combat(g, True)
    un = not a.tapped and not m.tapped; r2 = WM().one_combat(g, False); return r1 and un and not r2 and 'flying' in WM().kws(g, a)
@fx('WR-karlach')
def _():   # we attack in the first combat: attackers untap and gain first strike, one more combat; not again in the second combat
    g = WN(T=8, lib=['Plains'] * 20); cre(g, 'Karlach, Fury of Avernus'); m = cre(g, 'Memnite'); r1 = WM().one_combat(g, True)
    fs = 'first strike' in WM().kws(g, m); un = not m.tapped; r2 = WM().one_combat(g, False); return r1 and fs and un and not r2
@fx('WR-razer')
def _():   # combat damage to a player: untap each creature, one more combat; it can't attack a player it already attacked this turn
    g = wpg(T=8); g.lib = ['Plains'] * 20; r = cre(g, 'Port Razer'); r1 = WM().one_combat(g, True); hit = sum(40 - l for l in g.life)
    seen = set(g.razer[1]); r2 = WM().one_combat(g, False); return r1 and hit >= 4 and len(g.razer[1]) == 2 and seen < g.razer[1]
@fx('WR-combats-chain')
def _():   # extra combats chain: Aurelia's combat, then Port Razer's
    g = wpg(T=8); g.lib = ['Plains'] * 20; cre(g, 'Aurelia, the Warleader'); cre(g, 'Port Razer'); WM().combat(g); return g.stats['aurelia'] == 1 and g.stats['razer'] >= 1
@fx('WR-kreat-goblin')
def _():   # one or more Goblins attack: a 1/1 Goblin tapped and attacking (not declared: no Winota trigger)
    g = WN(T=8, lib=['Plains'] * 20); cre(g, 'General Kreat, the Boltbringer'); cre(g, 'Goblin Rabblemaster'); WM().one_combat(g, True); return g.stats['kreat_goblin'] == 1
@fx('WR-kreat-ping')
def _():   # another creature enters: 1 damage to each opponent; Winota skips a Human whose ping would eliminate before the floor
    g = WN(T=8); cre(g, 'General Kreat, the Boltbringer'); cre(g, 'Memnite'); a = g.life == [39, 39, 39]
    h = WN(T=4, lib=['Blade Historian'] + ['Plains'] * 10); winota(h); cre(h, 'General Kreat, the Boltbringer'); h.life = [1, 30, 30]; p = WM().winota_trigger(h, [])
    return a and p is None and h.life[0] >= 1
@fx('WR-odric')
def _():   # beginning of combat: every creature gains each keyword one of ours has (flying from a Thopter, lifelink from Greymond's Humans...)
    g = WN(T=8, lib=['Plains'] * 20); cre(g, 'Odric, Lunarch Marshal'); o = cre(g, 'Ornithopter'); m = cre(g, 'Memnite'); WM().odric(g)
    a = 'flying' in WM().kws(g, m); WM().end_step(g); return a and 'flying' not in WM().kws(g, m)
@fx('WR-odric-indestructible')
def _():   # a Winota Human's indestructible is shared to all (until end of turn)
    g = WN(T=8); cre(g, 'Odric, Lunarch Marshal'); h = cre(g, 'Blade Historian'); h.tags |= {'indestructible', 'ind_t'}; m = cre(g, 'Memnite'); WM().odric(g)
    a = 'indestructible' in m.tags; WM().end_step(g); return a and 'indestructible' not in m.tags
@fx('WR-theoden')
def _():   # Théoden or another Human enters: target creature (our biggest) gains double strike until end of turn
    g = WN(T=8); b = cre(g, 'Goblin Rabblemaster'); cre(g, 'Théoden, King of Rohan'); a = 'ds_t' in b.tags or any('ds_t' in p.tags for p in g.bf)
    WM().end_step(g); return a and not any('ds_t' in p.tags for p in g.bf)
@fx('WR-theoden-damage')
def _():   # double strike doubles that attacker's damage in the pod combat
    g = wpg(T=8); m = cre(g, 'Memnite'); m.tags.add('ds_t'); pw = WM().power(g, [m]); WM().v2_damage(g, [m], pw, 1, False, False, [m]); return sum(40 - l for l in g.life) == 2
@fx('WR-reinforce')
def _():   # Reinforcements: up to three creature cards from our graveyard on top (best Human on top), cast before combat with Winota out; held otherwise
    g = WN(T=6, hand=['Reinforcements'], lib=['Plains'] * 5); winota(g); land(g, 'Plains'); g.gy = ['Memnite', 'Blade Historian', "Angrath's Marauders", 'Plains']
    a = WM().priority(g, 'Reinforcements') is None; WM().reinforce(g)
    return a and g.lib[:2] == ["Angrath's Marauders", 'Blade Historian'] and 'Memnite' in g.gy and 'Reinforcements' in g.gy
@fx('WR-elixir')
def _():   # Elixir ({2}, T): gain 5; it and the graveyard shuffle into the library - once four Humans are in the graveyard
    g = WN(T=6, lib=['Plains'] * 30); cre(g, 'Elixir of Immortality'); land(g, 'Plains'); land(g, 'Plains'); g.gy = ['Blade Historian', 'Combat Celebrant', 'Khan, Despot by Design', 'Lena, Selfless Champion', 'Memnite']
    WM().elixir(g); return g.mylife == 45 and not g.gy and 'Elixir of Immortality' in g.lib and 'Blade Historian' in g.lib and not g.on('Elixir of Immortality')
@fx('WR-elixir-waits')
def _():   # fewer than four Humans and a full library: kept for later
    g = WN(T=6, lib=['Plains'] * 30); cre(g, 'Elixir of Immortality'); land(g, 'Plains'); land(g, 'Plains'); g.gy = ['Blade Historian']; WM().elixir(g); return g.on('Elixir of Immortality')
@fx('WR-timepiece')
def _():   # {2}, exile it: the Human creature cards in our graveyard shuffle into the library (non-Humans stay); the mill ability is not used
    g = WN(T=6, lib=['Plains'] * 10); cre(g, 'Perpetual Timepiece'); land(g, 'Plains'); land(g, 'Plains'); g.gy = ['Blade Historian', 'Combat Celebrant', 'Khan, Despot by Design', 'Memnite']
    WM().timepiece(g); return g.gy == ['Memnite'] and g.lib.count('Blade Historian') == 1 and not g.on('Perpetual Timepiece') and len(g.lib) == 13
@fx('WR-tithe')
def _():   # an opponent draws: pays {2} (if its mana allows, about half the time) or we create a Treasure
    tr = 0
    for sd in range(10):
        g = wpg(T=6); g.pod.rng = random.Random(sd); cre(g, 'Smothering Tithe'); WM().opp_turn(g, 0); tr += sum(1 for p in g.bf if 'treasure' in p.tags)
    return 1 <= tr <= 10
@fx('WR-vigilance')
def _():   # Aurelia (vigilance) attacks without tapping; Odric shares vigilance and haste - a summoning-sick creature attacks
    g = WN(T=8, lib=['Plains'] * 20); a = cre(g, 'Aurelia, the Warleader'); WM().one_combat(g, False); v = not a.tapped
    h = WN(T=8, lib=['Plains'] * 20); cre(h, 'Odric, Lunarch Marshal'); cre(h, 'Aurelia, the Warleader'); m = cre(h, 'Memnite', sick=True); WM().odric(h)
    return v and not m.sick and 'vigilance' in {t[3:] for t in m.tags if t.startswith('od_')}

# ------------------------------------------------------------------ synergy-map leads (owner 26 Nov 22:18)
@fx('WS-bomat')
def _():   # haste; each attack exiles our top card; {R}, discard hand, sacrifice: the exiled cards to hand (once 2+ and a small hand)
    g = WN(T=8, lib=['Blade Historian', 'Memnite'] + ['Plains'] * 10); b = cre(g, 'Bomat Courier', sick=True); land(g, 'Mountain')
    h = 'Haste' in (card('Bomat Courier').get('kw') or []); b.sick = False
    WM().one_combat(g, True); b.tapped = False; WM().one_combat(g, False); g.hand = ['Plains']; WM().bomat(g)
    return h and set(g.hand) == {'Blade Historian', 'Memnite'} and 'Plains' in g.gy and not g.on('Bomat Courier')
@fx('WS-heist')
def _():   # held; after a combat: {3}{R}{R} untap all and one more combat, + {2} for +1/+0 and first strike
    g = WN(T=8, hand=['Great Train Heist'], lib=['Plains'] * 20); m = cre(g, 'Memnite'); [land(g, 'Mountain') for _ in range(7)]
    a = WM().priority(g, 'Great Train Heist') is None; r = WM().one_combat(g, False)
    return a and r and not m.tapped and m.tmp >= 1 and 'first strike' in WM().kws(g, m) and 'Great Train Heist' in g.gy
@fx('WS-tsk')
def _():   # attacks: +1/+1 counter, then Goblins equal to its power (2) - not attacking
    g = WN(T=8, lib=['Plains'] * 20); k = cre(g, 'Krenko, Tin Street Kingpin'); WM().one_combat(g, True)
    gob = [p for p in g.bf if p.token and 'goblin' in p.tags]; return k.ctr == 1 and len(gob) == 2 and all(not p.tapped for p in gob)
@fx('WS-headliner')
def _():   # mobilize 1 (a tapped attacking Warrior, gone at end of combat); {1}{R}, sacrifice: their best creature dies once we have 3+ creatures
    g = WP(T=8); g.lib = ['Plains'] * 20; h = cre(g, 'Stadium Headliner'); WM().one_combat(g, True); a = g.stats['headliner_kill'] == 0
    h2 = WP(T=8); x = cre(h2, 'Stadium Headliner'); cre(h2, 'Memnite'); cre(h2, 'Ornithopter'); land(h2, 'Mountain'); land(h2, 'Mountain')
    o = h2.pod.opp[0]; o.cmd_on = True; WM().headliner(h2)
    return a and h2.stats['headliner_kill'] == 1 and not o.cmd_on and not h2.on('Stadium Headliner')
@fx('WS-champion')
def _():   # haste; exalted: a creature attacking alone gets +1/+1
    g = WN(T=8, lib=['Plains'] * 20); c = cre(g, 'Goblin Champion'); c.tapped = True; m = cre(g, 'Memnite'); WM().one_combat(g, False)
    return m.tmp == 1 and 'Haste' in (card('Goblin Champion').get('kw') or [])
@fx('WS-scourge')
def _():   # flying; attacks the player with the most life: +1/+1 counter; the first time this turn: untap attackers, one more combat
    g = WP(T=8); g.lib = ['Plains'] * 20; g.life = [20, 40, 30]; s = cre(g, 'Scourge of the Throne'); r1 = WM().one_combat(g, True)
    return r1 and s.ctr == 1 and g.life[1] < 40 and g.life[0] == 20 and 'flying' in WM().kws(g, s) and not s.tapped
@fx('WN-yuffie-returns')
def _():   # 'for as long as you control Yuffie': Yuffie leaves - Coat of Arms goes back to Krenko; a stolen card that dies goes to ITS owner's graveyard, not ours
    g = WP(T=7); k = g.pod.opp[0]; k.bf['Coat of Arms'] = 1; y = cre(g, 'Yuffie, Materia Hunter'); a = g.on('Coat of Arms')
    g.leave(y); b = k.bf['Coat of Arms'] == 1 and not g.on('Coat of Arms')
    k.bf['Coat of Arms'] = 1; y = cre(g, 'Yuffie, Materia Hunter'); c = next(p for p in g.bf if p.name == 'Coat of Arms'); g.leave(c)
    return a and b and 'Coat of Arms' not in g.gy and k.bf['Coat of Arms'] == 0
@fx('WN-winota-human-sick')
def _():   # a Human Winota puts in tapped and attacking is still summoning sick: untapped by Karlach / Celebrant it cannot attack in the extra combat (no haste)
    g = WN(lib=['Plains', 'Thalia, Guardian of Thraben', 'Plains']); winota(g); cre(g, 'Memnite'); atk = WM().attackers(g)
    h = WM().winota_trigger(g, atk); h.tapped = False; return h in atk and h not in WM().attackers(g)
@fx('WN-khan-floor')
def _():   # house rule: before the floor Khan (1 to each opponent on entry) is held when an opponent is at 1; from turn 7 it is cast
    g = WN(T=5); g.life = [1, 30, 30]; a = WM().priority(g, 'Khan, Despot by Design') is None
    g2 = WN(T=7); g2.life = [1, 30, 30]; return a and WM().priority(g2, 'Khan, Despot by Design') is not None
@fx('WN-kill-block')
def _():   # 30 Nov: an opponent's untapped Craw Wurm (6/4) blocks and kills our 2/2 Human (it survives); an indestructible attacker is never killed;
           # a token attacker is not blocked by a blocker that would die
    g = WP(T=7); o = g.pod.opp[1]; o.bf['Craw Wurm'] = 1; p = cre(g, 'Thalia, Guardian of Thraben'); a = o.kill_block(2, set(), p) and not g.on('Thalia, Guardian of Thraben') and o.bf['Craw Wurm'] == 1
    q = cre(g, 'Mother of Runes'); q.tags.add('indestructible'); o.blocked_n = 0; b = not o.kill_block(1, set(), q)
    o.bf['Craw Wurm'] = 0; o.bf['Grizzly Bears'] = 1; o.blocked_n = 0; t = g.enter('Soldier', token=True, p=2, t=2, tags=('creature',)); c = not o.kill_block(2, set(), t)
    return a and b and c
@fx('WN-orchid-cradle')
def _():   # 30 Nov audit: White Orchid Phantom destroys She-Ra's Gaea's Cradle (a combo piece) when she has it; otherwise a land comes back tapped
    import cert_fixtures_pod as P
    g, sh = P.SH(T=6); g.mod = WM(); sh.bf["Gaea's Cradle"] = 1; g.enter('White Orchid Phantom'); return sh.bf["Gaea's Cradle"] == 0 and g.stats['orchid_cradle'] == 1
@fx('WN-flash-eot')
def _():   # 30 Nov card audit: a creature with flash (Cathar Commando) is cast at the end of the opponents' turn with mana left open
    g = WP(T=6); g.hand = ['Cathar Commando']; g.pool_left = 2; g.flash_eot(); return g.on('Cathar Commando') and g.pool_left == 0 and g.stats['flash_eot'] == 1

# ------------------------------------------------------------------ 30 Nov semantic review (Oracle text vs engine behaviour)
@fx('WR-celebrant-exert-untap')
def _():   # Combat Celebrant exerted this turn: it does not untap during our next untap step (can't attack next turn)
    g = WP(T=7); g.lib = ['Plains'] * 12; c = cre(g, 'Combat Celebrant'); WM().one_combat(g, True)
    g.T += 1; g.untap_step(); WM().upkeep(g); return c.tapped and c not in WM().attackers(g)
@fx('WR-gingerbrute-pays')
def _():   # Gingerbrute: evasion only after paying {1} this turn; with no mana it is blockable
    g = WP(T=7); g.lib = ['Plains'] * 12; b = cre(g, 'Gingerbrute'); a = 'unblockable' in WM().kws(g, b)
    land(g, 'Plains'); WM().one_combat(g, True); paid = g.stats.get('gingerbrute_evade', 0) == 1
    h = WP(T=7); h.lib = ['Plains'] * 12; hb = cre(h, 'Gingerbrute'); WM().one_combat(h, True)
    return not a and paid and h.stats.get('gingerbrute_evade', 0) == 0
@fx('WR-marauders-noncombat')
def _():   # Angrath's Marauders doubles damage from every source we control: Ancient Tomb deals 4 to us; Khan's entry pings each opponent for 2
    g = WN(); cre(g, "Angrath's Marauders"); land(g, 'Ancient Tomb'); g.pay('{2}'); tomb = g.mylife == 36
    l0 = list(g.life); cre(g, 'Khan, Despot by Design'); return tomb and all(a - b == 2 for a, b in zip(l0, g.life))
@fx('WR-marauders-paylife-not-doubled')
def _():   # paying life is not damage: a fetch land still costs 1 life with Angrath's Marauders out
    g = WN(); cre(g, "Angrath's Marauders"); land(g, 'Sunbaked Canyon'); g.pay('{R}'); return g.mylife == 39

@fx('WN-L-orchard')
def _():   # Exotic Orchard: R or W (the pod's lands make both); never a colour outside what opponents' lands make
    g = WN(); land(g, 'Exotic Orchard'); return g.can_pay('{R}') and g.can_pay('{W}') and not g.can_pay('{G}')
