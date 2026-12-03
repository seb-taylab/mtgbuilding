"""Opponent threat boards (pod model v2) - owner request 26 Nov: our removal, wipes and artifact/enchantment removal must count as control.

Each opponent (Krenko, Mob Boss / Sephiroth, Fabled SOLDIER / Y'shtola, Night's Blessed) plays the NON-interaction part of its real Forge B3 list
(/root/.forge/decks/commander/B3_*.dck) on a public board of named permanents. Their damage to us (and to each other) comes from that board, so
answering a piece changes what happens next:
  Krenko    - Krenko doubles the Goblins each activation (haste: Greaves, Boots, Warchief, Chieftain, Rising of the Day, Howlsquad, Elixir;
              Thousand-Year Elixir untaps him once); Impact Tremors 1 / Purphoros 2 / General Kreat 1 to each opponent per creature entering;
              anthems (Goblin King, Chieftain, Bandit Lord, Coat of Arms, Shared Animosity, Quest) for the attack; Goblin Bombardment /
              Pashalik Mons / Boggart Shenanigans turn deaths into damage; Kiki-Jiki copies the best token maker every turn.
  Sephiroth - every creature death drains (Sephiroth / emblem / Blood Artist: one target; Zulaport, Bastion, Marionette, Syr Konrad: each
              opponent; Drivnod doubles); sac outlets turn fodder (Bitterblossom, Jadar, Ophiomancer, Dreadhorde, Endrek, recursion) into
              drain; 3-card loops end the game: Gravecrawler + Phyrexian Altar + another Zombie (+ any drainer), Reassembling Skeleton +
              Ashnod's Altar + Pitiless Plunderer (+ any drainer); Gray Merchant burst; Bolas's Citadel.
  Y'shtola  - every noncreature spell of mana value 3+ (their answers too) = 2 damage to each opponent; Bolas's Citadel adds spells;
              Exsanguinate finisher; Teferi, Time Raveler: we can only act at sorcery speed (no instant protection or answers).
Our answers (threats.answer_*) hit the most dangerous public piece their text can target. Commander removed: recast later with +2 tax.
Pod win becomes 'we eliminate the table before we are eliminated' (no fixed death clock). POD2=0 restores the old clock.
Limits (stated, not hidden): Propaganda / Ghostly Prison attack tax not modelled; opponents' own targeting between each other is a split rule;
their blocks against us stay the abstract blocker count.
"""
import os, re, random, collections
from core import card, FLOOR, POLICY

POD2 = os.environ.get('POD2', '1') == '1'
DMGUS = float(os.environ.get('DMGUS', '1'))        # (27 Nov) the pod's damage / life loss at us, scaled: 2.5 = the pressure Forge's AIs put on us (gate situation 15)
CTRTHR = os.environ.get('CTRTHR', '1') == '1'      # 29 Nov: our held counterspells may counter an opponent's key spell / commander as it is cast (0 = old: protection only)
YCARDS = os.environ.get('YCARDS', '1') == '1'      # 1 (27 Nov): Y'shtola's real card flow - end-step draw, magecraft, Alphinaud, auras, Black Market, her draw spells, Wizard tokens
XDMG = os.environ.get('XDMG', '1') == '1'          # 1: opponents' damage also hits the other opponents (they fight each other too)
SHIFT = float(os.environ.get('DSHIFT', '0'))       # world: the pod develops one turn faster (-1) / slower (+1)
ANSW = float(os.environ.get('IVAL', '0.4')) / 0.4  # world: answers worth less / more - chance a removed piece is NOT replaced right away (1 = never replaced)
MUSTP = float(os.environ.get('MUSTP', '0.35')) / 0.35   # world: more / fewer must-answer threats - how hard the opponents dig for their engines
ATK_ARCH, ATK_THREAT, ATK_BASE = (float(x) for x in os.environ.get('ATKUS', '0.6,0.5,0.25').split(','))   # chance an attack is pointed at us
POL = os.environ.get('POL', 'seb')                 # seb = owner's account of real games (26 Nov): Krenko is handicapped early, Sephiroth is left to build and never answers Krenko | open = everyone answers everyone
KHANDI = float(os.environ.get('KHANDI', '0.7'))    # POL=seb: chance the table answers Krenko the first time he lands on turn 6 or earlier
SEPH_FREE_T = int(os.environ.get('SEPHFREE', '9')) # POL=seb: nobody touches Sephiroth's pieces before this turn unless his loop is live
DECKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks', 'pod_forge') + '/'   # 3 Dec: in the repo (the ~/.forge copy was lost with a container); Krenko / Sephiroth / Y'shtola rebuilt from EDHREC's Bracket-3 (upgraded) average decks
SHERA_GUAR = float(os.environ.get('SHERAGUAR', '0'))   # world: chance her (unknown, tuned) list has both lock pieces in the opening hand - 1 = 'guaranteed by turn 6' as the owner says
BLOCK_FLOOR = int(__import__('os').environ.get('BLOCK_FLOOR', '15'))   # chump / trade only when unblocked damage would leave us at this life or less
SHERA = os.environ.get('SHERA', '0') == '1'        # 29 Nov (owner): the Krenko player's alternate deck - She-Ra (Sisay, Weatherlight Captain), a turn-6 combo. ASSUMED list until the real one arrives
LISTS = ['B3_shera_sample' if SHERA else 'B3_krenko_mob_boss', 'B3_sephiroth_fabled_soldier', 'B3_yshtola_nights_blessed']
ROCK = {'Sol Ring': 2, 'Arcane Signet': 1, 'Ruby Medallion': 1, 'Jet Medallion': 1, 'Fellwar Stone': 1, 'Talisman of Dominance': 1, 'Talisman of Hierarchy': 1,
        'Talisman of Progress': 1, 'Thought Vessel': 1, 'Bontu\'s Monument': 1, 'Relic of Legends': 1, 'Patriar\'s Seal': 1, 'Skirk Prospector': 0,
        'Birds of Paradise': 1, 'Noble Hierarch': 1, 'Bloom Tender': 1, 'Ignoble Hierarch': 1, 'Delighted Halfling': 1, 'Faeburrow Elder': 2, 'Mana Vault': 3, 'Chrome Mox': 1, 'Mox Diamond': 1, 'Mox Amber': 1, 'Lotus Petal': 0, 'Deathrite Shaman': 1, 'Chromatic Lantern': 1, 'Talisman of Unity': 1, 'Talisman of Hierarchy': 1,   # She-Ra's mana (29 Nov)
        'Crypt Ghast': 2, 'Archaeomancer\'s Map': 0, 'Decanter of Endless Water': 1, 'Bender\'s Waterskin': 1, 'Black Market Connections': 1,
        'Esika, God of the Tree': 1, 'Kinnan, Bonder Prodigy': 1, 'Enduring Vitality': 1}   # She-Ra's other mana (30 Nov audit): Esika taps for one; Kinnan / Vitality ~ one more a turn
_LIST = {}
def deck_list(i):
    if i not in _LIST:
        out = []
        for line in open(DECKS + (LISTS[i] if isinstance(i, int) else i) + '.dck'):
            m = re.match(r'(\d+) (.+)', line.strip())
            if m: out += [m.group(2)] * int(m.group(1))
        _LIST[i] = out
    return _LIST[i]
def is_land(n): return n != '_answer' and 'Land' in card(n)['type']
def is_cre(n): return 'Creature' in card(n)['type'] and n != 'Purphoros, God of the Forge'

class Opp:
    """One opponent's threat board. bf: Counter of named non-token permanents; tok: creature tokens."""
    CMD = None; KEY = {}; FODDER = ()
    def __init__(s, pod, k, interaction):
        s.pod, s.g, s.k = pod, pod.g, k; s.rng = random.Random(pod.rng.random())
        lst = [c if c not in interaction else '_answer' for c in deck_list(getattr(s, 'LIST', None) or k) if c != s.CMD]     # answer slots are drawn from pod.py's own library: here they are blanks
        s.lib = list(lst); s.rng.shuffle(s.lib)
        s.hand = s.lib[:7]; s.lib = s.lib[7:]
        s.lands = 0; s.bf = collections.Counter(); s.tok = 0; s.sick_tok = 0; s.cmd_on = False; s.cmd_sick = False; s.tax = 0
        s.dead = False; s.life_gain = 0; s.replace_q = []; s.spent = 0; s.tapped_n = 0; s.fly_tok = 0
        if SHIFT < 0: s.lands += 1                      # fast pod: an extra land up front
        s.skip_drop = SHIFT > 0                         # slow pod: one missed land drop
    # ------------------------------------------------------------ helpers
    def on(s, n): return s.bf[n] > 0
    def mana(s):
        m = s.lands + sum(ROCK.get(n, 0) * q for n, q in s.bf.items()) + getattr(s, 'treasure', 0)
        rt = getattr(s, 'rock_T', None)                                 # Manglehorn: 'Artifacts your opponents control enter tapped' - a rock gives no mana the turn it enters
        return m - rt[1] if rt and rt[0] == (s.g.T, s.k) else m
    def generic(s, c):
        """Effects every opponent's card gets regardless of deck (29 Nov audit: these were drawn and cast for nothing):
        rituals (extra mana this turn), sacrifice-for-cards (a death: drain triggers), tribal tutors, Orcish Bowmasters."""
        g = s.g
        if c in RITUAL: s.spent -= max(0, RITUAL[c](s)); g.stats['opp_ritual'] += 1
        if c in SAC_DRAW and (s.tok or getattr(s, 'fod', 0)):
            if s.tok: s.tok -= 1
            else: s.fod -= 1
            if hasattr(s, 'died'): s.died(1)
            s.draw(SAC_DRAW[c]); g.stats['opp_sac_draw'] += 1
            if c == 'Deadly Dispute': s.treasure = getattr(s, 'treasure', 0) + 1
        if c in DRAWS: s.draw(DRAWS[c]); g.stats['opp_draw_spell'] += 1
        gy = getattr(s, 'gyc', [])
        if c in ('Reanimate', 'Unearth', 'Victimize') and gy:            # 30 Nov audit: reanimation was cast for nothing
            pool = sorted((x for x in gy if c != 'Unearth' or card(x)['mv'] <= 3), key=lambda x: -s.KEY.get(x, 0))
            sac_ok = c != 'Victimize' or s.tok > 0
            if pool and sac_ok:
                if c == 'Victimize': s.tok -= 1; s.died(1)
                for x in pool[:2 if c == 'Victimize' else 1]:
                    gy.remove(x); s.bf[x] += 1; g.stats['opp_reanimate'] += 1
                    if c == 'Reanimate': g.life[s.k] -= int(card(x)['mv'])
        if c == 'Diabolic Intent' and s.tok > 0:                          # sacrifice a creature: any card to hand (their best threat)
            s.tok -= 1; s.died(1); pool = sorted((x for x in s.lib if x in s.KEY), key=lambda x: -s.KEY[x])
            if pool: s.lib.remove(pool[0]); s.hand.append(pool[0]); g.stats['opp_tutor'] += 1
        if c in TRIBE_TUTOR:
            ty = TRIBE_TUTOR[c]; pool = sorted((x for x in s.lib if x in s.KEY and ty in card(x)['type']), key=lambda x: -s.KEY[x])
            if pool: s.lib.remove(pool[0]); s.hand.append(pool[0]); g.stats['opp_tribe_tutor'] += 1
        if c == 'Orcish Bowmasters':                                     # 1 damage to our weakest X/1 creature; an Army token
            x1 = [p for p in g.bf if g.is_cre_perm(p) and p.t + p.ctr <= 1 and 'indestructible' not in p.tags and not (g.pod and g.pod.shielded(p, 'B'))]
            if x1: g.leave(min(x1, key=lambda p: (p.name == g.cmd, p.p))); g.stats['bowmasters_killed'] += 1
            s.tok += 1
    def resolve(s, c):
        ty = card(c)['type']
        s.generic(c)
        if 'Instant' in ty or 'Sorcery' in ty: s.spell(c); return
        if 'Artifact' in ty and ROCK.get(c) and s.g.on('Manglehorn'):
            rt = getattr(s, 'rock_T', None); s.rock_T = ((s.g.T, s.k), (rt[1] if rt and rt[0] == (s.g.T, s.k) else 0) + ROCK[c]); s.g.stats['manglehorn_tapped'] += 1
        s.bf[c] += 1
        if is_cre(c): s.enters(c)
    def creatures(s): return sum(q for n, q in s.bf.items() if is_cre(n)) + s.tok + (1 if s.cmd_on else 0)
    def draw(s, n=1):
        for _ in range(n):
            if s.g.on('Spirit of the Labyrinth') and getattr(s, 'drawn_T', (-1, 0))[0] == s.g.T and s.drawn_T[1] >= 1: s.g.stats['labyrinth_stops'] += 1; return   # one card a turn
            s.drawn_T = (s.g.T, (s.drawn_T[1] + 1) if getattr(s, 'drawn_T', (-1, 0))[0] == s.g.T else 1)
            if s.lib: s.hand.append(s.lib.pop(0))
    def land_drop(s):
        if s.skip_drop and s.g.T == 3: s.skip_drop = False; return
        l = next((c for c in s.hand if is_land(c)), None)
        if l:
            s.hand.remove(l); s.lands += 1
            if (s.g.on('Archon of Emeria') or s.g.on('Thalia, Heretic Cathar')) and 'Basic' not in card(l)['type']: s.spent += 1; s.g.stats['archon_tapped_land'] += 1   # enters tapped: not usable this turn
    def cmd_cost(s): return int(card(s.CMD)['mv']) + s.tax + statue_tax(s.g)
    def cast_order(s, c):
        """Cheaper ramp first, then the key pieces, then the rest by mana value (biggest that fits)."""
        if c in ROCK and ROCK[c]: return (0, card(c)['mv'])
        return (1, -s.KEY.get(c, 0), -card(c)['mv'])
    def develop(s):
        """Main phase: land, commander, then spells that fit (one pass, biggest key first). Returns the cast cards."""
        s.spent += getattr(s, 'tapped_next', 0); s.tapped_next = 0
        s.land_drop(); m = s.mana() - s.spent - s.hold(); cast = []; m0 = m; tr0 = getattr(s, 'treasure', 0); s.spent = 0
        if s.replace_q and s.rng.random() < (0.2 if s.g.on('Aven Mindcensor') else 0.5):   # a removed piece comes back (tutor / recursion); Mindcensor: their searches see only the top four
            n = s.replace_q.pop(0)
            if n in s.lib: s.lib.remove(n); s.hand.append(n)
        if not s.cmd_on and m >= s.cmd_cost() and s.want_cmd() and not (s.pod.archon() and s.pod.cast_n[s.k] >= 1) and not s.g.on('Drannith Magistrate'):
            s.pod.cast_n[s.k] += 1
            m -= s.cmd_cost(); cast.append(s.CMD)
            if CTRTHR and s.pod.counter_threat(s, s.CMD): s.tax += 2                 # we countered their commander: back to the command zone, the next cast costs 2 more
            else: s.cmd_on = True; s.cmd_sick = True; s.enters(s.CMD)
            if s.cmd_on and POL == 'seb' and getattr(s, 'HANDI', False) and s.g.T <= 6 and not getattr(s, 'handicapped', False) and s.rng.random() < KHANDI:
                s.handicapped = True; s.cmd_on = False; s.tax += 2; s.g.stats['krenko_handicap'] += 1     # the table answers Krenko on sight
        for c in sorted([c for c in s.hand if c != '_answer' and not is_land(c)], key=s.cast_order):
            if getattr(s.g, 'hope_k', -1) == s.k and getattr(s.g, 'hope_T', -9) == s.g.T and 'Creature' not in card(c)['type']: continue   # Hope of Ghirapur
            mv = int(card(c)['mv']) + (1 if s.g.on('Thalia, Guardian of Thraben') and 'Creature' not in card(c)['type'] else 0) + statue_tax(s.g)    # Thalia's / God-Pharaoh's Statue's tax
            if mv > m or c not in s.hand: continue
            if s.pod.archon() and s.pod.cast_n[s.k] >= 1: break                 # Archon of Emeria / Eidolon: one spell each turn
            nc = ('Creature' not in card(c)['type']) if s.g.on('Deafening Silence') else ('Artifact' not in card(c)['type']) if s.g.on('Ethersworn Canonist') else False
            if nc and s.pod.noncre_n[s.k] >= 1: continue                         # Deafening Silence (noncreature) / Canonist (nonartifact): one a turn
            s.hand.remove(c); m -= mv; cast.append(c); s.pod.cast_n[s.k] += 1
            if not (CTRTHR and c in s.KEY and s.pod.counter_threat(s, c)): s.resolve(c)
            if nc or 'Creature' not in card(c)['type']: s.pod.noncre_n[s.k] += 1
            if 'Creature' not in card(c)['type'] and s.pod.noncre_n[s.k] == 1: s.pod.sentinel(s.k)
        if tr0:                                                           # Treasure is one-shot: sacrificed only for mana actually spent beyond lands and rocks (29 Nov audit: it was counted every turn, never used up)
            s.treasure = max(0, getattr(s, 'treasure', 0) - max(0, min(tr0, (m0 - m) - (m0 - tr0))))
        return cast
    def want_cmd(s): return True
    def hold(s):
        """Mana kept open for instant answers still in pod.py's hand for this opponent."""
        h = [v[3] for c in s.pod.hand[s.k] for v in [s.pod_cards()[c]] if v[4] == 'i']
        return min(h) if h else 0
    def pod_cards(s):
        import pod; return pod.CARDS
    def spell(s, c): pass
    def enters(s, c, n=1): pass
    # ------------------------------------------------------------ damage
    def hit_us(s, n, each=False):
        """n damage / life loss to us. Before every player has had turn FLOOR nobody may be eliminated: hold at 1."""
        g = s.g
        if n <= 0: return
        if not each and getattr(g, 'ring_safe', None) == g.T:          # The One Ring: protection from everything until our next turn - damage to us is prevented (each-opponent life loss is not damage)
            g.stats['ring_prevented'] += n; return
        if DMGUS != 1:                                                    # scaled pressure: fractions carried, so 2.5 x (1, 1) = 2 + 3
            x = n * DMGUS + getattr(g, 'dmg_frac', 0.0); n = int(x); g.dmg_frac = x - n
        if POLICY and (g.T < FLOOR or (g.T == FLOOR and g.seat < 4)): n = min(n, max(0, g.mylife - 1))
        g.mylife -= n; g.stats['opp_dmg_' + 'KSY'[s.k]] += n
    def hit_others(s, n):
        """The same damage to the other two opponents (each-opponent effects, or an attack pointed elsewhere)."""
        if not XDMG or n <= 0: return
        g = s.g
        for j in range(3):
            if j == s.k or g.life[j] <= 0: continue
            if POLICY and (g.T < FLOOR or (g.T == FLOOR and g.seat < 4)): g.life[j] = max(1, g.life[j] - n)
            else: g.life[j] -= n
    def each(s, n):
        """'Each opponent' damage / life loss: us and the two others."""
        s.hit_us(n, True); s.hit_others(n)
    def target(s, n):
        """Damage to one target opponent: us when the table points at us, else one of the others."""
        if s.pod.at_us(): s.hit_us(n)
        else: s.hit_others_one(n)
    def hit_others_one(s, n):
        if not XDMG: return
        g = s.g; al = [j for j in range(3) if j != s.k and g.life[j] > 0]
        if not al: return
        j = max(al, key=lambda j: g.life[j]); g.stats['xdmg_' + 'KSY'[s.k]] += n
        g.life[j] = max(1, g.life[j] - n) if POLICY and (g.T < FLOOR or (g.T == FLOOR and g.seat < 4)) else g.life[j] - n
    def atk_us(s):
        """Is this turn's attack pointed at us? Focus mode 0.6 (they still swing at whoever they can kill); otherwise 0.5 once we are the biggest threat, else about our share (1 in 4)."""
        p = ATK_ARCH if s.pod.arch else (ATK_THREAT if s.pod.threat() else ATK_BASE)
        return s.rng.random() < p
    def gain(s, n):
        if n > 0: s.g.life[s.k] += n
    # ------------------------------------------------------------ our answers land here
    def remove(s, n, exile=False):
        """One of our answers removes piece n (or the commander)."""
        g = s.g
        if n == s.CMD:
            if not s.cmd_on: return False
            s.cmd_on = False; s.tax += 2; g.stats['ans_cmd_' + 'KSY'[s.k]] += 1; s.died(1, own=True); return True
        if n == 'token':
            if s.tok <= 0: return False
            s.tok -= 1; s.died(1, own=True); return True
        if not s.on(n): return False
        s.bf[n] -= 1; g.stats['ans_' + n] += 1
        if is_cre(n): s.died(1, own=True)
        if s.rng.random() > min(1.0, ANSW): s.hand.append(n)             # 'answers worth less': a copy / tutor puts it straight back
        elif s.rng.random() < 0.25 * MUSTP: s.replace_q.append(n)        # it may come back later
        elif is_cre(n) and not exile: s.gyc = getattr(s, 'gyc', []) + [n]  # 30 Nov: their graveyard of creatures (reanimation targets)
        return True
    def wipe_creatures(s, survive=()):
        g = s.g; n = s.tok + (1 if s.cmd_on else 0) + sum(q for c, q in s.bf.items() if is_cre(c) and c not in survive)
        s.died(n, own=True)                                          # dies-triggers see everything that died at the same time (Zulaport, Sephiroth, Blood Artist included)
        s.tok = 0; s.sick_tok = 0
        if s.cmd_on: s.cmd_on = False; s.tax += 2
        for c in [c for c in s.bf if is_cre(c) and c not in survive]: s.bf[c] = 0
        g.stats['opp_wiped_' + 'KSY'[s.k]] += 1
    def died(s, n, own=True): pass
    def swing_us(s, n_atk, dmg, n_fly):
        """n_atk of this opponent's nontoken creatures (n_fly of them flying) attack us for dmg in all (avg power a each).
        Storm, Queen of Wakanda: 'whenever a creature with flying attacks you, Storm deals damage equal to her power to that creature' -
        a flier with toughness (~a) <= her power dies before blocks. Our untapped creatures block (flying / reach ones take the fliers first,
        then the ground); a blocked attacker deals us nothing; our blocker dies if a >= its toughness. Returns damage that got through."""
        g = s.g
        if n_atk <= 0 or dmg <= 0: return 0
        a = dmg / n_atk; mp = lambda p: g.mod.power(g, p) if getattr(g.mod, 'PERM_POWER', False) else g.mod.token_power(g, p)
        st = next((p for p in g.bf if p.name == 'Storm, Queen of Wakanda'), None)
        if st and n_fly and mp(st) >= a:
            fl = [c for c, q in s.bf.items() if q > 0 and is_cre(c) and 'Flying' in (card(c).get('kw') or [])]
            for c in fl[:n_fly]:
                k = s.bf[c]; s.bf[c] = 0; s.died(k, own=True); g.stats['storm_kills_flier'] += k
            killed = min(n_fly, sum(1 for _ in fl)); n_atk -= killed; n_fly -= killed; dmg = n_atk * a
            if n_atk <= 0: return 0
        cb = lambda p: g.is_cre_perm(p) and not p.tapped and (p.token or "can't block" not in g.text(p.name))
        kw = (lambda p: g.mod.kws(g, p)) if hasattr(g.mod, 'kws') else (lambda p: set())
        ours = sorted([p for p in g.bf if cb(p)], key=mp)
        air = [p for p in ours if kw(p) & {'flying', 'reach'}]; used = air[:n_fly]
        ground = [p for p in ours if p not in used][:n_atk - n_fly]
        blocked = len(used) + len(ground); g.stats['opp_atk_blocked'] += blocked
        for p in used + ground:
            if hasattr(g.mod, 'on_block'): g.mod.on_block(g, p)
            if a >= p.t + p.ctr and 'indestructible' not in p.tags and p.name != g.cmd and not (kw(p) & {'first strike', 'double strike'} and mp(p) >= a):
                g.leave(p); g.stats['opp_atk_blocker_dead'] += 1
        through = int(round((n_atk - blocked) * a)); s.hit_us(through); return through
    def fliers(s):
        """Untapped creatures able to block a flier: flying / reach cards on the board, plus flying tokens (Bitterblossom Faeries)."""
        n = sum(q for c, q in s.bf.items() if is_cre(c) and re.search(r'\b(Flying|Reach)\b', ' '.join(card(c).get('kw') or [])))
        return n + min(s.fly_tok, s.tok)
    def kill_block(s, pw, kws, att, dry=False, tough=None):
        """30 Nov: block to KILL our attacker (att, a Perm) with a nontoken creature whose power is at least its toughness, if that blocker
        survives or our attacker is not a token. First strike that kills the blocker first saves ours; indestructible attackers are never
        killed. Returns True if it blocked (no damage through)."""
        g = s.g
        if att is None or 'indestructible' in att.tags or {'flying', 'unblockable'} & set(kws) or 'menace' in kws: return False
        if max(0, s.creatures() - s.tapped_n - getattr(s, 'blocked_n', 0)) < 1: return False
        tough = att.t + att.ctr if tough is None else tough               # the module may give the real toughness (Equipment, Auras)
        def num(x):
            try: return int(x)
            except (TypeError, ValueError): return 0
        cands = [(s.KEY.get(n, 0), n) for n, q in s.bf.items() if q > 0 and is_cre(n) and num(card(n)['p']) >= tough > 0
                 and (pw < num(card(n)['t']) or (s.KEY.get(n, 0) < 5 and not att.token))]   # a key piece (combo, engine) only blocks if it survives
        if not cands: return False
        if dry: return True
        _, n = min(cands); bt = num(card(n)['t'])
        s.blocked_n = getattr(s, 'blocked_n', 0) + 1; g.stats['kill_block'] += 1
        fs = bool({'first strike', 'double strike'} & set(kws))
        if fs and pw >= bt: s.bf[n] -= 1; s.died(1, own=True); g.stats['kill_block_fs_saved'] += 1; return True
        if pw >= bt: s.bf[n] -= 1; s.died(1, own=True)
        if att in g.bf: g.leave(att); g.stats['kill_block_killed'] += 1
        return True
    def block(s, pw, kws, life):
        """Our attacker (power pw, keywords kws) comes at this opponent (at life). Real blockers: untapped creatures that did not attack last turn.
        A big hit is chumped with the cheapest body (a token first). Returns damage that gets through; a chump blocker dies (dies-triggers fire)."""
        if 'unblockable' in kws: return pw
        avail = max(0, s.creatures() - s.tapped_n - getattr(s, 'blocked_n', 0))
        if 'flying' in kws: avail = min(avail, s.fliers())
        need = 2 if 'menace' in kws else 1
        if avail < need: return pw
        worth = pw >= 5 or pw >= life / 3 or (s.tok >= 3 and pw >= 2)
        if not worth: return pw
        s.blocked_n = getattr(s, 'blocked_n', 0) + need; s.g.stats['real_chump'] += 1
        for _ in range(need):
            if s.tok > 0: s.tok -= 1; s.fly_tok = min(s.fly_tok, s.tok)
            else:
                cre = [(s.KEY.get(c, 0), c) for c, q in s.bf.items() if q > 0 and is_cre(c)]
                if cre: s.bf[min(cre)[1]] -= 1
                elif s.cmd_on: s.cmd_on = False; s.tax += 2
            s.died(1, own=True)
        return max(0, pw - need) if 'trample' in kws else 0
    def threats(s):
        """[(score, piece name or CMD or 'token', kinds that can hit it)] - kinds: creature, artifact, enchantment, planeswalker."""
        out = []
        if s.cmd_on: out.append((s.cmd_score(), s.CMD, ('creature',)))
        for n, q in s.bf.items():
            if q <= 0 or n not in s.KEY: continue
            ty = card(n)['type']; kinds = tuple(k for k in ('creature', 'artifact', 'enchantment', 'planeswalker') if k.capitalize() in ty)
            if n == 'Purphoros, God of the Forge': kinds = ('enchantment',)
            out.append((s.KEY[n] * s.live(n), n, kinds))
        return out
    def live(s, n): return 1.0
    def cmd_score(s): return 6.0
    def step(s):
        """Their whole turn. Called once per round after our turn."""
        if s.dead: return
        s.draw(1); s.sick_tok = 0; s.cmd_sick = False; s.tapped_n = 0     # untap step: last turn's attackers can block again
        cast = s.develop()
        s.pod.window(s)                                  # our instant-speed answers before their engines run (summoning-sick threats die first)
        s.engines()
    def engines(s): pass

# ===================================================================== Krenko
HASTE_K = ('Lightning Greaves', 'Swiftfoot Boots', 'Goblin Warchief', 'Goblin Chieftain', 'Rising of the Day', 'Howlsquad Heavy', 'Thousand-Year Elixir')
TOKENS_K = {'Siege-Gang Commander': 3, 'Mogg War Marshal': 1, 'Goblin Instigator': 1, 'Dragon Fodder': 2, 'Hordeling Outburst': 3, "Krenko's Command": 2,
            'Muxus, Goblin Grandee': 2, 'Goblin War Strike': 0}
class Krenko(Opp):
    HANDI = True                                       # POL=seb: the table answers Krenko on sight
    CMD = 'Krenko, Mob Boss'
    KEY = {'Purphoros, God of the Forge': 7, 'Impact Tremors': 5, 'Coat of Arms': 6, 'Thousand-Year Elixir': 4, 'Kiki-Jiki, Mirror Breaker': 5,
           'Krenko, Tin Street Kingpin': 5, 'Goblin Bombardment': 4, 'Shared Animosity': 3, 'General Kreat, the Boltbringer': 4, 'Pashalik Mons': 2,
           'Lightning Greaves': 3, 'Swiftfoot Boots': 3, 'Goblin Warchief': 2, 'Goblin Chieftain': 3, 'Goblin King': 3, 'Hobgoblin Bandit Lord': 3,
           'Legion Warboss': 2, 'Howlsquad Heavy': 3, 'Siege-Gang Commander': 2, 'Boggart Shenanigans': 2, 'Quest for the Goblin Lord': 2,
           'Rising of the Day': 3, 'Skullclamp': 2, 'Battle Hymn': 1, 'Muxus, Goblin Grandee': 2}
    def goblins(s): return s.tok + (1 if s.cmd_on else 0) + sum(q for n, q in s.bf.items() if 'Goblin' in card(n)['type'] and is_cre(n))
    def haste(s): return any(s.on(n) for n in HASTE_K)
    def live(s, n):
        if n in ('Coat of Arms', 'Shared Animosity', 'Goblin Bombardment'): return min(3.0, 0.5 + s.goblins() / 6)
        if n in ('Impact Tremors', 'Purphoros, God of the Forge', 'General Kreat, the Boltbringer'): return 1.5 if s.cmd_on else 1.0
        return 1.0
    def cmd_score(s): return 8.0 + min(6.0, s.goblins() / 3)
    def enters(s, c, n=1):
        per = (1 if s.on('Impact Tremors') else 0) * s.bf['Impact Tremors'] + 2 * s.bf['Purphoros, God of the Forge'] + s.bf['General Kreat, the Boltbringer']
        if per: s.each(per * n); s.g.stats['k_etb_dmg'] += per * n
        if c in TOKENS_K and c != 'token': s.tok += TOKENS_K[c]; s.sick_tok += TOKENS_K[c]; s.enters('token', TOKENS_K[c])
        if c == 'token' and s.on('Quest for the Goblin Lord'): s.quest = getattr(s, 'quest', 0) + n
    def spell(s, c):
        if c == 'Faithless Looting': s.loot(); s.loot_fb = True                # flashback available later
        if c in TOKENS_K: s.tok += TOKENS_K[c]; s.sick_tok += TOKENS_K[c]; s.enters('token', TOKENS_K[c])
    def loot(s):
        s.draw(2)
        for _ in range(2):
            bad = [c for c in s.hand if c == '_answer'] or ([c for c in s.hand if is_land(c)] if sum(1 for c in s.hand if is_land(c)) >= 2 or s.lands >= 5 else []) or sorted(s.hand, key=lambda c: s.KEY.get(c, 0) if c != '_answer' else -1)
            if bad: s.hand.remove(bad[0])
        s.g.stats['krenko_loot'] += 1
    def make(s, n):
        n = int(n)
        if n <= 0: return
        s.tok += n; s.sick_tok += n; s.enters('token', n)
    def died(s, n, own=True):
        if not own or n <= 0: return
        d = s.bf['Pashalik Mons'] + s.bf['Boggart Shenanigans']
        if d: s.target(d * n)
    def engines(s):
        g = s.g; m = max(0, s.mana() - 2)
        if getattr(s, 'loot_fb', False) and m >= 3 and not g.on('Soulless Jailer'): s.loot_fb = False; s.loot(); g.stats['krenko_flashback'] += 1   # Jailer: no casting from the graveyard
        # combat-step token makers
        s.make(s.bf['Legion Warboss'] + s.bf['Howlsquad Heavy'])
        lin = g.on('Linvala, Keeper of Silence') or s.CMD in g.named()   # Linvala: activated abilities of their creatures can't be activated; our Needle / Revoker naming Krenko
        if lin: g.stats['linvala_stops'] += 1
        if lin: pass
        elif s.on('Kiki-Jiki, Mirror Breaker') and s.on('Siege-Gang Commander'): s.make(4)            # a hasty Siege-Gang copy: itself + 3 tokens
        elif s.on('Kiki-Jiki, Mirror Breaker'): s.make(1)
        # Krenko activations
        if s.cmd_on and (not s.cmd_sick or s.haste()) and not lin and s.pod.stifle(s, s.goblins() >= 4): pass   # our Trickbind: the activation is countered, Krenko can't activate again this turn
        elif s.cmd_on and (not s.cmd_sick or s.haste()) and not lin:
            acts = 1 + (1 if s.on('Thousand-Year Elixir') and m >= 1 else 0)
            for _ in range(acts): s.make(s.goblins()); s.g.stats['krenko_acts'] += 1
        # attack: last turn's Goblins (+ haste)
        thc = g.on('Thalia, Heretic Cathar')                          # their creatures enter tapped: this turn's Goblins can't attack, and stay tapped through our turn
        atk = s.goblins() - (0 if s.haste() and not thc else s.sick_tok) - (1 if s.cmd_on else 0)
        if s.on('Krenko, Tin Street Kingpin'):
            s.kp = getattr(s, 'kp', 1) + 1; s.make(s.kp); atk += s.kp if s.haste() else 0
        if s.on('General Kreat, the Boltbringer') and atk > 0: s.make(1); atk += 1
        if thc: s.tapped_n = s.sick_tok
        if atk > 0 and g.T >= 3:
            s.tapped_n = atk + (s.sick_tok if thc else 0)
            pw = 1 + s.bf['Goblin King'] + s.bf['Goblin Chieftain'] + s.bf['Hobgoblin Bandit Lord'] + (2 if getattr(s, 'quest', 0) >= 5 else 0)
            if s.on('Coat of Arms'): pw += max(0, s.goblins() - 1)
            if s.on('Shared Animosity'): pw += max(0, atk - 1)
            if s.atk_us():
                cb = lambda p: g.is_cre_perm(p) and not p.tapped and (p.token or "can't block" not in g.text(p.name))     # Skrelv can't block
                bpow = lambda p: g.mod.power(g, p) if getattr(g.mod, 'PERM_POWER', False) else g.mod.token_power(g, p)
                gt = 1 + s.bf['Goblin King'] + s.bf['Goblin Chieftain'] + s.bf['Hobgoblin Bandit Lord'] + (max(0, s.goblins() - 1) if s.on('Coat of Arms') else 0)   # a Goblin's toughness
                kwf = lambda p: g.mod.kws(g, p) if hasattr(g.mod, 'kws') else set()
                fs_kill = lambda p: bool(kwf(p) & {'first strike', 'double strike'}) and bpow(p) >= gt
                safe = lambda p: 'indestructible' in p.tags or pw < p.t + p.ctr or fs_kill(p)
                # 29 Nov audit: we blocked with EVERY untapped creature, chumping at 38 life, and our commander blocked and never died.
                # Now: blockers that survive always block; a block where ours dies (chump or trade) only while the unblocked Goblins would
                # take us to BLOCK_FLOOR or below - tokens first, then trades, cheapest first. The commander never chumps.
                cand = sorted([p for p in g.bf if cb(p)], key=bpow)
                blockers = [p for p in cand if safe(p)][:atk]
                rest = sorted([p for p in cand if not safe(p) and p.name != g.cmd], key=lambda p: (not p.token, bpow(p) < gt, bpow(p)))
                while rest and len(blockers) < atk and (atk - len(blockers)) * pw >= g.mylife - BLOCK_FLOOR: blockers.append(rest.pop(0)); g.stats['pressure_block'] += 1
                blk = len(blockers); through = max(0, atk - blk); killed = 0
                for p in blockers:
                    if hasattr(g.mod, 'on_block'): g.mod.on_block(g, p)
                    if bpow(p) >= gt: killed += 1                                  # our blocker kills the Goblin it blocks (damage is simultaneous)
                    if fs_kill(p): g.stats['fs_block_saved'] += 1; continue      # first strike: it kills the Goblin first
                    if not safe(p): g.leave(p); g.stats['goblin_blocked_dead'] += 1
                if killed: s.tok = max(0, s.tok - killed); s.tapped_n = max(0, s.tapped_n - killed); s.died(killed); g.stats['goblin_killed_by_block'] += killed
                s.hit_us(through * pw); g.stats['k_combat_us'] += through * pw
            else:
                s.hit_others_one(max(0, atk - 3) * pw)                  # the other players chump with ~3 bodies
        # Goblin Bombardment: sacrifice the team if that finishes us
        if s.on('Goblin Bombardment') and s.goblins() >= g.mylife and s.pod.at_us(): s.hit_us(s.goblins()); s.tok = 0; g.stats['k_bomb'] += 1
        if s.on('Hobgoblin Bandit Lord') and s.pod.at_us(): s.hit_us(min(8, s.sick_tok))

# ===================================================================== Sephiroth
DRAIN_EACH = ('Zulaport Cutthroat', 'Bastion of Remembrance', 'Marionette Apprentice', 'Syr Konrad, the Grim')
OUTLET_S = ('Viscera Seer', 'Carrion Feeder', "Ashnod's Altar", 'Phyrexian Altar', 'Yawgmoth, Thran Physician', 'Warren Soultrader', 'Ayara, First of Locthwain')
FLY_S = ('Bitterblossom', 'Bitterbloom Bearer')     # their tokens are flying Faeries
FOD_S = {'Bitterblossom': 1, 'Bitterbloom Bearer': 1, 'Dreadhorde Invasion': 1, 'Ophiomancer': 1, 'Jadar, Ghoulcaller of Nephalia': 1}
RECUR_S = ('Bloodghast', 'Gravecrawler', 'Reassembling Skeleton', 'Nether Traitor', 'Nine-Lives Familiar', 'Forsaken Miner')
ZOMBIE_S = ('Gravecrawler', 'Gray Merchant of Asphodel', 'Jadar, Ghoulcaller of Nephalia', 'Dreadhorde Invasion')   # Jadar / Dreadhorde make Zombie tokens
class Sephiroth(Opp):
    CMD = 'Sephiroth, Fabled SOLDIER'
    KEY = {'Phyrexian Altar': 6, "Ashnod's Altar": 4, 'Zulaport Cutthroat': 4, 'Bastion of Remembrance': 4, 'Syr Konrad, the Grim': 5, 'Blood Artist': 3,
           'Drivnod, Carnage Dominus': 5, 'Yawgmoth, Thran Physician': 5, 'Gravecrawler': 3, 'Pitiless Plunderer': 4, 'Reassembling Skeleton': 2,
           'Marionette Apprentice': 3, 'Bitterblossom': 3, "Bolas's Citadel": 5, 'Viscera Seer': 2, 'Carrion Feeder': 2, 'Ophiomancer': 2,
           'Jadar, Ghoulcaller of Nephalia': 2, 'Endrek Sahr, Master Breeder': 3, 'Ayara, First of Locthwain': 3, 'Gray Merchant of Asphodel': 1,
           'Dreadhorde Invasion': 2, 'Skullclamp': 3, 'Warren Soultrader': 2, 'Braids, Arisen Nightmare': 3, 'Black Market Connections': 2}
    def __init__(s, *a):
        super().__init__(*a); s.emblem = False
    @property
    def fod(s): return s.tok
    @fod.setter
    def fod(s, v): s.tok = v
    def drains_each(s): return sum(s.bf[n] for n in DRAIN_EACH)
    def mult(s): return 2 if s.on('Drivnod, Carnage Dominus') else 1
    def outlet(s):
        lin = s.g.on('Linvala, Keeper of Silence') or (SHERA and s.pod.opp and s.pod.opp[0].on('Drana and Linvala'))   # Linvala (ours) / She-Ra's Drana and Linvala shut off creature sac outlets (Viscera Seer, Carrion Feeder, Yawgmoth...); Altars still work
        return any(s.on(n) for n in OUTLET_S if not (lin and is_cre(n)))
    def cmd_score(s): return 6.0 + 2 * s.outlet()
    def live(s, n):
        if n in ('Phyrexian Altar', 'Gravecrawler') and s.on('Gravecrawler') + s.on('Phyrexian Altar') >= 1: return 2.0 if s.on('Gravecrawler') and s.on('Phyrexian Altar') else 1.3
        if n in ("Ashnod's Altar", 'Reassembling Skeleton', 'Pitiless Plunderer') and sum(s.on(x) for x in ("Ashnod's Altar", 'Reassembling Skeleton', 'Pitiless Plunderer')) >= 2: return 2.0
        if n in DRAIN_EACH or n == 'Blood Artist': return 1.0 + 0.3 * s.outlet()
        return 1.0
    def enters(s, c, n=1):
        if s.on('Ayara, First of Locthwain') and is_cre(c) and 'B' in (card(c)['ci'] or ''): s.each(n); s.gain(2 * n)
        if c == 'Gray Merchant of Asphodel':
            dev = sum(q * len(re.findall(r'\{B', card(x)['cost'] or '')) for x, q in s.bf.items()) + (1 if s.cmd_on else 0)
            s.each(dev); s.gain(2 * dev)
        if c == 'Bastion of Remembrance': s.fod += 1
        if c == 'Marionette Apprentice': s.fod += 1
        if s.on('Endrek Sahr, Master Breeder') and is_cre(c): s.fod += int(card(c)['mv'])
    def died(s, n, own=True):
        """n creatures died (own = theirs). Every death drains."""
        if n <= 0: return
        each = (s.drains_each() if own else s.bf['Syr Konrad, the Grim']) * s.mult()
        tgt = ((1 if s.cmd_on else 0) + (1 if s.emblem else 0) + s.bf['Blood Artist']) * (s.mult() if own else 1)
        for _ in range(int(n)):
            if each: s.each(each); s.gain(2 * each)
            if tgt: s.target(tgt); s.gain(tgt)
        if s.cmd_on and n >= 4 and not s.emblem: s.emblem = True; s.g.stats['seph_emblem'] += 1
    def loop(s):
        """3-card loops (allowed in the pod: not 2-card) with any drainer: the table is drained out."""
        drain = s.drains_each() or s.cmd_on or s.on('Blood Artist')
        if s.g.on('Soulless Jailer'): return False                      # Jailer: permanent cards in graveyards can't enter - Gravecrawler / Skeleton can't come back
        a = s.on('Gravecrawler') and s.on('Phyrexian Altar') and (s.fod and any(s.on(z) for z in ZOMBIE_S[1:]) or s.on('Gray Merchant of Asphodel'))
        b = s.on('Reassembling Skeleton') and s.on("Ashnod's Altar") and s.on('Pitiless Plunderer')
        return drain and (a or b)
    def engines(s):
        g = s.g
        s.fod += sum(s.bf[n] * v for n, v in FOD_S.items()); s.fly_tok += sum(s.bf[n] for n in FLY_S)
        if s.on('Bitterblossom'): s.gain(-1)
        if s.loop() and g.T >= 3:
            g.stats['seph_loop'] += 1; s.each(200); return
        if s.outlet():
            recur = 0 if g.on('Soulless Jailer') else sum(s.bf[n] for n in RECUR_S)      # recursive bodies come back every turn (not past Soulless Jailer)
            deaths = s.fod + recur + (1 if s.cmd_on and s.creatures() >= 2 else 0)
            if deaths:
                s.fod = 0; s.died(deaths)
                s.draw(min(4, 2 * deaths * s.bf['Skullclamp']) + s.bf['Morbid Opportunist'] + (1 if s.cmd_on else 0))
                if s.on('Pitiless Plunderer'): s.treasure = min(3, getattr(s, 'treasure', 0) + deaths)
                if s.on('Yawgmoth, Thran Physician'):                     # -1/-1 counters on our X/1s
                    for _ in range(min(deaths, 3)):
                        x1 = [p for p in g.bf if g.is_cre_perm(p) and p.t + p.ctr <= 1 and 'indestructible' not in p.tags and p.name != g.cmd]
                        if x1: g.leave(x1[0]); g.stats['yawg_killed'] += 1; s.died(1, own=False)
        if s.on("Bolas's Citadel"): s.draw(1)
        atk = s.creatures() - s.tok
        if atk >= 2:                                                  # small attacks with the fliers / zombies - at us or at another player
            s.tapped_n = atk
            nf = sum(q for c, q in s.bf.items() if q > 0 and is_cre(c) and 'Flying' in (card(c).get('kw') or []))
            if s.atk_us(): s.swing_us(atk, atk, min(nf, atk))           # 1 damage each (fliers / zombies), blockable
            else: s.hit_others_one(atk)
    def spell(s, c):
        if c == 'Exsanguinate': x = max(0, s.mana() - 2); s.each(x); s.gain(3 * x)

# ===================================================================== Y'shtola
class Yshtola(Opp):
    CMD = "Y'shtola, Night's Blessed"
    KEY = {"Bolas's Citadel": 6, 'Teferi, Time Raveler': 6, 'Propaganda': 2, 'Ghostly Prison': 2, 'Bloodchief Ascension': 3, 'Archmage Emeritus': 2,
           'Vito, Thorn of the Dusk Rose': 3, 'Curiosity': 1, 'Ophidian Eye': 1, 'Black Market Connections': 2, 'Authority of the Consuls': 2,
           'Emet-Selch of the Third Seat': 3, 'Alisaie Leveilleur': 2, 'Alphinaud Leveilleur': 2, 'Delney, Streetwise Lookout': 2, 'Kambal, Consul of Allocation': 2}
    def cmd_score(s): return 7.0
    def big(s, c): return 'Creature' not in card(c)['type'] and card(c)['mv'] >= 3 and not is_land(c)
    # Card flow (27 Nov, Forge calibration: the model's Y'shtola drew exactly one card a turn and cast ~60% of the spells she casts in
    # Forge with her real list; her damage triggers before our turn 7 were 0.53 a game against Forge's 1.65). YCARDS=0 turns it off.
    def lose(s, n): s.g.life[s.k] -= n                                   # her own life payments (gain() ignores negatives)
    def ydraw(s, n, why):
        if not YCARDS or n <= 0: return
        s.draw(n); s.g.stats['y_draw_' + why] += n
    def trigger(s, c):
        """Every spell she casts (her turn, or an answer from pod.py): Y'shtola's ping, magecraft, Alphinaud, Wizard tokens."""
        ty = card(c)['type']
        if s.cmd_on and s.big(c): s.each(2); s.gain(2); s.g.stats['yshtola_trig'] += 1
        if not YCARDS: return
        if 'Creature' not in ty and getattr(s, 'wiz', 0): s.each(s.wiz); s.g.stats['y_wizard_dmg'] += s.wiz   # Wizard tokens: 1 to each opponent per noncreature spell
        if ('Instant' in ty or 'Sorcery' in ty) and s.on('Archmage Emeritus'): s.ydraw(s.bf['Archmage Emeritus'], 'archmage')
        s.ncast = (s.ncast + 1) if getattr(s, 'ncast_T', None) == (s.g.T, s.pod_turn()) else 1; s.ncast_T = (s.g.T, s.pod_turn())
        if s.ncast == 2 and s.on('Alphinaud Leveilleur'): s.ydraw(1, 'alphinaud')
    def pod_turn(s): return getattr(s.pod, 'cur_k', -1)
    def resolve(s, c):
        s.trigger(c); super().resolve(c)
        if YCARDS and c in ('Baleful Strix', 'Tataru Taru'): s.ydraw(1, 'etb')
    def spell(s, c):
        if c == 'Exsanguinate': x = max(0, s.mana() - 2); s.each(x); s.gain(3 * x)
        if not YCARDS: return
        if c == 'Risky Shortcut': s.ydraw(2, 'spell'); s.each(2); s.lose(2)
        if c == 'Circle of Power': s.ydraw(2, 'spell'); s.lose(2); s.wiz = getattr(s, 'wiz', 0) + 1
        if c == 'Transpose': s.ydraw(1, 'spell'); s.discard_worst(); s.lose(1); s.wiz = getattr(s, 'wiz', 0) + 1
        if c == 'Frantic Search': s.ydraw(2, 'spell'); s.discard_worst(); s.discard_worst()
        if c == 'Syphon Mind':                                           # each other player discards: we lose a card (a land first), she draws for each
            g = s.g; n = 1 + sum(1 for j in range(3) if j != s.k and g.life[j] > 0)
            if g.hand:
                x = next((h for h in g.hand if g.is_land(h)), g.hand[-1]); g.hand.remove(x); g.gy.append(x); g.stats['y_syphon_discard'] += 1
            s.ydraw(n, 'spell')
    def discard_worst(s):
        """Discard: the extra land if she has 2+ in hand, else the cheapest spell."""
        if not s.hand: return
        ls = [c for c in s.hand if is_land(c)]
        x = ls[0] if len(ls) >= 2 else min(s.hand, key=lambda c: (c == '_answer', card(c)['mv'] if c != '_answer' else 99))
        s.hand.remove(x)
    def end_draw(s, lost):
        """'At the beginning of each end step, if a player lost 4 or more life this turn, you draw a card.' lost: life lost per player this turn."""
        if YCARDS and s.cmd_on and not s.dead and max(lost, default=0) >= 4: s.ydraw(1, 'end_step')
    def develop(s):
        if YCARDS and s.on('Black Market Connections') and s.g.life[s.k] > 12: s.ydraw(s.bf['Black Market Connections'], 'bmc'); s.lose(2)   # Buy Information (its Treasure mode is the ROCK value)
        cast = super().develop()
        if s.on("Bolas's Citadel") and s.lib and s.g.life[s.k] > 15:
            c = s.lib[0]
            if c != '_answer' and not is_land(c): s.lib.pop(0); s.resolve(c); s.gain(-int(card(c)['mv']))
        return cast
    def engines(s):
        if s.on('Bloodchief Ascension') and s.g.T >= 6: s.each(2); s.gain(2)
        atk = sum(q * (int(card(n)['p'] or 0) if str(card(n)['p'] or '0').isdigit() else 1) for n, q in s.bf.items() if is_cre(n)) + (2 if s.cmd_on else 0)
        if atk >= 2 and s.g.T >= 4:                                   # Y'shtola's creatures swing too (vigilance: she still holds up answers)
            if s.atk_us():
                n = sum(q for c, q in s.bf.items() if q > 0 and is_cre(c)) + (1 if s.cmd_on else 0)
                nf = sum(q for c, q in s.bf.items() if q > 0 and is_cre(c) and 'Flying' in (card(c).get('kw') or []))
                got = s.swing_us(max(1, n), atk, min(nf, n))
            else: s.hit_others_one(atk); got = atk
            if YCARDS and got:                                           # Curiosity / Ophidian Eye / Helm of the Ghastlord: the enchanted creature connected
                s.ydraw(sum(s.bf[a] for a in ('Curiosity', 'Ophidian Eye', 'Helm of the Ghastlord')), 'aura')


# ===================================================================== She-Ra (Sisay, Weatherlight Captain) - EDHREC sample list and its Spellbook combos
DRANA = 'Drana and Linvala'
# 29 Nov: the owner's friend's list is not shared; sample = EDHREC's She-Ra 'combo' average deck (837 decks; research/shera/) plus Drana and Linvala
# (in the owner's photos). Its combos, from Commander Spellbook (find-my-combos on that list):
ACTIVATORS = {'Emiel the Blessed', 'Ioreth of the Healing House', 'Marvin, Murderous Mimic', 'Aminatou, the Fateshifter', 'Nicol Bolas, Dragon-God'}   # pieces whose (non-mana) activated ability the line uses
def name_choice(g):
    """What our Needle / Revoker names (30 Nov): against She-Ra the activation piece that blocks the most of her lines, weighted by how close each
    line is; else Krenko (his token ability); else None."""
    if not g.pod or not getattr(g.pod, 'opp', None): return None
    for o in g.pod.opp:
        if isinstance(o, Shera) and not o.dead:
            sc = {}
            for p, r in LINES:
                miss = sum(1 for n in p if not o.on(n))
                for n in p & ACTIVATORS: sc[n] = sc.get(n, 0) + 1.0 / (1 + miss)
            if sc: return max(sorted(sc), key=lambda n: sc[n])
    for o in g.pod.opp:
        if isinstance(o, Krenko) and not o.dead: return o.CMD
    return None
LINES = [  # (pieces, result) - result 'win': kills / exiles the table; 'mana': infinite mana - with She-Ra out she fetches every legendary: counted as the win
    ({'Derevi, Empyrial Tactician', 'Emiel the Blessed', 'Bloom Tender'}, 'mana'),
    ({'Derevi, Empyrial Tactician', 'Emiel the Blessed', 'Faeburrow Elder'}, 'mana'),
    ({'Derevi, Empyrial Tactician', 'Emiel the Blessed', 'Selvala, Heart of the Wilds'}, 'mana'),
    ({'Derevi, Empyrial Tactician', 'Emiel the Blessed', "Gaea's Cradle"}, 'mana'),
    ({'Selvala, Heart of the Wilds', 'Emiel the Blessed', 'Tyvar, Jubilant Brawler'}, 'mana'),
    ({'Marvin, Murderous Mimic', 'Ioreth of the Healing House'}, 'mana'),
    ({'Aminatou, the Fateshifter', 'Nicol Bolas, Dragon-God', 'Oath of Teferi'}, 'win'),
]
PIECES = set().union(*[p for p, _ in LINES])
TUT_HAND = {'Demonic Tutor': 'any', "Green Sun's Zenith": 'creature'}
TUT_TOP = {'Enlightened Tutor': 'artenc', 'Vampiric Tutor': 'any'}
TUT_FIELD = {'Chord of Calling': 'creature', 'Finale of Devastation': 'creature', "Nature's Rhythm": 'creature'}   # Nature's Rhythm: a creature card onto the battlefield (30 Nov audit)      # put onto the battlefield
class Shera(Opp):
    """She-Ra, Princess of Power (Oracle: Sisay, Weatherlight Captain): {W}{U}{B}{R}{G} - a legendary permanent with mana value less than her power
    (2 + colours among her other legendaries) onto the battlefield. She assembles one of the Spellbook lines above (draws, tutors, her own fetch);
    a live line wins on her turn from turn 6 (house rule). Infinite-mana lines need She-Ra on the battlefield (she then fetches the rest)."""
    CMD = 'Sisay, Weatherlight Captain'; LIST = 'B3_shera_sample'
    KEY = dict({n: 8 for n in PIECES}, **{DRANA: 9, 'Teferi, Time Raveler': 5, 'Rhystic Study': 4, 'Smothering Tithe': 4})
    def __init__(s, *a):
        super().__init__(*a)
        if s.rng.random() < SHERA_GUAR:                                   # world: her real list finds a line early (its pieces start in her opening hand)
            line = sorted(LINES, key=lambda l: (l[1] != 'mana', len(l[0])))[s.rng.randrange(5)][0]
            for n in sorted(line):                                        # sorted: set order changes with Python's hash seed (29 Nov audit)
                if n in s.lib:
                    s.lib.remove(n); j = next((i for i, c in enumerate(s.hand) if not is_land(c) and c not in PIECES), None)
                    if j is not None: s.lib.append(s.hand.pop(j))
                    s.hand.append(n)
            s.g.stats['shera_guaranteed'] += 1
    def hold(s): return 0                                                  # a combo deck taps out for its pieces
    def cmd_score(s): return 7.0 + (3.0 if len(s.missing()) <= 1 else 0.0)
    def legends_colours(s):
        cols = set()
        for n, q in s.bf.items():
            if q > 0 and 'Legendary' in card(n)['type'] and not is_land(n): cols |= set(card(n)['ci'])
        return cols
    def power(s): return 2 + len(s.legends_colours())
    def have(s, n): return s.on(n)
    def line_status(s):
        """(missing pieces, result) for each line, closest first."""
        out = []
        for p, r in LINES:
            m = [n for n in sorted(p) if not s.have(n)]
            out.append((len(m) + (0.5 if r == 'mana' and not s.cmd_on else 0), m, r))
        return sorted(out, key=lambda x: x[0])
    def missing(s):
        st = s.line_status()
        held = [x for x in st if all(n in s.hand or s.on(n) for n in x[1])]    # a line she can finish from hand
        return (held or st)[0][1]
    def combo_live(s):
        nm = s.g.named()
        for p, r in LINES:
            if any(n in nm for n in p if n in ACTIVATORS): continue          # 30 Nov: our Pithing Needle / Phyrexian Revoker names a piece whose activation the loop needs
            if all(s.on(n) for n in sorted(p)) and (r == 'win' or s.cmd_on): return True
        return False
    def live_lock(s): return s.combo_live()
    def spell(s, c):
        if c in TUT_HAND or c in TUT_TOP or c in TUT_FIELD: s.tutor(c)
    def fits(s, n, kind):
        ty = card(n)['type']
        return kind == 'any' or (kind == 'creature' and 'Creature' in ty) or (kind == 'artenc' and ('Artifact' in ty or 'Enchantment' in ty))
    def tutor(s, c):
        kind = TUT_HAND.get(c) or TUT_TOP.get(c) or TUT_FIELD.get(c)
        pick = next((n for n in s.missing() if n in s.lib and s.fits(n, kind)), None)
        if not pick: return
        s.lib.remove(pick); s.g.stats['shera_tutor'] += 1
        if c in TUT_TOP: s.lib.insert(0, pick)
        elif c in TUT_FIELD: s.resolve(pick)
        else: s.hand.append(pick)
    def resolve(s, c):
        if is_land(c): s.lands += 1; s.bf[c] += 1; return
        super().resolve(c)
    def land_drop(s):
        if "Gaea's Cradle" in s.hand and "Gaea's Cradle" in s.missing(): s.hand.remove("Gaea's Cradle"); s.bf["Gaea's Cradle"] += 1; s.lands += 1; return
        super().land_drop()
    def cast_order(s, c):
        if c in s.missing(): return (-1, -card(c)['mv'])
        if c in TUT_HAND or c in TUT_TOP or c in TUT_FIELD: return (-1, 0)
        return super().cast_order(c)
    def engines(s):
        g = s.g
        m = s.mana() - s.spent
        if s.cmd_on and not s.cmd_sick and m >= 5 and not g.on('Linvala, Keeper of Silence'):
            pick = next((n for n in s.missing() if n in s.lib and 'Legendary' in card(n)['type'] and card(n)['mv'] < s.power()), None)
            if pick: s.spent += 5; s.lib.remove(pick); g.stats['shera_fetch'] += 1; s.resolve(pick)
        if s.combo_live():
            g.stats['shera_lock_live'] += 1
            if g.T >= 6 and not g.dead():
                line = next(p for p, r in LINES if all(s.on(n) for n in sorted(p)) and (r == 'win' or s.cmd_on))
                if s.pod.answer_combo(s, sorted(line)): return                  # we answered in the window (a piece removed, or the activation stifled)
                g.stats['shera_lock_win'] += 1; g.mylife = 0                    # her combo wins: counted as the table's loss

RITUAL = {'Elvish Spirit Guide': lambda o: 1, 'Dark Ritual': lambda o: 2, 'Culling the Weak': lambda o: 3 if (o.tok or getattr(o, 'fod', 0)) else 0, 'Brightstone Ritual': lambda o: o.creatures() - 1,
          "Jeska's Will": lambda o: min(len(o.hand), 6) - 3}
SAC_DRAW = {'Village Rites': 2, 'Deadly Dispute': 2}
DRAWS = {'Thrill of Possibility': 1, 'Dig Through Time': 2}   # net cards (Thrill discards one; Dig keeps two of seven) - 30 Nov audit: cast for nothing
TRIBE_TUTOR = {'Goblin Matron': 'Goblin', 'Goblin Recruiter': 'Goblin'}
ENGINES = [Shera if SHERA else Krenko, Sephiroth, Yshtola]

# ===================================================================== our side
TYPE_RX = {'creature': r'creature', 'artifact': r'artifact', 'enchantment': r'enchantment', 'planeswalker': r'planeswalker'}
def statue_tax(g):
    """God-Pharaoh's Statue (ours, or a copy of it): spells our opponents cast cost {2} more, each."""
    return 2 * sum(1 for p in g.bf if p.name == "God-Pharaoh's Statue" or "as:God-Pharaoh's Statue" in p.tags)
def kinds_of(text):
    """Which permanent kinds a removal text can target (the words after 'target', up to the end of that sentence)."""
    t = re.sub(r'\([^)]*\)', '', text.lower())
    if re.search(r'target (nonland |nonbasic )?permanent|target nonland, nontoken permanent', t): return {'creature', 'artifact', 'enchantment', 'planeswalker'}
    out = set()
    for m in re.finditer(r'(destroy|exile|return|put|tap) (up to (one|two|three) )?(other )?target ([^.]*)', t):
        seg = m.group(5)
        for k, rx in TYPE_RX.items():
            if re.search(rx, seg): out.add(k)
    if re.search(r'deals? ([3-9]|x) damage to (any target|target creature)', t): out.add('creature')
    if not out and re.search(r'exile that creature', t): out.add('creature')
    return out
