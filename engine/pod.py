"""Card-based opponent interaction for Seb's pod (Forge B3 lists: Krenko, Mob Boss / Sephiroth, Fabled SOLDIER / Y'shtola, Night's Blessed).
Replaces the old scheduled removal (one commander answer, one wipe, one engine answer at random turns) for decks that set POD_READY.
Each opponent shuffles a 99-card library holding their real interaction cards, draws 7 + 1 a turn, and spends at most one interaction
card a round (engines like Goblin Trashmaster or Grave Pact keep working once out). Every effect is resolved against our protection
with its own rules:
  targeted destroy  - hexproof / shroud / protection from its colour / indestructible / phasing / a counterspell stop it
  targeted exile, -X/-X - indestructible does NOT help
  edicts            - only a counterspell (on the spell) helps; we sacrifice our least valuable creature
  wipes             - destroy: indestructible survives; -X/-X (Toxic Deluge, Meathook): everything dies; phasing saves
  artifact removal  - Vandalblast (one / overload: all ours), Cleansing Nova (all artifacts and enchantments), Abrade, Trashmaster,
                      Vindicate / Void Rend / Stroke / Anguished Unmaking on Cosmic Cube, Super State or the best Equipment
  counterspells     - Y'shtola counters our key spells unless they can't be countered (Chimil, Veil of Summer)
Politics: when the table focuses us (mode arch) every answer comes at us; otherwise an answer is pointed at us with chance FOCUS_POD
(and only once we are the biggest threat). Instants are held for our attack; sorceries and creatures come on their turns.
POD=0 restores the old model."""
import os, re, random
from core import pips as core_pips
GIFT_TOKEN = re.compile(r"(Its|That creature's|That permanent's) controller creates a \d+/\d+ [A-Za-z ]+ creature token")
ANSWER_COMBO = os.environ.get('ANSWER_COMBO', '1') == '1'   # 30 Nov: our window against an activation combo (0 = old: no window)
from core import card
def threats_is_cre(c):
    import threats; return threats.is_cre(c)
FOCUS_POD = float(os.environ.get('FOCUSPOD', '0.4'))
# name: (opponent, kind, params, mana value, speed, colours)
K, S, Y = 0, 1, 2
CARDS = {
 # Krenko (R)
 'Abrade': (K, 'abrade', {}, 2, 'i', 'R'), 'Lightning Bolt': (K, 'kill', {'how': 'dmg', 'n': 3}, 1, 'i', 'R'),
 'Massive Raid': (K, 'kill', {'how': 'dmg', 'n': 5}, 3, 'i', 'R'), 'Gempalm Incinerator': (K, 'kill', {'how': 'dmg', 'n': 4, 'uncounterable': 1}, 2, 'i', 'R'),   # its damage is a cycling trigger: not a spell
 'Goblin Trashmaster': (K, 'engine_art', {}, 4, 's', 'R'), 'Vandalblast': (K, 'vandal', {}, 1, 's', 'R'),
 'Blasphemous Act': (K, 'wipe', {'how': 'destroy'}, 5, 's', 'R'), 'Siege-Gang Commander': (K, 'engine_ping', {'n': 2}, 5, 's', 'R'),
 'Pashalik Mons': (K, 'engine_ping', {'n': 1}, 3, 's', 'R'), 'Thornbite Staff': (K, 'engine_ping', {'n': 1}, 2, 's', 'R'), 'Goblin Bombardment': (K, 'engine_ping', {'n': 1}, 2, 's', 'R'),
 # Sephiroth (B)
 'Accursed Marauder': (S, 'edict', {'n': 1, 'kind': 'nontoken'}, 2, 's', 'B'), "Demon's Disciple": (S, 'edict', {'n': 1}, 3, 's', 'B'),
 'Fleshbag Marauder': (S, 'edict', {'n': 1}, 3, 's', 'B'), 'Merciless Executioner': (S, 'edict', {'n': 1}, 3, 's', 'B'),
 'Plaguecrafter': (S, 'edict', {'n': 1}, 3, 's', 'B'), 'Innocent Blood': (S, 'edict', {'n': 1}, 1, 's', 'B'),
 "Sheoldred's Edict": (S, 'edict', {'n': 1, 'kind': 'nontoken'}, 2, 'i', 'B'), 'Flare of Malice': (S, 'edict', {'n': 1, 'kind': 'greatest'}, 1, 'i', 'B'),
 'Liliana, Dreadhorde General': (S, 'edict', {'n': 2}, 6, 's', 'B'),
 'Dictate of Erebos': (S, 'engine_edict', {}, 5, 's', 'B'), 'Grave Pact': (S, 'engine_edict', {}, 4, 's', 'B'),
 'Deadly Rollick': (S, 'kill', {'how': 'exile'}, 1, 'i', 'B'), 'Withering Torment': (S, 'kill', {'how': 'destroy'}, 3, 'i', 'B'),
 'Feed the Swarm': (S, 'kill', {'how': 'destroy', 'ench': 1}, 2, 's', 'B'),
 'The Meathook Massacre': (S, 'wipe', {'how': 'minus'}, 5, 's', 'B'), 'Toxic Deluge': (S, 'wipe', {'how': 'minus'}, 3, 's', 'B'),
 # Y'shtola (W/U/B)
 'Anguished Unmaking': (Y, 'kill', {'how': 'exile', 'nonland': 1}, 3, 'i', 'WB'), 'Deadly Rollick#Y': (Y, 'kill', {'how': 'exile'}, 1, 'i', 'B'),
 'Dismember': (Y, 'kill', {'how': 'minus'}, 2, 'i', 'B'), 'Lethal Scheme': (Y, 'kill', {'how': 'destroy'}, 4, 'i', 'B'),
 'Snuff Out': (Y, 'kill', {'how': 'destroy'}, 1, 'i', 'B'), 'Stroke of Midnight': (Y, 'kill', {'how': 'destroy', 'nonland': 1}, 3, 'i', 'W'),
 'Swords to Plowshares': (Y, 'kill', {'how': 'exile'}, 1, 'i', 'W'), 'Void Rend': (Y, 'kill', {'how': 'destroy', 'nonland': 1, 'uncounterable': 1}, 3, 'i', 'WUB'),
 'Vindicate': (Y, 'kill', {'how': 'destroy', 'nonland': 1}, 3, 's', 'WB'), 'Cleansing Nova': (Y, 'nova', {}, 5, 's', 'W'),
 'Toxic Deluge#Y': (Y, 'wipe', {'how': 'minus'}, 3, 's', 'B'),
 'Counterspell': (Y, 'counter', {'any': 1}, 2, 'i', 'U'), 'Fierce Guardianship': (Y, 'counter', {}, 1, 'i', 'U'),
 'Rewind': (Y, 'counter', {'any': 1}, 4, 'i', 'U'), 'Unwind': (Y, 'counter', {}, 3, 'i', 'U'),
}
# She-Ra (the Krenko player's alternate deck, SHERA=1): her interaction - ASSUMED list (owner index 3, sits in seat 0)
H = 3
CARDS.update({'Chaos Warp': (K, 'kill', {'how': 'exile', 'nonland': 1}, 3, 'i', 'R'),         # 29 Nov audit: in the opponents' lists, never cast at us
              'Blasphemous Edict': (S, 'edict', {'n': 1}, 5, 's', 'B'), 'Observed Stasis': (Y, 'kill', {'how': 'exile'}, 4, 'i', 'U')})
CARDS.update({'Force of Will#H': (H, 'counter', {'any': 1}, 1, 'i', 'U'), 'Fierce Guardianship#H': (H, 'counter', {}, 1, 'i', 'U'), 'Swan Song#H': (H, 'counter', {}, 1, 'i', 'U'),
              "An Offer You Can't Refuse#H": (H, 'counter', {}, 1, 'i', 'U'), 'Flusterstorm#H': (H, 'counter', {}, 1, 'i', 'U'), 'Pact of Negation#H': (H, 'counter', {'any': 1}, 1, 'i', 'U'),
              'Mental Misstep#H': (H, 'counter', {}, 1, 'i', 'U'), 'Mindbreak Trap#H': (H, 'counter', {'any': 1}, 4, 'i', 'U'),
              'Swords to Plowshares#H': (H, 'kill', {'how': 'exile'}, 1, 'i', 'W'), 'Ertai Resurrected#H': (H, 'kill', {'how': 'destroy'}, 4, 'i', 'UB'), 'Touch the Spirit Realm#H': (H, 'kill', {'how': 'exile'}, 3, 's', 'W'), 'Abrupt Decay#H': (H, 'kill', {'how': 'destroy', 'nonland': 1, 'uncounterable': 1}, 2, 'i', 'BG')})
def seat_of(v):
    import threats
    if v[0] == H: return 0 if threats.SHERA else None
    if v[0] == 0 and threats.SHERA: return None
    return v[0]
KEY_SPELLS = ('Super State', 'Genji Glove', 'Cosmic Cube', "Akroma's Memorial", 'The One Ring', 'Colossus Hammer', 'Hulkbuster Armor', 'Vibranium Strike Gauntlets')

class Pod:
    def __init__(s, g):
        s.g = g; s.rng = random.Random(g.rng.random())
        s.lib = [[], [], []]
        for n, v in CARDS.items():
            st = seat_of(v)
            if st is not None: s.lib[st].append(n)
        for k in range(3):
            s.lib[k] += [None] * (99 - len(s.lib[k])); s.rng.shuffle(s.lib[k])
        s.hand = [[c for c in s.lib[k][:7] if c] for k in range(3)]
        s.lib = [s.lib[k][7:] for k in range(3)]
        s.engines = [[], [], []]
        s.arch = (g.mode == 'arch'); s.cast_n = [0, 0, 0]; s.noncre_n = [0, 0, 0]; s.gy = [[], [], []]; s._caster = None
        import threats; s.v2 = threats.POD2; s.opp = None
        if s.v2:
            inter = [set(n.split('#')[0] for n, v in CARDS.items() if seat_of(v) == k) for k in range(3)]
            s.opp = [E(s, k, inter[k]) for k, E in enumerate(threats.ENGINES)]
    # ---------------------------------------------------------------- helpers
    def at_us(s):
        """Is this answer pointed at us? The table goes after the biggest threat; when it focuses us, always."""
        if s.arch: return True
        return s.threat() and s.rng.random() < FOCUS_POD
    def target_cre(s):
        """The creature of ours the table's spot removal aims at. A voltron deck names it (carrier); for every other deck
        (29 Nov: Winota, landfall and Arcum had none, so the pod's creature removal never touched them) it is the commander
        when on the battlefield - an engine commander is the table's first target - else a creature with power 6 or more."""
        g = s.g
        if hasattr(g.mod, 'carrier'): return g.mod.carrier(g)
        if hasattr(g.mod, 'threat_creature'): return g.mod.threat_creature(g)
        c = next((p for p in g.bf if p.name == g.cmd), None)
        if c: return c
        big = [p for p in g.bf if g.is_cre_perm(p) and s.ppow(p) >= 6]
        return max(big, key=s.ppow) if big else None
    def carried(s, p):
        """Equipment on p: the deck's own attachment map, or (no map) Boots / Greaves on the commander - equip {0}/{1}, always moved onto it."""
        g = s.g
        if hasattr(g.mod, 'on_carrier'): return g.mod.on_carrier(g, p)
        return [e for e in g.bf if e.name in ('Swiftfoot Boots', 'Lightning Greaves') and not e.token] if p.name == g.cmd else []
    def threat(s):
        g = s.g; car = s.target_cre()
        if car is None: return False
        if not hasattr(g.mod, 'carrier'): return True                 # an engine commander (or a 6-power body) is worth a removal spell on sight
        pw = s.ppow(car)
        return pw >= 6 or (hasattr(g.mod, 'aura_on') and g.mod.aura_on(g, car, 'Super State')) or len(g.mod.on_carrier(g, car)) >= 2
    def draw(s, k):
        if s.lib[k]:
            c = s.lib[k].pop(0)
            if c: s.hand[k].append(c)
    def mana(s): return s.g.T + 1                                     # their lands this round (they ramp a little)
    def ppow(s, p):
        """A creature's power for the pod's choices (deck modules differ: Wakanda computes per permanent; others use the printed / token power)."""
        g = s.g; return g.mod.power(g, p) if getattr(g.mod, 'PERM_POWER', False) else g.mod.token_power(g, p)
    # ---------------------------------------------------------------- our hate pieces acting on the pod
    FREE = ('Fierce Guardianship', 'Deflecting Swat', 'Deadly Rollick', 'Deadly Rollick#Y', 'Snuff Out', 'Flare of Malice', 'Force of Will', 'Force of Negation', 'Mental Misstep', 'Force of Will#H', 'Fierce Guardianship#H', 'Pact of Negation#H', 'Mental Misstep#H')
    def tax(s, c):
        """Thalia, Guardian of Thraben: noncreature spells cost {1} more (all their answers are noncreature)."""
        import threats
        return (1 if s.g.on('Thalia, Guardian of Thraben') and 'Creature' not in card(c.split('#')[0])['type'] else 0) + threats.statue_tax(s.g)
    def archon(s): return s.g.on('Archon of Emeria') or s.g.on('Eidolon of Rhetoric')        # each player can't cast more than one spell each turn
    def noncre_cap(s): return s.g.on('Deafening Silence') or s.g.on('Ethersworn Canonist')  # one noncreature (Deafening) / one nonartifact (Canonist) spell each turn - their answers are both
    def can_cast(s, k, c):
        """Opponent k can afford c now (Thalia's tax) and has not used its one spell this turn under Archon of Emeria."""
        if s.g.life[k] <= 0 or (s.opp and s.opp[k].dead): return False       # 29 Nov audit: an eliminated player casts nothing
        if s.archon() and s.cast_n[k] >= 1: return False
        if s.noncre_cap() and s.noncre_n[k] >= 1: return False
        if getattr(s.g, 'hope_k', -1) == k and getattr(s.g, 'hope_T', -9) == s.g.T: return False        # Hope of Ghirapur: no noncreature spells (all their answers are)
        return CARDS[c][3] + s.tax(c) <= s.mana()
    def sentinel(s, k):
        """Esper Sentinel: their first noncreature spell each turn - we draw unless they pay {X} (X = its power, 1); they pay about half the time."""
        g = s.g
        for p in [p for p in g.bf if p.name == 'Esper Sentinel']:
            if s.rng.random() < 0.5: g.draw(1); g.stats['sentinel_draw'] += 1
    def our_lock(s):
        """During our turn the opponents can't cast spells: Myrel, Shield of Argive / Voice of Victory on our battlefield, or Ranger-Captain sacrificed this turn."""
        g = s.g; return g.on('Myrel, Shield of Argive') or g.on('Voice of Victory') or g.on('Grand Abolisher') or g.on('Kutzil, Malamet Exemplar') or getattr(g, 'ranger_T', -1) == g.T or getattr(g, 'silence_T', -1) == g.T
    def spend(s, k, c):
        s.cast_n[k] += 1; s.gy[k].append(c); s.noncre_n[k] += 1
        if s.noncre_n[k] == 1: s.sentinel(k)
        s.hand[k].remove(c); s.g.stats['pod_' + c.split('#')[0]] += 1
        if s.opp: s.opp[k].spent += CARDS[c][3]                     # the answer's mana is not there for their threats
        if s.opp and k == Y: s.opp[Y].trigger(c.split('#')[0])        # Y'shtola: their answers of mana value 3+ ping us too
    def kws(s, p): return s.g.mod.kws(s.g, p) if hasattr(s.g.mod, 'kws') else set()
    def indestructible(s, p): return 'indestructible' in p.tags or 'indestructible' in s.kws(p)
    def skite(s, p):
        """Spellskite: {U/P} - change the target of the removal to Spellskite (it dies instead). We pay {U} if open, else 2 life."""
        g = s.g
        sk = next((q for q in g.bf if q.name == 'Spellskite' and q is not p), None)
        if not sk: return False
        if g.pool_left >= 1: g.pool_left -= 1
        elif g.mylife > 6: g.lose_life(2, 'phyrexian')
        else: return False
        s.remove_perm(sk); g.stats['spellskite_redirect'] += 1; return True
    def shielded(s, p, cols):
        """Static: hexproof / shroud on the creature, or protection from one of the spell's colours."""
        g = s.g; k = s.kws(p)
        if p.name == g.cmd and any(e.name in ('Swiftfoot Boots', 'Lightning Greaves') for e in s.carried(p)): return True
        if 'hexproof' in k or 'shroud' in k:
            if not any(e.name == "Bilbo's Ring" for e in s.carried(p)) or g.T != getattr(g, 'our_turn_T', -1): return True
        prot = set()
        if p.name == g.cmd and any(e.name == "Commander's Plate" for e in s.carried(p)): prot |= {'U', 'B', 'R'}
        if g.on("Akroma's Memorial"): prot |= {'B', 'R'}
        CM = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}
        for e in s.carried(p):                                # Equipment granting protection from colours (the Swords)
            m = re.search(r'has protection from (white|blue|black|red|green)(?: and from (white|blue|black|red|green))?', g.text(e.name))
            if m: prot |= {CM[x] for x in m.groups() if x}
        bg = next((q for q in g.bf if q.name in ('Benevolent Bodyguard', "Alseid of Life's Bounty") and q is not p), None)   # sacrifice: protection from a colour (Alseid: {1}, no tap)
        if bg and cols:                                                  # 'Sacrifice this creature: target creature you control gains protection from the colour of your choice' (no tap: works the turn it lands)
            g.leave(bg); g.stats['bodyguard_saved'] += 1; return True
        if g.cre_locked(): pass                                          # Drana and Linvala: our creatures' activated abilities can't be activated
        elif any(q.name in ('Mother of Runes', 'Giver of Runes', 'Skrelv, Defector Mite') and not q.sick and not q.tapped and q is not p for q in g.bf) or \
           any(q.name == 'Mother of Runes' and not q.sick and not q.tapped for q in g.bf if q is p):
            for q in g.bf:
                if q.name in ('Mother of Runes', 'Giver of Runes', 'Skrelv, Defector Mite') and not q.sick and not q.tapped and (q is not p or q.name == 'Mother of Runes'): q.tapped = True; g.stats['runes_saved'] += 1; return True
        if prot & set(cols): return True
        return s.skite(p)
    def respond(s, how, cols, target_kind, uncounterable=False):
        """Our held answer from hand: 'all' (stopped), 'one' (only the carrier saved from a wipe) or False. Uses core.try_protect's card rules
        but with the right protection per effect: indestructible never stops exile, -X/-X or edicts; hexproof never stops wipes or edicts."""
        g = s.g
        if g.shield_T == g.T and how == 'destroy': return 'all'
        if how == 'destroy' and target_kind == 'wipe' and g.on('Lena, Selfless Champion') and not any(p.name in ('Selfless Spirit', 'Boromir, Warden of the Tower') for p in g.bf):
            le = next(p for p in g.bf if p.name == 'Lena, Selfless Champion'); g.leave(le); g.stats['lena_sac'] += 1
            g.lena_keep = [p for p in g.bf if g.is_cre_perm(p) and g.mod.token_power(g, p) < 3]   # power less than Lena's (3)
            return 'lena'
        if how == 'destroy':                                           # Selfless Spirit / Boromir on the battlefield: sacrifice - creatures gain indestructible
            sp = next((p for p in g.bf if p.name in ('Selfless Spirit', 'Boromir, Warden of the Tower')), None)
            if sp:
                g.leave(sp); g.stats['sac_indestructible'] += 1
                if sp.name == 'Boromir, Warden of the Tower': g.ring = getattr(g, 'ring', 0) + 1; g.stats['ring_tempts'] += 1   # the Ring tempts you: Winota becomes Ring-bearer (legendary; can't be blocked by greater power - their blockers are 1/1s)
                return 'all'
        best = None
        for c in list(g.hand):
            u = card(c); t = g.text(c)
            if 'Instant' not in u['type']: continue
            ctr = bool(re.search(r'[Cc]ounter target (spell|noncreature spell|instant|instant or sorcery|enchantment, instant, or sorcery)', t)) and not uncounterable
            if ctr and re.search(r'counter target spell that targets', t, re.I): ctr = target_kind == 'target'
            ret = bool(re.search(r'Return target spell to its owner', t))
            phase = bool(re.search(r'phase out', t))
            indes = bool(re.search(r'indestructible', t))
            hexp = bool(re.search(r'hexproof(?! from)|shroud', t)) or (bool(re.search(r'protection from', t)) and target_kind == 'target')
            veil = bool(re.search(r'hexproof from blue and from black', t)) and target_kind == 'target' and set(cols) & {'U', 'B'}
            ok = ctr or ret or phase or (indes and how == 'destroy') or (target_kind == 'target' and (hexp or veil))
            if not ok: continue
            free = ('without paying its mana cost' in re.sub(r'\([^)]*\)', '', t) and not g.cmd_zone)   # not from reminder text (Forceful Denial's cascade; 28 Nov: made it free)
            alt = None
            if re.search(r'rather than pay', t):                       # the alternative cost must be payable (Flare: sacrifice a nontoken white creature, not the one we save)
                m = re.search(r'sacrifice an? nontoken (white )?creature', t, re.I)
                if m: alt = next((p for p in g.bf if g.is_cre_perm(p) and not p.token and p.name != g.cmd and (not m.group(1) or 'W' in card(p.name)['ci'])), None)
                elif re.search(r'exile an? (white|blue|black|red|green) card', t, re.I):     # pitch a card OF THAT COLOUR (28 Nov: any card); Force of Negation only on an opponent's turn
                    col = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}[re.search(r'exile an? (white|blue|black|red|green) card', t, re.I).group(1).lower()]
                    theirs = getattr(s, 'cur_k', -1) >= 0
                    if theirs or not re.search(r"If it's not your turn", t):
                        alt = next((h for h in g.hand if h != c and not g.is_land(h) and col in card(h)['ci'] and h not in getattr(g.mod, 'KEY', [])), None)
            if not (free or alt or g.pool_left >= u['mv'] or g.can_pay(u['cost'])): continue
            mu = re.search(r'unless its controller pays \{(\d+)\}', t)               # Flusterstorm: a tax counter - only when the caster cannot pay it (29 Nov: was a hard counter)
            if mu and s.opp and getattr(s, '_caster', None) is not None:
                o = s.opp[s._caster]
                if o.mana() - o.spent >= int(mu.group(1)): continue
            if hasattr(g, 'pact_ok') and not g.pact_ok(c): continue      # a Pact only when next upkeep's {3}{U}{U} can be paid
            single = bool(re.search(r'(^|\. )Target (artifact or creature|creature|permanent|artifact)\b|target (creature|permanent|artifact)[^.]*you control', t)) and not (ctr or ret)
            mn = re.search(r'[Uu]p to (two|three|four|five) target permanents you control', t)
            res = 'one' if single and target_kind == 'wipe' else 'all'
            if best is None or (res == 'all' and best[1] == 'one'): best = (c, res, free, mn)
        if not best: return False
        c, res, free, mn = best
        g.hand.remove(c); g.gy.append(c)
        if c == "Tibalt's Trickery" and s.opp and s._caster is not None:
            o = s.opp[s._caster]
            for _ in range(s.rng.choice([1, 2, 3])):
                if o.lib: o.lib.pop(0)
            while o.lib and (o.lib[0] == '_answer' or __import__('threats').is_land(o.lib[0])): o.lib.pop(0)
            if o.lib: x = o.lib.pop(0); o.resolve(x); g.stats['trickery_free_cast'] += 1
        t = g.text(c)
        if not free and g.pool_left >= card(c)['mv']: g.pool_left -= int(card(c)['mv'])
        elif not free:                                                   # paid with the alternative cost
            m = re.search(r'sacrifice an? nontoken (white )?creature', t, re.I)
            if m:
                x = next((p for p in g.bf if g.is_cre_perm(p) and not p.token and p.name != g.cmd and (not m.group(1) or 'W' in card(p.name)['ci'])), None)
                if x: g.leave(x); g.stats['alt_sac'] += 1
            m = re.search(r'exile an? (white|blue|black|red|green) card from your hand', t, re.I)
            if m:                                                        # the pitched card goes (28 Nov: it stayed in hand)
                col = {'white': 'W', 'blue': 'U', 'black': 'B', 'red': 'R', 'green': 'G'}[m.group(1).lower()]
                x = next((h for h in g.hand if not g.is_land(h) and col in card(h)['ci'] and h not in getattr(g.mod, 'KEY', [])), None)
                if x: g.hand.remove(x); g.stats['pitched'] += 1
                if re.search(r'pay 1 life and exile', t, re.I): g.lose_life(1, 'pitch')     # Force of Will: 1 life too (29 Nov: was free)
        if hasattr(g, 'charge_pact'): g.charge_pact(c)                   # Pact of Negation: {3}{U}{U} next upkeep or we lose (28 Nov: was never charged)
        cst = s.opp[s._caster] if (s.opp and getattr(s, '_caster', None) is not None) else None
        if cst is not None and re.search(r'Its controller creates two Treasure tokens', t): cst.treasure = getattr(cst, 'treasure', 0) + 2; g.stats['gift_treasure'] += 2   # An Offer You Can't Refuse
        if cst is not None and re.search(r'Its controller creates a 2/2 blue Bird creature token with flying', t): cst.tok += 1; cst.fly_tok += 1; g.stats['gift_bird'] += 1   # Swan Song
        if mn: g.protect_n = {'two': 2, 'three': 3, 'four': 4, 'five': 5}[mn.group(1)]
        m = re.search(r'You gain (\d+) life', g.text(c))
        if m: g.gain_life(int(m.group(1)))
        if re.search(r'Return target spell to its owner', g.text(c)): g.draw(1)
        if re.search(r'(^|\n)Rebound', g.text(c)) and c in g.gy: g.gy.remove(c); g.rebound_q.append(c)
        g.stats['protected'] += 1; return res
    def stifle(s, o, worth):
        """Our held 'Counter target activated or triggered ability' (Trickbind) on an opponent's engine activation (Krenko). Its mana must be open;
        split second - they cannot respond. Used only when the activation is worth it (worth). True if we stopped it."""
        g = s.g
        if not worth or s.teferi(): return False
        for c in list(g.hand):
            if 'Instant' in card(c)['type'] and re.search(r'(^|\n)Counter target activated or triggered ability', g.text(c)) and g.pool_left >= card(c)['mv']:
                g.hand.remove(c); g.gy.append(c); g.pool_left -= int(card(c)['mv']); g.stats['stifled_' + 'KSY'[o.k]] += 1; return True
        return False
    def answer_combo(s, o, pieces):
        """30 Nov: a combo that wins with activations (She-Ra's lines) gives us a window. With its mana open: instant removal on a piece that
        has no copy breaks the line (best answer); else a Trickbind-type card counters the activation - she tries again next turn.
        Returns 'broken', 'stalled' or None."""
        g = s.g
        if s.teferi() or not ANSWER_COMBO: return None
        import threats
        for c in list(g.hand):
            u = card(c)
            if 'Instant' not in u['type'] and not re.search(r'(^|\n)Flash', g.text(c)): continue
            t = g.text(c)
            if not g.REMOVAL.search(t) or re.match(r'.{0,40}counter target', t, re.I | re.S): continue
            if g.pool_left < u['mv']: g.stats['combo_window_no_mana'] += 1; continue
            ks = threats.kinds_of(t)
            for n in sorted(pieces, key=lambda n: -card(n)['mv']):
                if o.bf.get(n, 0) != 1 or 'Land' in card(n)['type']: continue
                if not any(k.capitalize() in card(n)['type'] for k in ks): continue
                g.hand.remove(c); g.gy.append(c); g.pool_left -= int(u['mv']); o.bf[n] -= 1; g.stats['combo_piece_answered'] += 1
                if GIFT_TOKEN.search(t): o.tok += 1
                return 'broken'
        r = s.answer_combo_other(o, pieces)
        if r: return r
        if s.stifle(o, True): g.stats['combo_stifled'] += 1; return 'stalled'
        return None
    CHANNEL = re.compile(r'Channel — ((?:\{[^}]+\})+), Discard this card: (Destroy|Return) target ([^.]*?)(?: an opponent controls| to its owner)')
    BOUNCE = re.compile(r"Return target (creature|nonland permanent|spell or nonland permanent|artifact, creature, enchantment, or planeswalker)[^.]*to its owner's hand")
    def answer_combo_other(s, o, pieces):
        """30 Nov (card audit): the other instant-speed answers in the window - channel lands held in hand (Boseiju destroys an artifact /
        enchantment / nonbasic land: Oath of Teferi, Gaea's Cradle; Otawara returns a piece) and bounce spells (Simic Charm's mode, Sink into
        Stupor). Destroy breaks the line; a bounce stalls it (she recasts the piece later)."""
        g = s.g
        for c in list(g.hand):
            t = g.text(c); u = card(c); m = s.CHANNEL.search(t)
            if m:
                cost = sum(core_pips(m.group(1)).values()); verb, types = m.group(2), m.group(3).lower()
                if 'costs {1} less to activate for each legendary creature you control' in t:
                    cost = max(sum(1 for k, v in core_pips(m.group(1)).items() if k != 'G#' for _ in range(v)), cost - sum(1 for p in g.bf if not p.token and g.is_cre_perm(p) and 'Legendary' in card(p.name)['type']))
            elif ('Instant' in u['type'] or re.search(r'(^|\n)Flash', t)) and s.BOUNCE.search(t):
                verb, types, cost = 'Return', s.BOUNCE.search(t).group(1).lower(), int(u['mv'])
            else: continue
            if g.pool_left < cost: g.stats['combo_window_no_mana'] += 1; continue
            def fits(n):
                ty = card(n)['type']
                if 'nonbasic land' in types and 'Land' in ty and 'Basic' not in ty: return True
                if 'nonland permanent' in types and 'Land' not in ty: return True
                return any(k in types and k.capitalize() in ty for k in ('artifact', 'creature', 'enchantment', 'planeswalker'))
            for n in sorted(pieces, key=lambda n: -card(n)['mv']):
                if o.bf.get(n, 0) != 1 or not fits(n): continue
                g.hand.remove(c); g.gy.append(c); g.pool_left -= cost; o.bf[n] -= 1
                if verb == 'Destroy': g.stats['combo_piece_channel'] += 1; return 'broken'
                o.hand.append(n); g.stats['combo_piece_bounced'] += 1; return 'stalled'
        return None
    CTR_ANY = re.compile(r'(^|\n|\. )Counter target spell\.')
    def counter_threat(s, o, c):
        """29 Nov: our held counterspell on an opponent's key spell as they cast it (was: counters only protected our board).
        c: the card they cast (their commander or a KEY piece scoring at least the answer threshold). True if we countered it."""
        g = s.g
        if s.teferi(): return False
        sc = o.cmd_score() if c == o.CMD else o.KEY.get(c, 0)
        if sc < s.THR: return False
        ty = card(c)['type']; cre = 'Creature' in ty; art = 'Artifact' in ty
        best = None
        for h in list(g.hand):
            u = card(h); t = g.text(h); tn = re.sub(r'\([^)]*\)', '', t)
            if 'Instant' not in u['type'] or g.is_land(h): continue
            fits = (bool(s.CTR_ANY.search(tn)) or (not cre and 'Counter target noncreature spell' in tn) or
                    ((cre or art) and 'Counter target artifact or creature spell' in tn) or
                    (re.search(r'Counter target enchantment, instant, or sorcery spell', tn) and re.search(r'Enchantment|Instant|Sorcery', ty)))
            if not fits: continue
            free = 'without paying its mana cost' in tn and not g.cmd_zone
            pitch = None
            if not free and re.search(r'exile an? blue card from your hand', tn):
                pitch = next((x for x in g.hand if x != h and not g.is_land(x) and 'U' in card(x)['ci'] and x not in getattr(g.mod, 'KEY', [])), None)
            if re.search(r'pay \{3\}\{U\}\{U\}', tn) and not g.pact_ok(h): continue
            pact = bool(re.search(r'At the beginning of your next upkeep, pay', tn))
            if not (free or pitch or pact or g.pool_left >= u['mv']): continue
            cost = 0 if (free or pitch or pact) else u['mv']
            if best is None or cost < best[1]: best = (h, cost, pitch)
        if not best: return False
        h, cost, pitch = best
        g.hand.remove(h); g.gy.append(h); g.pool_left -= cost
        if pitch: g.hand.remove(pitch); g.stats['pitched'] += 1
        g.charge_pact(h); t = g.text(h)
        if 'Its controller creates two Treasure tokens' in t: o.treasure = getattr(o, 'treasure', 0) + 2; g.stats['gift_treasure'] += 2
        if 'Its controller creates a 2/2 blue Bird' in t: o.tok += 1; o.fly_tok += 1; g.stats['gift_bird'] += 1
        if 'Discover X' in t:                                                    # Hurl into History: discover X - the first nonland card with mana value <= X to hand
            X = int(card(c)['mv']); i = next((i for i, x in enumerate(g.lib) if not g.is_land(x) and card(x)['mv'] <= X), None)
            if i is not None: x = g.lib.pop(i); g.hand.append(x); g.stats['discover'] += 1
        g.stats['countered_threat'] += 1; g.stats['countered_' + 'KSY'[o.k]] += 1
        return True
    def remove_perm(s, p, exile=False):
        g = s.g
        if p not in g.bf: return
        g.leave(p, to='exile' if exile and p.name != g.cmd else 'gy')
        if hasattr(g.mod, 'after_wipe'): g.mod.after_wipe(g)
    # ---------------------------------------------------------------- effects
    def kill_creature(s, k, c, prm, cols):
        g = s.g; s._caster = k; car = s.target_cre()
        import combo
        import combo2
        tgt = combo.target(g, 'creature') or combo2.target(g, 'creature') or car or next((p for p in g.bf if p.name == g.cmd), None)
        sc = g.mod.second(g, car) if hasattr(g.mod, 'second') else None
        if sc is not None and tgt is car and s.ppow(sc) + 3 * len(g.mod.on_carrier(g, sc)) > s.ppow(car) + 3 * len(g.mod.on_carrier(g, car)): tgt = sc   # the bigger threat
        if tgt is None: return False
        how = prm.get('how')
        if how == 'dmg' and s.ppow(tgt) >= 0 and (tgt.t + tgt.ctr + (7 if hasattr(g.mod, 'aura_on') and g.mod.aura_on(g, tgt, 'Super State') else 0)) > prm['n']: return False  # too tough
        if c == 'Snuff Out' and 'B' in card(tgt.name)['ci'] if not tgt.token else False: return False
        if s.shielded(tgt, cols): g.stats['pod_shielded'] += 1; return True
        r = s.respond('destroy' if how in ('destroy', 'dmg') else how, cols, 'target', prm.get('uncounterable'))
        if r: return True
        if how in ('destroy', 'dmg') and s.indestructible(tgt): g.stats['pod_indestructible'] += 1; return True
        if how == 'bounce': g.leave(tgt, to='hand'); g.stats['pod_bounced'] += 1
        else: s.remove_perm(tgt, exile=(how == 'exile'))
        g.stats['pod_killed_carrier'] += 1
        if tgt.name == g.cmd: g.stats['cmd_removed'] += 1; g.stats['cmd_by:%s %s (%s)' % ('KSY'[k] if isinstance(k, int) else '?', c, how)] += 1
        return True
    def best_noncreature(s):
        """What an artifact / nonland answer hits: Cosmic Cube, Super State, Akroma's Memorial, Genji Glove, then the best Equipment."""
        g = s.g
        import combo
        import combo2
        ct = combo.target(g, 'noncreature') or combo2.target(g, 'noncreature')
        if ct is not None: return ct
        for n in ('Super State', 'Cosmic Cube', "Akroma's Memorial", 'Genji Glove', 'The Ten Rings'):
            p = next((q for q in g.bf if q.name == n and not q.token), None)
            if p: return p
        et = g.mod.engine_target(g) if hasattr(g.mod, 'engine_target') else None
        return et
    def kill_noncreature(s, k, c, cols, art_only=False, uncounterable=False):
        g = s.g; s._caster = k; p = s.best_noncreature()
        if p is None or (art_only and 'Artifact' not in card(p.name)['type']): return False
        if 'indestructible' in p.tags or re.search(r'(^|\n)Indestructible', g.text(p.name)): return False
        if s.kws(p) & {'hexproof', 'shroud'}: g.stats['pod_shielded'] += 1; return True          # Padeem: our artifacts have hexproof
        if s.skite(p): return True
        r = s.respond('destroy', cols, 'art', uncounterable)
        if r: return True
        s.remove_perm(p); g.stats['pod_killed_' + ('aura' if 'Aura' in card(p.name)['type'] else 'artifact')] += 1; return True
    def edict(s, n=1, kind='any'):
        g = s.g
        for _ in range(n):
            cre = [p for p in g.bf if g.is_cre_perm(p) and (kind != 'nontoken' or not p.token)]
            if not cre: return
            if kind == 'greatest': v = max(cre, key=lambda p: card(p.name)['mv'] if not p.token else 0)
            else:
                car = g.mod.carrier(g) if hasattr(g.mod, 'carrier') else None
                import combo; keep = combo.pieces(g) if getattr(g.mod, 'COMBOS', False) else ()
                v = min(cre, key=lambda p: (p is car, p.name == g.cmd, p.name in keep and not p.token, s.ppow(p), not p.token))
            s.remove_perm(v); g.stats['pod_edict'] += 1
            if v.name == g.cmd: g.stats['cmd_removed'] += 1; g.stats['cmd_by:edict (%s)' % ('alone' if len(cre) == 1 else 'chosen')] += 1
    def wipe(s, how, col='B'):
        g = s.g
        if col in ('R', 'B') and 'Surge of Salvation' in g.hand and g.pool_left >= 1 and not s.teferi():     # prevent all damage red / black sources would deal: Blasphemous Act's 13 is prevented
            if how == 'destroy' and col == 'R' or how == 'dmg':
                g.hand.remove('Surge of Salvation'); g.gy.append('Surge of Salvation'); g.pool_left -= 1; g.stats['surge_saved'] += 1
                if s.opp:
                    for o in s.opp:
                        if not o.dead: o.wipe_creatures(survive=('Purphoros, God of the Forge',))
                return
        r = s.respond(how, 'B', 'wipe')
        if r == 'all': g.stats['protected_wipe'] += 1; return
        keep = []
        if r == 'lena': keep = getattr(g, 'lena_keep', [])
        if r == 'one':
            wk = getattr(g.mod, 'wipe_keep', None); keep = wk(g, g.protect_n) if wk else []
        dead = [p for p in g.bf if g.is_cre_perm(p) and p not in keep and not (how == 'destroy' and s.indestructible(p))]
        if any(p.name == 'Skyclave Apparition' for p in dead) and getattr(g, 'sky', None):     # Skyclave leaves: the exiled card's owner gets an X/X Illusion
            for k, mv in g.sky:
                if s.opp: s.opp[k].tok += 1
            g.sky = []
        for p in dead:
            g.leave(p)
            if p.name == g.cmd: g.stats['cmd_removed'] += 1; g.stats['cmd_by:wipe (%s)' % how] += 1
        if hasattr(g.mod, 'after_wipe'): g.mod.after_wipe(g)
        g.stats['wiped'] += 1
        if s.opp:                                                      # a wipe is symmetric: the opponents' creatures die too (Sephiroth drains for every death)
            for o in s.opp:
                if not o.dead: o.wipe_creatures(survive=('Purphoros, God of the Forge',) if how == 'destroy' else ())
            s.opp[S].died(len(dead), own=False)
    def art_wipe(s, ench=False):
        g = s.g
        r = s.respond('destroy', 'RW', 'wipe')
        if r == 'all': return
        for p in [p for p in g.bf if not p.token and not g.is_land(p.name) and ('Artifact' in card(p.name)['type'] or (ench and 'Enchantment' in card(p.name)['type']))
                  and not re.search(r'(^|\n)Indestructible', g.text(p.name))]:
            if g.is_cre_perm(p) and s.indestructible(p): continue
            g.leave(p)
        for p in [p for p in g.bf if p.token and 'artifact' in p.tags and 'indestructible' not in p.tags]: g.leave(p)   # Constructs, Germs die with their artifact-ness
        if ench and hasattr(g.mod, 'drop_auras'): g.mod.drop_auras(g)
        if hasattr(g.mod, 'after_wipe'): g.mod.after_wipe(g)
        g.stats['pod_artwipe'] += 1
    # ---------------------------------------------------------------- their turns
    def their_turns(s):
        """After our turn: each opponent draws, engines work, and at most one sorcery-speed answer each."""
        g = s.g; s.cast_n = [0, 0, 0]; s.noncre_n = [0, 0, 0]
        if s.opp: s.opp[Y].end_draw(list(g.lost_turn))                   # Y'shtola at our end step: did an opponent lose 4+ on our turn?
        for k in range(3):
            if s.opp:
                if g.life[k] <= 0: s.opp[k].dead = True; continue
                if hasattr(g.mod, 'opp_turn'): g.mod.opp_turn(g, k)       # their untap step / upkeep: Unwinding Clock, our instant-speed blinks
                s.cur_k = k; before = list(g.life) + [g.mylife]; l0 = s.opp[k].lands
                s.opp[k].step()
                if s.opp[k].lands > l0 and hasattr(g.mod, 'opp_land'): g.mod.opp_land(g, k)     # Burgeoning: whenever an opponent plays a land
                if hasattr(g.mod, 'opp_end'): g.mod.opp_end(g, k)                                # end of their turn: our mana from their turn empties
                s.opp[Y].end_draw([b - a for b, a in zip(before, list(g.life) + [g.mylife])])   # ... and at the end of each of their turns
                s.cur_k = -1
                if g.mylife <= 0: return
                if g.life[k] <= 0: s.opp[k].dead = True; continue           # died on its own turn (paid life, a drain): no draw, no answers
            s.draw(k)
            if s.opp and k == Y and s.opp[Y].on('Emet-Selch of the Third Seat') and not g.on('Soulless Jailer') and not g.on('Drannith Magistrate') and getattr(s, 'emet_T', -1) != g.T:
                back = next((c for c in s.gy[Y] if CARDS[c][1] in ('kill', 'counter', 'wipe') and CARDS[c][4] in ('i', 's')), None)   # once a turn: an instant/sorcery from her graveyard (then exiled)
                if back: s.gy[Y].remove(back); s.hand[Y].append(back); s.emet_T = g.T; g.stats['emet_recast'] += 1
            for e in s.engines[k]:
                if e == 'engine_art' and s.at_us(): s.kill_noncreature(k, 'Goblin Trashmaster', 'R', art_only=True, uncounterable=True)   # an activated ability: no counterspell stops it (28 Nov)
                if e == 'engine_ping':
                    small = [p for p in g.bf if g.is_cre_perm(p) and p.t + p.ctr <= 1 and not s.indestructible(p)]
                    if small and s.at_us(): g.leave(small[0]); g.stats['pod_pinged'] += 1
                if e == 'engine_edict' and s.rng.random() < 0.5: s.edict(1)        # one of their creatures dies about every other round
            if g.T < 2: continue
            opts = [c for c in s.hand[k] if CARDS[c][4] == 's' and s.can_cast(k, c)] + [c for c in s.hand[k] if CARDS[c][1] in ('edict',) and s.can_cast(k, c)]
            for c in dict.fromkeys(opts):
                _, kind, prm, mv, sp, cols = CARDS[c]
                if kind == 'edict': s._caster = k; s.spend(k, c); s.edict(prm.get('n', 1), prm.get('kind', 'any')); break
                if kind in ('engine_art', 'engine_ping', 'engine_edict'): s.spend(k, c); s.engines[k].append(kind); break
                if kind == 'wipe':
                    big = s.threat() and g.count(g.is_cre_perm) >= 1
                    if big and (s.arch or s.rng.random() < 0.5): s._caster = k; s.spend(k, c); s.wipe(prm['how'], cols); break
                    if s.opp and s.board_big(k) and not (k == S and __import__('threats').POL == 'seb') and s.rng.random() < 0.7: s._caster = k; s.spend(k, c); s.wipe(prm['how'], cols); g.stats['pod_wipe_for_table'] += 1; break
                if kind == 'nova':
                    if s.threat() and (s.arch or s.rng.random() < 0.5):
                        s.spend(k, c)
                        nart = sum(1 for p in g.bf if not p.token and ('Artifact' in card(p.name)['type'] or 'Enchantment' in card(p.name)['type']) and not g.is_land(p.name))
                        if nart >= 4 and g.count(g.is_cre_perm) <= 2: s.art_wipe(ench=True)
                        else: s.wipe('destroy')
                        break
                if kind == 'vandal':
                    nart = sum(1 for p in g.bf if not p.token and 'Artifact' in card(p.name)['type'] and not re.search(r'Indestructible', g.text(p.name)))
                    if nart >= 4 and s.mana() >= 5 and (s.arch or s.rng.random() < 0.6): s.spend(k, c); s.art_wipe(); break
                    if s.best_noncreature() and s.at_us(): s.spend(k, c); s.kill_noncreature(k, c, cols, art_only=True); break
                if kind == 'kill' and s.at_us():
                    if prm.get('nonland') and s.best_noncreature() is not None and not s.threat():
                        s.spend(k, c); s.kill_noncreature(k, c, cols); break
                    if s.threat(): s.spend(k, c); s.kill_creature(k, c, prm, cols); break
                if kind == 'kill' and s.opp and s.cross(k, c, prm): break
        if s.opp:                                                      # held instants: the opponents also answer each other's engines
            for k in range(3):
                if g.life[k] <= 0: continue
                for c in [c for c in s.hand[k] if CARDS[c][4] == 'i' and CARDS[c][1] == 'kill' and s.can_cast(k, c)]:
                    if s.rng.random() < 0.5 and s.cross(k, c, CARDS[c][2]): break
    # ---------------------------------------------------------------- v2: our answers against their boards
    THR = float(os.environ.get('ANSTHR', '4'))
    def teferi(s): return bool(s.opp) and s.opp[Y].on('Teferi, Time Raveler') and s.g.life[Y] > 0
    def can_strip(s):
        """Shadowspear: '{1}: permanents your opponents control lose hexproof and indestructible until end of turn' - and we can pay {1}."""
        g = s.g; m = g.mod
        return g.on('Shadowspear') and hasattr(m, 'can') and m.can(g, '{1}')
    def best_threat(s, kinds, mvmax=99, nontoken=False):
        """The most dangerous public piece our answer can hit: (score, opp, piece) or None."""
        best = None
        for o in s.opp:
            if o.dead or s.g.life[o.k] <= 0: continue
            for sc, n, ks in o.threats():
                if not (set(ks) & kinds): continue
                if n == 'token' and nontoken: continue
                if n != 'token' and card(n)['mv'] > mvmax: continue
                if n == 'Purphoros, God of the Forge' and not s._exile and not s.can_strip(): continue        # indestructible: only exile / bounce / sacrifice - unless Shadowspear strips it
                if best is None or sc > best[0]: best = (sc, o, n)
        return best
    _exile = False
    def answer(s, c, free=False, pitch=None, speed='i'):
        """Cast our removal c at the best target it can hit (pays nothing here - the caller paid). True if a target was hit."""
        import threats
        g = s.g; t = g.text(c); kinds = threats.kinds_of(t)
        s._exile = bool(re.search(r'\bexile|return [^.]*owner.s hand|put [^.]*library|sacrifices', t, re.I))
        m = re.search(r'mana value (\d+) or less', t)
        b = s.best_threat(kinds, int(m.group(1)) if m else 99, nontoken='nontoken' in t)
        if not b: return False
        sc, o, n = b
        if n == 'Purphoros, God of the Forge' and not s._exile: g.mod.spend(g, '{1}'); g.stats['shadowspear_strip'] += 1   # pay Shadowspear's {1} first
        o.remove(n, exile=s._exile); g.stats['ans_hit'] += 1; g.stats['ans_hit_' + 'KSY'[o.k]] += 1
        if c == 'Skyclave Apparition': g.sky = getattr(g, 'sky', []) + [(o.k, card(o.CMD if n == o.CMD else n)['mv'] if n != 'token' else 0)]
        if re.search(r'controller gains life equal to its power', t): o.gain(int(card(n)['p'] or 1) if n not in ('token',) and card(n)['p'] and str(card(n)['p']).isdigit() else 1)
        if re.search(r'search their library for a basic land', t): o.lands += 1; o.spent += 1; g.stats['path_land'] += 1      # Path: they ramp a (tapped) basic
        if GIFT_TOKEN.search(t): o.tok += 1; g.stats['gift_beast'] += 1     # Beast Within / Pongify / Rapid Hybridization / Generous Gift: they get a 3/3 (30 Nov: only the 'Beast' wording counted)
        if re.search(r'up to two target', t, re.I):                     # Force of Vigor: a second target
            b = s.best_threat(kinds)
            if b: b[1].remove(b[2], exile=s._exile); g.stats['ans_hit'] += 1
        return True
    def window(s, o):
        """Our instant-speed answers during an opponent's turn (after they cast, before their engines run)."""
        g = s.g
        if s.teferi() or g.T < 2: return
        import threats
        cc = next((p for p in g.bf if p.name == 'Cathar Commando'), None)       # {1}, sacrifice: destroy target artifact or enchantment
        if cc and g.pool_left >= 1:
            b = s.best_threat({'artifact', 'enchantment'})
            if b and b[0] >= s.THR: g.leave(cc); g.pool_left -= 1; s._exile = False; b[1].remove(b[2]); g.stats['cathar_answer'] += 1; g.stats['answers'] += 1
        if 'Solitude' in g.hand:                                          # evoke: exile a white card from hand - exile their best creature
            pitch = next((h for h in g.hand if h != 'Solitude' and not g.is_land(h) and 'W' in card(h)['ci'] and h not in getattr(g.mod, 'KEY', [])), None)
            s._exile = True; b = s.best_threat({'creature'})
            if pitch and b and b[0] >= s.THR:
                g.hand.remove('Solitude'); g.hand.remove(pitch); g.gy.append('Solitude'); b[1].remove(b[2], exile=True); g.stats['solitude_evoke'] += 1; g.stats['answers'] += 1
        for _ in range(2):
            opts = g.answer_options()
            if not opts: return
            ranked = []
            for ctr, mv, c, free, pitch in opts:
                b = s.best_threat(threats.kinds_of(g.text(c)))
                if b and (b[0] >= s.THR or (b[0] >= s.THR * 0.6 and len(opts) >= 2)): ranked.append((-b[0], mv, c, free, pitch))
            if not ranked: return
            _, mv, c, free, pitch = min(ranked)
            g.hand.remove(c); g.gy.append(c)
            if free and pitch and pitch in g.hand: g.hand.remove(pitch)
            if not free: g.pool_left -= int(mv)
            g.charge_pact(c); g.answer_gift(c)
            s.answer(c); g.stats['answers'] += 1
    def our_main(s):
        """Our main phase: sorcery-speed removal at a big enough threat."""
        g = s.g
        import threats
        for c in [c for c in g.hand if 'Sorcery' in card(c)['type'] and g.REMOVAL.search(g.text(c)) and not re.search(r'you control', g.text(c)[:60])]:
            b = s.best_threat(threats.kinds_of(g.text(c)))
            if b and b[0] >= s.THR and g.can_pay(card(c)['cost']):
                g.pay(card(c)['cost']); g.hand.remove(c); g.gy.append(c); s.answer(c); g.stats['answers'] += 1
    def our_wipe(s, c):
        """Our creature wipe also hits every opponent's board."""
        for o in s.opp:
            if not o.dead: o.wipe_creatures(survive=('Purphoros, God of the Forge',) if 'destroy' in s.g.text(c).lower() else ())
        s.g.stats['our_wipe_hits'] += 1
    def board_big(s, k):
        """Another opponent's board is out of hand (a Goblin army, a drain engine): worth a symmetric wipe."""
        for o in s.opp:
            if o.k == k or o.dead: continue
            if o.creatures() >= 8 or (o.k == K and o.cmd_on and o.creatures() >= 5): return True
        return False
    def polite(s, k, o):
        """POL=seb (owner's account of real games): Sephiroth never answers Krenko; nobody touches Sephiroth's pieces early unless his loop is live."""
        import threats
        if threats.POL != 'seb': return False
        if k == S and o.k == K: return True
        if o.k == S and s.g.T < threats.SEPH_FREE_T and not o.loop(): return True
        return False
    def cross(s, k, c, prm):
        """Opponent k points a removal spell at another opponent's most dangerous piece (it still triggers Y'shtola if hers)."""
        kinds = {'creature'} if not prm.get('nonland') else {'creature', 'artifact', 'enchantment', 'planeswalker'}
        best = None
        for o in s.opp:
            if o.k == k or o.dead or s.g.life[o.k] <= 0: continue
            if s.polite(k, o): continue
            for sc, n, ks in o.threats():
                if set(ks) & kinds and not (n == 'Purphoros, God of the Forge' and prm.get('how') != 'exile') and (best is None or sc > best[0]): best = (sc, o, n)
        if not best or best[0] < s.THR: return False
        s.spend(k, c); best[1].remove(best[2]); s.g.stats['pod_cross_' + 'KSY'[k] + 'KSY'[best[1].k]] += 1
        return True
    def our_edict(s, n):
        """Each opponent sacrifices n creatures: they give up tokens first, then the least valuable piece, the commander last."""
        for o in s.opp:
            if o.dead: continue
            for _ in range(n):
                if o.tok > 0: o.remove('token'); continue
                cre = [(o.KEY.get(c, 0), c) for c, q in o.bf.items() if q > 0 and threats_is_cre(c)]
                if cre: o.remove(min(cre)[1]); continue
                if o.cmd_on: o.remove(o.CMD)
        s.g.stats['our_edict'] += 1
    def combat_window(s, lead):
        """Our attack: each opponent may answer the attacker with a held instant (their best threat-answer)."""
        g = s.g
        if not s.threat(): return
        if s.our_lock(): g.stats['pod_locked_out'] += 1; return
        for k in range(3):
            if g.life[k] <= 0 or (s.opp and s.opp[k].dead): continue      # 29 Nov audit: eliminated players answered our attacks
            for c in list(s.hand[k]):
                _, kind, prm, mv, sp, cols = CARDS[c]
                if sp != 'i' or mv + s.tax(c) > s.mana() + (2 if c in ('Deadly Rollick', 'Deadly Rollick#Y', 'Fierce Guardianship', 'Snuff Out', 'Flare of Malice') else 0): continue
                if s.archon() and s.cast_n[k] >= 1: continue
                if kind not in ('kill', 'abrade', 'edict'): continue
                if not s.at_us(): continue
                s.spend(k, c)
                if kind == 'edict': s.edict(1, prm.get('kind', 'any'))
                elif kind == 'abrade':
                    if lead.t + lead.ctr <= 3 and not s.indestructible(lead): s.kill_creature(k, c, {'how': 'dmg', 'n': 3}, cols)
                    else: s.kill_noncreature(k, c, cols, art_only=True)
                else: s.kill_creature(k, c, prm, cols)
                g.stats['pod_combat_answer'] += 1
                if lead not in g.bf: return
                break
    def counters(s, c, force=False):
        """Y'shtola counters a key spell of ours (she keeps mana up about half the time). True if countered."""
        g = s.g
        if not force and c not in getattr(g.mod, 'KEY_SPELLS', KEY_SPELLS) and not (c == g.cmd): return False
        if g.on('Chimil, the Inner Sun') or getattr(g, 'veil_T', -1) == g.T: return False
        if re.search(r"(this spell|it) can't be countered", g.text(c), re.I): g.stats['uncounterable'] += 1; return False
        if s.our_lock(): g.stats['pod_locked_out'] += 1; return False
        import threats
        for kk, cc in [(Y, c) for c in list(s.hand[Y])] + ([(0, c) for c in list(s.hand[0])] if threats.SHERA else []):   # She-Ra holds counters too
            _, kind, prm, mv, sp, cols = CARDS[cc]
            if g.life[kk] <= 0 or (s.opp and s.opp[kk].dead): continue    # 29 Nov audit: an eliminated player's counterspell
            if kind != 'counter': continue
            if not prm.get('any') and 'Creature' in card(c)['type']: continue
            if mv + s.tax(cc) > s.mana() and cc != 'Fierce Guardianship': continue
            if s.archon() and s.cast_n[kk] >= 1: continue
            if not (s.arch or s.threat() or s.rng.random() < FOCUS_POD): return False
            if s.rng.random() < 0.5: return False                         # tapped out this time
            free = cc in s.FREE                                             # these are cast for their free alternative when they can be
            s.spend(kk, cc)
            if free and g.on('Boromir, Warden of the Tower'): g.stats['boromir_countered'] += 1; return False     # cast with no mana: Boromir counters it
            g.stats['pod_countered'] += 1; return True
        return False
