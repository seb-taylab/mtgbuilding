"""Certification fixtures: the infinite-combo model (combo.py) and the Wakanda combo pieces.
Expected outcomes are written from the Oracle text and the owner's rules (3+ card infinites allowed, kill only once the turn-6 rule allows it)."""
import random
import core, combo
from core import card
from cert_fixtures import fx, W, M, land, perm, tchalla, PG

def lands(g, n, name='Wastes'):
    for _ in range(n): land(g, name)
def kci_board(T=8, seat=4, doubler='Roaming Throne', ballista='hand', blinker='Eldrazi Displacer', mana=3):
    g = W(T=T); g.seat = seat; tchalla(g); perm(g, blinker); perm(g, 'Krark-Clan Ironworks')
    if doubler: perm(g, doubler)
    lands(g, mana)
    if ballista == 'hand': g.hand.append('Walking Ballista')
    elif ballista == 'bf': g.enter('Walking Ballista', ctr=1)              # it has a counter (an X = 0 Ballista dies at once)
    return g
def table_dead(g): return all(l <= 0 for l in g.life)

# ------------------------------------------------------------------ lines
@fx('CB-kci-live-kills')
def _():   # T'Challa + Displacer + Ironworks + a doubler, 3 mana, Ballista in hand, turn 8: infinite mana -> Ballista kills every opponent
    g = kci_board(); r = combo.go(g); return r and table_dead(g) and g.stats['combo_kill_tchalla_kci'] == 1 and g.on('Walking Ballista')
@fx('CB-kci-needs-doubler')
def _():   # one Vibranium per blink = 2 mana from Ironworks, the blink costs 3: not infinite
    g = kci_board(doubler=None); return not combo.go(g) and not table_dead(g)
@fx('CB-kci-procession-doubler')
def _():   # Anointed Procession: two Vibranium per blink = 4 mana: infinite
    g = kci_board(doubler='Anointed Procession'); return combo.go(g) and table_dead(g)
@fx('CB-kci-emiel-blinker')
def _():   # Emiel's {3} blink works the same as Displacer's
    g = kci_board(blinker='Emiel the Blessed'); return combo.go(g) and table_dead(g)
@fx('CB-waits-before-floor')
def _():   # turn 5: every piece live but no elimination allowed - the pilot waits (nothing dies, the wait is recorded)
    g = kci_board(T=5); return not combo.go(g) and not any(l <= 0 for l in g.life) and g.stats['combo_waiting'] == 1
@fx('CB-seat-turn6')
def _():   # turn 6: the last seat may kill, an earlier seat waits (owner's turn-6 rule)
    a = kci_board(T=6, seat=4); b = kci_board(T=6, seat=2); return combo.go(a) and table_dead(a) and not combo.go(b) and not table_dead(b)
@fx('CB-no-outlet')
def _():   # infinite mana but no Walking Ballista anywhere reachable: no kill
    g = kci_board(ballista=None); return not combo.go(g) and not table_dead(g) and g.stats['combo_assembled_no_outlet'] == 1
@fx('CB-ballista-on-battlefield')
def _():   # Ballista already out: its ability can't be countered - kill
    g = kci_board(ballista='bf'); return combo.go(g) and table_dead(g)
@fx('CB-start-mana')
def _():   # the first blink needs 3 mana; 2 lands only: not yet. Untapped Vibranium pays an activated ability: then it goes
    g = kci_board(mana=2)
    a = combo.go(g)
    p = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib', 'indestructible')); p.tapped = False
    return not a and combo.go(g) and table_dead(g)
@fx('CB-battlesphere-line')
def _():   # Myr Battlesphere + Emiel + Ashnod's Altar (no commander): 4 Myr = 8 mana per 3-mana blink
    g = W(T=8); g.seat = 4; perm(g, 'Myr Battlesphere'); perm(g, 'Emiel the Blessed'); perm(g, "Ashnod's Altar"); lands(g, 3); g.hand.append('Walking Ballista')
    return combo.go(g) and table_dead(g) and g.stats['combo_kill_battlesphere'] == 1
@fx('CB-battlesphere-no-outlet-sac')
def _():   # Battlesphere + blinker without a sacrifice outlet: the Myr are not mana - no loop
    g = W(T=8); g.seat = 4; perm(g, 'Myr Battlesphere'); perm(g, 'Emiel the Blessed'); lands(g, 3); g.hand.append('Walking Ballista'); return not combo.go(g)
@fx('CB-spawn-lines')
def _():   # Kozilek's Predator + Displacer + Ashnod's Altar (2 Spawn x 2 mana) or + Procession (4 Spawn x 1): infinite; alone: 2 mana per 3 - no
    a = W(T=8); a.seat = 4; perm(a, "Kozilek's Predator"); perm(a, 'Eldrazi Displacer'); perm(a, "Ashnod's Altar"); lands(a, 3); a.hand.append('Walking Ballista')
    b = W(T=8); b.seat = 4; perm(b, "Kozilek's Predator"); perm(b, 'Eldrazi Displacer'); perm(b, 'Anointed Procession'); lands(b, 3); b.hand.append('Walking Ballista')
    c = W(T=8); c.seat = 4; perm(c, "Kozilek's Predator"); perm(c, 'Eldrazi Displacer'); lands(c, 3); c.hand.append('Walking Ballista')
    return combo.go(a) and combo.go(b) and not combo.go(c)
@fx('CB-no-two-card-line')
def _():   # every modelled line needs at least 3 cards (the commander counts as one) - the owner's 2-card ban
    return all(len(slots) >= 3 for _, slots in combo.LINES)

# ------------------------------------------------------------------ the table's interaction
def kci_pod(hands, T=8, extra=()):
    g = PG(T=T, arch=True, hands=hands); g.seat = 4; tchalla(g); perm(g, 'Eldrazi Displacer'); perm(g, 'Krark-Clan Ironworks'); perm(g, 'Roaming Throne'); lands(g, 3)
    for e in extra: perm(g, e)
    g.hand.append('Walking Ballista'); return g
@fx('CB-respond-breaks')
def _():   # instant removal in response to the first blink kills the single blinker: the loop stops, nobody dies (arch: they always watch; some seeds tap out)
    hit = 0
    for sd in range(12):
        g = kci_pod([[], [], ['Swords to Plowshares']]); g.pod.rng = random.Random(sd); g.rng = random.Random(sd)
        r = combo.go(g)
        if not r and (not g.on('Eldrazi Displacer') or not g.on(g.cmd)) and not table_dead(g): hit += 1
        elif not (r and table_dead(g)): return False
    return hit >= 1
@fx('CB-lock-stops-response')
def _():   # Grand Abolisher: opponents can't cast spells on our turn - no response, the line kills
    g = kci_pod([[], [], ['Swords to Plowshares']], extra=('Grand Abolisher',)); return combo.go(g) and table_dead(g)
@fx('CB-respond-doubled-slot')
def _():   # two blinkers out: removal on one does not break the loop (the table can only stop single-copy pieces) - Swords goes at T'Challa instead
    g = kci_pod([[], [], []], extra=('Emiel the Blessed',)); single = [p.name for p in g.bf if p.name in ('Eldrazi Displacer', 'Emiel the Blessed')]
    return combo.target(g, 'creature') is not None and combo.target(g, 'creature').name == g.cmd and len(single) == 2
@fx('CB-outlet-countered')
def _():   # Ballista cast from hand can meet a held counterspell (a non-key spell is countered only through force=True)
    cnt = 0; plain = 0
    for sd in range(20):
        g = PG(T=8, arch=True, hands=[[], [], ['Counterspell']]); g.pod.rng = random.Random(sd)
        cnt += bool(g.pod.counters('Walking Ballista', force=True))
        g2 = PG(T=8, arch=True, hands=[[], [], ['Counterspell']]); g2.pod.rng = random.Random(sd); plain += bool(g2.pod.counters('Walking Ballista'))
    return cnt >= 1 and plain == 0
@fx('CB-target-noncreature-piece')
def _():   # one card short (no blinker yet) with Ballista in hand: the table's artifact answer goes at the single Ironworks
    g = PG(T=8, arch=True); g.seat = 4; tchalla(g); k = perm(g, 'Krark-Clan Ironworks'); perm(g, 'Roaming Throne'); g.hand.append('Walking Ballista'); g.lib = ['Eldrazi Displacer']
    t = g.pod.best_noncreature(); return t is not None and t.name == 'Krark-Clan Ironworks'
@fx('CB-target-creature-piece')
def _():   # live but waiting (turn 5): targeted creature removal goes at a creature piece, not only at T'Challa
    g = PG(T=5, arch=True); g.seat = 4; tchalla(g); perm(g, 'Eldrazi Displacer'); perm(g, 'Krark-Clan Ironworks'); perm(g, 'Anointed Procession'); lands(g, 3); g.hand.append('Walking Ballista')
    t = combo.target(g, 'creature'); return t is not None and t.name in ('Eldrazi Displacer', g.cmd)
@fx('CB-no-target-when-far')
def _():   # two cards short: no special targeting
    g = PG(T=8, arch=True); tchalla(g); perm(g, 'Krark-Clan Ironworks'); g.lib = ['Eldrazi Displacer', 'Roaming Throne', 'Walking Ballista']
    return combo.target(g, 'noncreature') is None and combo.target(g, 'creature') is None
@fx('CB-edict-spares-piece')
def _():   # an edict: we sacrifice a plain token before a combo creature
    g = PG(T=8, arch=True); tchalla(g); perm(g, 'Eldrazi Displacer'); g.make((1, 1, ('Soldier',))); g.pod.edict(1)
    return g.on('Eldrazi Displacer') and g.on(g.cmd) and not any(p.token and 'Soldier' in p.tags for p in g.bf)

# ------------------------------------------------------------------ pilot
@fx('CB-tutor-missing-creature')
def _():   # a creature tutor fetches the missing blinker of a line that is one short
    g = W(T=6); tchalla(g); perm(g, 'Krark-Clan Ironworks'); perm(g, 'Roaming Throne'); g.hand.append('Walking Ballista')
    g.lib = ['Stoneforge Mystic', 'Eldrazi Displacer', 'Puresteel Paladin']; return M().cre_pick(g) == 'Eldrazi Displacer'
@fx('CB-tutor-outlet')
def _():   # line assembled but no Ballista: a tutor to hand takes the Ballista
    g = W(T=6); tchalla(g); perm(g, 'Krark-Clan Ironworks'); perm(g, 'Roaming Throne'); perm(g, 'Eldrazi Displacer')
    g.lib = ['Stoneforge Mystic', 'Walking Ballista']; return M().cre_pick(g) == 'Walking Ballista' and M().cre_pick(g, 2) != 'Walking Ballista'
@fx('CB-priority-piece')
def _():   # a piece that brings a line to one short is cast first (88); the Ballista is held for the kill
    g = W(T=6, hand=['Roaming Throne', 'Walking Ballista']); tchalla(g); perm(g, 'Krark-Clan Ironworks'); g.lib = ['Eldrazi Displacer']
    return M().priority(g, 'Roaming Throne') == 88 and M().priority(g, 'Walking Ballista') is None
@fx('CB-kill-in-game')
def _():   # end to end: a game where the line is on the table at turn 8 ends that turn with the table dead
    g = kci_board(T=7); g.lib = ['Wastes'] * 30; g.maxT = 8
    t = g.run(); return t == 8 and g.stats['combo_kill'] == 1

# ------------------------------------------------------------------ the pieces' other clauses
@fx('CP-throne-tchalla-etb')
def _():   # Roaming Throne (Human): T'Challa's ETB triggers twice - two Vibranium
    g = W(); perm(g, 'Roaming Throne'); tchalla(g); return sum(1 for p in g.bf if 'vib' in p.tags) == 2
@fx('CP-throne-counters')
def _():   # T'Challa's cast trigger (artifact mv>=4) twice: four +1/+1 counters
    g = W(T=8); perm(g, 'Roaming Throne'); t = tchalla(g); lands(g, 8, 'Wastes'); g.hand = ['Myr Battlesphere']; M().main(g)
    return g.on('Myr Battlesphere') and t.ctr == 4
@fx('CP-throne-not-self')
def _():   # only another creature of the type: Throne's own abilities are not doubled; a non-Human's trigger is not doubled
    g = W(); perm(g, 'Roaming Throne'); return M().throne(g, 'Roaming Throne') == 1 and M().throne(g, 'Stoneforge Mystic') == 1 and M().throne(g, 'Puresteel Paladin') == 2
@fx('CP-procession-vib')
def _():   # Anointed Procession: T'Challa makes two Vibranium
    g = W(); perm(g, 'Anointed Procession'); tchalla(g); return sum(1 for p in g.bf if 'vib' in p.tags) == 2
@fx('CP-procession-make')
def _():   # any token effect doubles (a Treasure -> two)
    g = W(); perm(g, 'Anointed Procession'); g.make('treasure', 1); return sum(1 for p in g.bf if 'treasure' in p.tags) == 2
@fx('CP-battlesphere-etb')
def _():   # four 1/1 Myr artifact creatures (eight with Procession)
    a = W(); perm(a, 'Myr Battlesphere'); b = W(); perm(b, 'Anointed Procession'); perm(b, 'Myr Battlesphere')
    my = lambda g: [p for p in g.bf if 'myr' in p.tags]
    return len(my(a)) == 4 and all('artifact' in p.tags and p.p == 1 for p in my(a)) and len(my(b)) == 8 and M().n_art(a) >= 5
@fx('CP-battlesphere-attack')
def _():   # attacking: tap the untapped Myr (4): +4/+0 and 4 damage to the defending player
    g = W(T=8); g.seat = 4; bs = perm(g, 'Myr Battlesphere'); M().attack_triggers(g, [bs], bs)
    return sum(40 - l for l in g.life) == 4 and bs.tmp == 4 and all(p.tapped for p in g.bf if 'myr' in p.tags)
@fx('CP-predator-etb')
def _():   # two 0/1 Eldrazi Spawn
    g = W(); perm(g, "Kozilek's Predator"); s = [p for p in g.bf if 'spawn' in p.tags]; return len(s) == 2 and all(p.p == 0 and p.t == 1 for p in s)
@fx('CP-emiel-counter')
def _():   # another creature enters (T'Challa): pay {G/W}, +1/+1 counter
    g = W(); perm(g, 'Emiel the Blessed'); land(g, 'Forest'); t = tchalla(g); return t.ctr == 1 and all(p.tapped for p in g.bf if p.name == 'Forest')
@fx('CP-emiel-no-mana')
def _():   # no {G}/{W} spare: no counter
    g = W(); perm(g, 'Emiel the Blessed'); t = tchalla(g); return t.ctr == 0
@fx('CP-ballista-held')
def _():   # Ballista is never cast for a small X: kept as the combo's outlet
    g = W(T=8); lands(g, 8, 'Wastes'); g.hand = ['Walking Ballista']; M().main(g); return 'Walking Ballista' in g.hand

# ------------------------------------------------------------------ fair value pieces from the owner's notes (26 Nov)
@fx('CP-kutzil-lock')
def _():   # opponents can't cast spells during our turn: the same lock as Grand Abolisher (no responses, no counterspells)
    g = PG(T=8, hands=[[], [], ['Counterspell']]); a = g.pod.our_lock(); perm(g, 'Kutzil, Malamet Exemplar'); return not a and g.pod.our_lock()
@fx('CP-kutzil-draw')
def _():   # power above base power connects: draw once per damage step; a creature at its base power: no draw
    g = W(T=8); perm(g, 'Kutzil, Malamet Exemplar'); t = tchalla(g); t.ctr = 2; g.kz_n = 1; n = len(g.hand)
    M().damage_triggers(g, t); M().damage_triggers(g, t); a = len(g.hand) - n
    b = perm(g, 'Stoneforge Mystic'); g.kz_n = 2; n = len(g.hand); M().damage_triggers(g, b)
    return a == 1 and len(g.hand) == n
@fx('CP-ozolith-keep-move')
def _():   # T'Challa (4 counters) leaves: the counters go onto The Ozolith; at our next beginning of combat they move onto T'Challa again
    g = W(T=8); g.seat = 4; perm(g, 'The Ozolith'); t = tchalla(g); t.ctr = 4; g.leave(t); k = g.ozo
    t2 = tchalla(g, sick=False); g.lib = ['Wastes'] * 10; M().combat(g); return k == 4 and t2.ctr >= 4 and g.ozo == 0
@fx('CP-ozolith-gone')
def _():   # no Ozolith: counters are lost; the Ozolith leaving loses what it held
    g = W(); t = tchalla(g); t.ctr = 3; g.leave(t); a = getattr(g, 'ozo', 0) == 0
    o = perm(g, 'The Ozolith'); t = tchalla(g); t.ctr = 2; g.leave(t); g.leave(o); return a and g.ozo == 0
@fx('CP-statuary-improvise')
def _():   # improvise: untapped Vibranium pays the generic part of a nonartifact spell, never a coloured pip
    g = W()
    for _ in range(3): p = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib', 'indestructible')); p.tapped = False
    a = M().can(g, '{3}', art=False); perm(g, 'Inspiring Statuary'); return not a and M().can(g, '{3}', art=False) and not M().can(g, '{G}{2}', art=False)
@fx('CP-amulet-vib')
def _():   # a Vibranium enters tapped: Amulet untaps it
    g = W(); perm(g, 'Amulet of Vigor'); tchalla(g); return all(not p.tapped for p in g.bf if 'vib' in p.tags) and any('vib' in p.tags for p in g.bf)
@fx('CP-amulet-land')
def _():   # a land that enters tapped (Sunpetal Grove with no Forest/Plains) untaps
    g = W(hand=['Sunpetal Grove']); perm(g, 'Amulet of Vigor'); M().land_drops(g); return not next(p for p in g.bf if p.name == 'Sunpetal Grove').tapped
@fx('CP-colossus-shuffle')
def _():   # would go to a graveyard: shuffled into the library instead; exile works normally; trample + indestructible
    g = W(); g.lib = ['Wastes'] * 5; c = perm(g, 'Darksteel Colossus'); k = M().kws(g, c); g.leave(c)
    a = 'Darksteel Colossus' in g.lib and 'Darksteel Colossus' not in g.gy
    c2 = perm(g, 'Darksteel Colossus'); g.leave(c2, to='exile'); return a and {'trample', 'indestructible'} <= k and g.lib.count('Darksteel Colossus') == 1

# ------------------------------------------------------------------ Unwinding Clock, fair blinks, Akroma's Vengeance (owner 26 Nov 18:15)
def vibs(g, n, tapped=True):
    for _ in range(n): p = g.enter('Vibranium', token=True, sick=False, tags=('artifact', 'src', 'vib', 'indestructible')); p.tapped = tapped
@fx('CP-clock-untap')
def _():   # each other player's untap step: all our artifacts untap (Vibranium and rocks), lands stay tapped
    g = PG(T=6); perm(g, 'Unwinding Clock'); vibs(g, 3); r = perm(g, 'Sol Ring'); r.tapped = True; l = land(g, 'Forest', tapped=True); g.pool_left = 0
    M().opp_turn(g, 1); return all(not p.tapped for p in g.bf if 'vib' in p.tags) and not r.tapped and l.tapped and g.pool_left == 2
@fx('CP-clock-none')
def _():   # no Clock: nothing untaps on their turns
    g = PG(T=6); vibs(g, 3); M().opp_turn(g, 1); return all(p.tapped for p in g.bf if 'vib' in p.tags)
@fx('CP-blink-stoneforge')
def _():   # instant-speed blink (Vibranium pays the ability) of Stoneforge Mystic: its ETB finds another Equipment
    g = PG(T=6); perm(g, 'Emiel the Blessed'); perm(g, 'Stoneforge Mystic'); vibs(g, 3, tapped=False); g.lib = ['Swiftfoot Boots', 'Wastes']; n = len(g.hand)
    M().blinks(g); return 'Swiftfoot Boots' in g.hand and g.stats['blink_Stoneforge Mystic'] == 1
@fx('CP-blink-never-carrier')
def _():   # the pilot never blinks the carrier (it would drop its Equipment and counters)
    g = PG(T=6); perm(g, 'Eldrazi Displacer'); t = tchalla(g); e = perm(g, 'Swiftfoot Boots'); M().attach(g, e, t); t.ctr = 4; vibs(g, 6, tapped=False)
    M().blinks(g); return t in g.bf and t.ctr == 4 and g.stats["blink_T'Challa, the Black Panther"] == 0
@fx('CP-blink-tchalla-never')
def _():   # T'Challa is always the carrier while he is out, so he is never blinked outside a combo line (counters and Equipment would be lost)
    g = PG(T=6); perm(g, 'Emiel the Blessed'); t = tchalla(g); vibs(g, 3, tapped=False); M().blinks(g); return t in g.bf and g.stats["blink_T'Challa, the Black Panther"] == 0
@fx('CP-displacer-token')
def _():   # Displacer can target any creature: a Goblin token of Krenko's blinked is exiled for good (a token stops existing off the battlefield)
    g = PG(T=6); perm(g, 'Eldrazi Displacer'); vibs(g, 3, tapped=False); o = g.pod.opp[0]; o.tok = 5; M().blinks(g); return o.tok == 4 and g.stats['blink_token'] == 1
@fx('CP-emiel-no-token')
def _():   # Emiel blinks only creatures we control: no Goblin token
    g = PG(T=6); perm(g, 'Emiel the Blessed'); vibs(g, 3, tapped=False); o = g.pod.opp[0]; o.tok = 5; M().blinks(g); return o.tok == 5
@fx('CP-vengeance-wipes-all')
def _():   # destroy all artifacts, creatures and enchantments: ours (Vibranium survives - indestructible; T'Challa to the command zone) and theirs
    g = PG(T=7); t = tchalla(g); perm(g, 'Swiftfoot Boots'); perm(g, 'Sylvan Library'); o = g.pod.opp[0]; o.tok = 6
    M().resolve(g, "Akroma's Vengeance")
    return not g.on(g.cmd) and g.cmd_zone and not g.on('Swiftfoot Boots') and not g.on('Sylvan Library') and any('vib' in p.tags for p in g.bf) and o.tok == 0
@fx('CP-vengeance-pilot')
def _():   # cast only when we have little to lose and the table a lot; otherwise cycled ({3}: draw) at the end of our turn
    g = PG(T=7); o = g.pod.opp[0]; o.tok = 9; a = M().vengeance_ok(g)
    h = PG(T=7); tchalla(h); perm(h, 'Swiftfoot Boots'); perm(h, 'Genji Glove'); h.pod.opp[0].tok = 9; b = M().vengeance_ok(h)
    c = W(T=6, hand=["Akroma's Vengeance"]); lands(c, 3, 'Forest'); c.lib = ['Wastes'] * 3; M().cycle(c)
    return a and not b and "Akroma's Vengeance" in c.gy and len(c.hand) == 1

# ------------------------------------------------------------------ wider synergy search (owner 26 Nov 18:38): protecting / rebuilding / pushing T'Challa
def eqon(g, n, car): e = perm(g, n); M().attach(g, e, car); return e
@fx('SY-bastion')
def _():   # commander creatures get +2/+2 and indestructible; other creatures don't
    g = W(); t = tchalla(g); a = M().power(g, t); b = perm(g, 'Birds of Paradise'); perm(g, 'Bastion Protector')
    return M().power(g, t) == a + 2 and 'indestructible' in M().kws(g, t) and 'indestructible' not in M().kws(g, b)
@fx('SY-helm')
def _():   # +2/+2; hexproof only while the wearer is legendary; equip {1}
    g = W(); t = tchalla(g); e = eqon(g, "Champion's Helm", t); b = perm(g, 'Birds of Paradise'); e2 = eqon(g, "Champion's Helm", b)
    from sim_wakanda import eqinfo
    return M().power(g, t) == t.p + 2 and 'hexproof' in M().kws(g, t) and 'hexproof' not in M().kws(g, b) and eqinfo("Champion's Helm")['cost'] == 1
@fx('SY-coat')
def _():   # enters: attaches to a legendary creature (T'Challa) - not to a non-legendary carrier; equipped has indestructible; the Coat itself survives an artifact wipe
    g = W(); t = tchalla(g); M().resolve(g, 'Mithril Coat'); c = next(p for p in g.bf if p.name == 'Mithril Coat')
    h = W(); b = perm(h, 'Stonehewer Giant'); M().resolve(h, 'Mithril Coat'); c2 = next(p for p in h.bf if p.name == 'Mithril Coat')
    p = PG(T=6); tchalla(p); perm(p, 'Mithril Coat'); p.pod.art_wipe()
    from sim_wakanda import eqinfo
    return g.att.get(c) is t and 'indestructible' in M().kws(g, t) and h.att.get(c2) is not b and p.on('Mithril Coat') and eqinfo('Mithril Coat')['cost'] == 3
@fx('SY-plate')
def _():   # equipped creature indestructible: a destroy effect misses; exile still works; the Plate survives an artifact wipe
    g = PG(T=6); t = tchalla(g); eqon(g, 'Darksteel Plate', t); g.pod.kill_creature(2, 'Withering Torment', {'how': 'destroy'}, 'B'); a = g.on(g.cmd)
    g.pod.kill_creature(2, 'Swords to Plowshares', {'how': 'exile'}, 'W'); b = not g.on(g.cmd)
    h = PG(T=6); perm(h, 'Darksteel Plate'); h.pod.art_wipe(); return a and b and h.on('Darksteel Plate')
@fx('SY-shalai')
def _():   # other creatures we control have hexproof (T'Challa), Shalai itself does not; {4}{G}{G}: +1/+1 counter on each creature
    g = W(); t = tchalla(g); s = perm(g, 'Shalai, Voice of Plenty'); a = 'hexproof' in M().kws(g, t) and 'hexproof' not in M().kws(g, s) and 'flying' in M().kws(g, s)
    lands(g, 4); land(g, 'Forest'); land(g, 'Forest'); M().abilities(g); return a and t.ctr == 1 and s.ctr == 1
@fx('SY-sigarda')
def _():   # Humans we control have hexproof (T'Challa is a Human; Birds is not); {2}, exile a graveyard card: a 1/1 Human Soldier
    g = W(); t = tchalla(g); b = perm(g, 'Birds of Paradise'); perm(g, "Sigarda, Heron's Grace"); a = 'hexproof' in M().kws(g, t) and 'hexproof' not in M().kws(g, b)
    g.gy = ['Forest', 'Plains']; lands(g, 4); n = sum(1 for p in g.bf if p.token); M().abilities(g)
    return a and sum(1 for p in g.bf if p.token) == n + 2 and not g.gy
@fx('SY-hexproof-stops-target')
def _():   # hexproof from Shalai stops targeted removal on T'Challa; an edict still makes us sacrifice (we give up Shalai, the lesser creature)
    g = PG(T=6); t = tchalla(g); perm(g, 'Shalai, Voice of Plenty'); g.pod.kill_creature(2, 'Swords to Plowshares', {'how': 'exile'}, 'W'); a = g.on(g.cmd)
    g.pod.edict(1); return a and g.on(g.cmd) and not g.on('Shalai, Voice of Plenty')
@fx('SY-spirit')
def _():   # sacrifice it: our creatures gain indestructible - a destroy wipe kills nothing else
    g = PG(T=6); t = tchalla(g); b = perm(g, 'Birds of Paradise'); perm(g, 'Selfless Spirit'); g.pod.wipe('destroy')
    return g.on(g.cmd) and g.on('Birds of Paradise') and not g.on('Selfless Spirit') and 'flying' in M().kws(g, perm(g, 'Selfless Spirit'))
@fx('SY-sword-protection')
def _():   # the Swords give protection from their two colours: Feast and Famine stops black removal, War and Peace white, Light and Shadow white + black
    g = PG(T=6); t = tchalla(g); eqon(g, 'Sword of Feast and Famine', t); a = g.pod.shielded(t, 'B') and not g.pod.shielded(t, 'W')
    h = PG(T=6); u = tchalla(h); eqon(h, 'Sword of War and Peace', u); b = h.pod.shielded(u, 'W') and h.pod.shielded(u, 'R') and not h.pod.shielded(u, 'B')
    k = PG(T=6); v = tchalla(k); eqon(k, 'Sword of Light and Shadow', v); c = k.pod.shielded(v, 'W') and k.pod.shielded(v, 'B')
    return a and b and c and M().power(g, t) == t.p + 2
@fx('SY-feast-trigger')
def _():   # combat damage: that player discards (their held answer first) and we untap all lands
    g = PG(T=8, hands=[[], [], ['Counterspell', 'Swords to Plowshares']]); t = tchalla(g); eqon(g, 'Sword of Feast and Famine', t); l = land(g, 'Forest', tapped=True)
    g.hit_k = 2; M().damage_triggers(g, t); return len(g.pod.hand[2]) == 1 and not l.tapped
@fx('SY-light-shadow-trigger')
def _():   # combat damage: gain 3 and the best creature card from the graveyard to hand
    g = W(T=8); t = tchalla(g); eqon(g, 'Sword of Light and Shadow', t); g.gy = ['Forest', 'Stoneforge Mystic']; g.hit_k = 0; M().damage_triggers(g, t)
    return g.mylife == 43 and 'Stoneforge Mystic' in g.hand and g.gy == ['Forest']
@fx('SY-war-peace-trigger')
def _():   # combat damage: damage equal to the cards in that player's hand; we gain 1 per card in ours
    g = PG(T=8, hands=[[], ['Innocent Blood', 'Toxic Deluge'], []]); t = tchalla(g); eqon(g, 'Sword of War and Peace', t); g.hand = ['Forest'] * 3; g.hit_k = 1
    o = len(g.pod.opp[1].hand) if g.pod.opp else 0; M().damage_triggers(g, t); return g.life[1] == 40 - 2 - o and g.mylife == 43
@fx('SY-beacon')
def _():   # T'Challa in the command zone with tax 4: sacrifice Command Beacon - cast from hand for {1}{G}{W}... no tax, and the next tax stays where it was
    g = W(T=6); g.cmd_zone = True; g.tax = 4; land(g, 'Command Beacon'); lands(g, 2, 'Forest'); land(g, 'Plains'); land(g, 'Plains')
    M().main(g); return g.on(g.cmd) and g.tax == 2 and not g.on('Command Beacon') and g.stats['beacon_cast'] == 1
@fx('SY-beacon-taps-for-C')
def _():   # it is also a colourless land
    g = W(); land(g, 'Command Beacon'); return g.can_pay('{1}') and g.avail() == 1
@fx('SY-maul')
def _():   # enters: attaches to our creature; +2/+2 and flying; equip {2}{W}{W} (4)
    g = W(); t = tchalla(g); M().resolve(g, 'Maul of the Skyclaves'); m = next(p for p in g.bf if p.name == 'Maul of the Skyclaves')
    from sim_wakanda import eqinfo
    return g.att.get(m) is t and 'flying' in M().kws(g, t) and M().power(g, t) == t.p + 2 and eqinfo('Maul of the Skyclaves')['cost'] == 4
@fx('SY-wkabi')
def _():   # attacking with our commander while we control an artifact of mana value 4+: a 4/4 trampling Rhino; no big artifact: nothing
    g = W(T=8); t = tchalla(g); perm(g, "W'Kabi, Shield of the Nation"); perm(g, 'Sol Ring'); g.lib = ['Wastes'] * 5; M().one_combat(g, t, True); a = sum(1 for p in g.bf if 'Rhino' in p.tags)
    h = W(T=8); u = tchalla(h); perm(h, "W'Kabi, Shield of the Nation"); perm(h, 'Myr Battlesphere'); h.lib = ['Wastes'] * 5; M().one_combat(h, u, True)
    r = [p for p in h.bf if 'Rhino' in p.tags]; return a == 0 and len(r) == 1 and r[0].p == 4 and 'trample' in M().kws(h, r[0])
@fx('SY-apprentice')
def _():   # {W}, {T}, return it to hand: an Equipment to hand
    g = W(T=6); a = perm(g, 'Steelshaper Apprentice', sick=False); land(g, 'Plains'); g.lib = ['Wastes', 'Swiftfoot Boots']
    M().abilities(g); return 'Swiftfoot Boots' in g.hand and 'Steelshaper Apprentice' in g.hand and not g.on('Steelshaper Apprentice')
