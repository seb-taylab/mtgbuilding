"""Generic pilot: land drops, commander, priority casting, generic ramp/draw spells, simple combat."""
import re, os
from core import card, pips, Perm, ctl, SILENCE

WORD = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}

LANDWORD = re.compile(r'\b(land|forest|plains|island|mountain|swamp|basic)\b')
EXTRA_LAND = re.compile(r'you may play an additional land this turn', re.I)
HARM = re.compile(r'^Harmonize (\{[^}\n]*\}(?:\{[^}\n]*\})*)', re.M)
STOP = {'or', 'and', 'a', 'an', 'with', 'mana', 'value', 'the', 'white', 'blue', 'black', 'red', 'green', 'colorless', 'multicolored', 'nonland', 'noncreature', 'nonlegendary', 'legendary', 'basic', 'permanent', 'card', 'cards', 'different', 'named', 'one', 'two', 'up', 'to', 'of', 'other', 'any', 'number', 'historic', 'snow', 'instant', 'sorcery', 'creature', 'artifact', 'enchantment', 'land', 'planeswalker'}
BLKREAL = os.environ.get('BLKREAL', '1') == '1'   # 29 Nov: our attacks are blocked by the pod's real untapped creatures (0 = old abstract 0-3 blockers)
class Base:
    CMD_EARLY = True          # cast commander as soon as possible
    HOLD = set()              # cards never cast proactively (held as protection / combo spares)
    def setup(s, g): pass
    def keep(s, g, hand):
        """Smart keep: 2-5 lands AND at least 3 mana sources counting cheap rocks/dorks, plus at least one spell castable by turn 2."""
        lands = [c for c in hand if g.is_land(c)]; nl = len(lands)
        rocks = sum(1 for c in hand if not g.is_land(c) and card(c)['mv'] <= 2 and (g.producer(c) or c in ('Lotus Petal',)))
        early = sum(1 for c in hand if not g.is_land(c) and card(c)['mv'] <= 2)
        if nl < 2 and not (nl == 1 and rocks >= 2): return False
        if nl > 5: return False
        return nl + rocks >= 3 and (early >= 1 or nl >= 4)
    def extra_drops(s, g): return 0
    # -------- classification --------
    def is_ramp(s, g, c):
        t = g.text(c)
        return bool(re.search(r'search your library for [^.]*land card[^.]*onto the battlefield', t, re.I)) or \
               (g.producer(c) is not None and card(c)['mv'] <= 4) or c in ('Lotus Petal',)
    def draw_n(s, g, c):
        """Net cards gained by casting this instant or sorcery: what you draw minus what you discard or put back.
        A draw for an opponent (Wheel and Deal), a draw granted to a creature, a delayed or opponent-chosen draw counts less or not at all."""
        if 'Instant' not in card(c)['type'] and 'Sorcery' not in card(c)['type']: return 0
        t = re.sub(r'"[^"]*"', '', g.text(c))
        t = re.sub(r'\([^)]*\)', '', t)                                           # reminder text
        t = re.sub(r'(?im)^\s*(\w+)?cycling\b.*$', '', t)                         # cycling is a different use of the card, not extra cards
        t = re.sub(r'(whenever|when|if)[^.]*deals combat damage[^.]*\.', '', t, flags=re.I)
        if re.search(r'each player', t, re.I): return 0        # symmetric wheels / votes are not free cards
        num = lambda w: WORD.get(w.lower(), int(w) if w.isdigit() else 1)
        if re.search(r'roll a d20', t, re.I):                    # d20 outcomes are alternatives: count the common one (1-9)
            t = re.sub(r'\n\d+\s*[—-]\s*\d*\s*\n(?!1\s*[—-]).*', '', '\n'.join(re.split(r'\n(?=\d+\s*[—-])', t)[:2]), flags=re.S)
        net = 0.0; drew = False; base_draw = 0.0
        for sent in re.split(r'(?<=[.])\s+|\n', t):
            m = re.search(r'\bdraw (a|an|one|two|three|four|five|six|seven|\d+) cards? instead|instead[^.]*\bdraw (a|an|one|two|three|four|five|six|seven|\d+) cards?', sent, re.I)
            if re.match(r'\s*otherwise', sent, re.I): continue      # "Otherwise, draw N": the other branch of the same choice
            if m:                                               # "If <condition>, draw N instead": an alternative, not extra cards
                k = num(m.group(1) or m.group(2)); w = 0.5 if re.search(r'kicked|landfall|had a land enter', sent, re.I) else 0.0
                net += max(0.0, k - base_draw) * w; drew = True; continue
            if re.search(r'opponent|target player|that player', sent, re.I) and not re.search(r'^\s*(then )?draw', sent, re.I) and not re.search(r'if (they|no player)[^,]*, (you )?draw', sent, re.I): continue
            for m in re.finditer(r'\bdraw (a|an|one|two|three|four|five|six|seven|\d+) cards?', sent, re.I):
                k = num(m.group(1))
                if re.search(r'at the beginning of the next|next turn', sent, re.I): k *= 0.6        # delayed (Library of Lat-Nam)
                if re.search(r'if (they|no player)', sent, re.I): k *= 0.6                         # the opponent chooses (Distant Memories)
                net += k; drew = True; base_draw = k
            for m in re.finditer(r'discard (a|an|one|two|three|four|five|\d+) cards?', sent, re.I):
                if re.search(r'unless', sent, re.I): net -= num(m.group(1)) * 0.5
                else: net -= num(m.group(1)) + (0.5 if 'at random' in sent else 0)
            for m in re.finditer(r'put (a|one|two|three|\d+) cards? from your hand (both )?(on top|on the bottom)', sent, re.I): net -= num(m.group(1))
            if re.search(r'discard the rest|discard your hand', sent, re.I): net = min(net, 1)
        if not drew: return 0
        return max(0, int(round(net)))
    def priority(s, g, c):
        u = card(c); t = u['type']
        if c in s.HOLD: return None
        if SILENCE.search(g.text(c)): return None                       # held for the kill turn
        import combo2
        if combo2.advances(g, c) and not g.is_land(c): return 88       # a Spellbook combo piece that brings a line to one card short or live
        if g.T < 3 and 'Sorcery' in t and ctl(c)[0]: return None      # no target worth a removal spell yet
        if 'Instant' in t and g.PROTECT.search(g.text(c)): return None
        if s.is_ramp(g, c): return 90 - u['mv']
        if s.draw_n(g, c): return 60
        if 'Instant' in t and g.REMOVAL.search(g.text(c)) and not re.search(r'counter target', g.text(c), re.I) and not re.search(r'return target', g.text(c), re.I) or 'Instant' in t and re.search(r'(destroy|exile) target', g.text(c), re.I): return None   # removal held
        return 50 + u['mv']
    # -------- main phase --------
    def land_drops(s, g):
        allowed = 1 + s.extra_drops(g) + g.bonus_drops
        while g.drops_used < allowed:
            lands = [c for c in g.hand if g.is_land(c) and not g.hold_land(c)]
            if not lands: break
            lands.sort(key=lambda c: ('Channel —' in g.text(c), bool(re.search('enters tapped', g.text(c))) and g.T > 2, 'Basic' in card(c)['type']))
            g.drops_used += 1; g.play_land(lands[0])
    def want_cmd(s, g): return s.CMD_EARLY
    def main(s, g, second=False):
        s.land_drops(g)
        for _ in range(30):
            if g.dead(): return
            if g.one_spell and g.casts >= 1: break                          # our own Rule of Law effect binds us too
            g.paying_for = g.cmd                                                # Cavern of Souls: coloured only for the chosen creature type
            if g.cmd_zone and s.want_cmd(g) and g.can_pay(card(g.cmd)['cost'], g.tax):
                g.pay(card(g.cmd)['cost'], g.tax); g.casts += 1
                if s.countered(g, g.cmd): g.tax += 2; g.stats['cmd_countered'] += 1; s.land_drops(g); continue
                g.cmd_zone = False; g.enter(g.cmd); g.stats['cmd_cast'] += 1
                s.land_drops(g); continue
            opts = [(s.priority(g, c), c) for c in g.hand if not g.is_land(c)]
            opts = sorted([o for o in opts if o[0] is not None], reverse=True)
            if g.early():                                                        # house rule: skip a cast whose mandatory 'each opponent' damage would eliminate someone before the floor
                low = min((g.life[k] for k in g.alive()), default=99)
                opts = [o for o in opts if s.ping_cost(g, o[1]) < low]
            cast = False
            rsv = g.reserve()
            for pr, c in opts:
                cost, extra = s.cost(g, c); g.paying_for = c
                if g.on('Deafening Silence') and 'Creature' not in card(c)['type'] and getattr(g, 'nc_T', -1) == g.T: continue        # one noncreature spell a turn (us too)
                if g.on('Ethersworn Canonist') and 'Artifact' not in card(c)['type'] and getattr(g, 'na_T', -1) == g.T: continue      # one nonartifact spell a turn (us too)
                if rsv and g.avail() - card(c)['mv'] - extra < rsv and not (g.dead()): continue    # keep the answer mana open
                if g.can_pay(cost, extra):
                    g.pay(cost, extra); g.hand.remove(c); g.casts += 1
                    if 'Creature' not in card(c)['type']: g.nc_T = g.T
                    if 'Artifact' not in card(c)['type']: g.na_T = g.T
                    if s.countered(g, c): g.gy.append(c); cast = True; break
                    if getattr(g, 'vial_free', None) == c: g.vial_used = g.T; g.vial_free = None; g.stats['vial'] += 1
                    if EXTRA_LAND.search(g.text(c)): g.bonus_drops += 1          # Urban Evolution, Explore
                    s.resolve(g, c); cast = True; break
            g.paying_for = None
            if not cast and not s.harmonize(g): break
            s.land_drops(g)
    def countered(s, g, c):
        """Pod v2: Y'shtola may counter a key spell of ours. Cavern of Souls makes a Human creature spell of the chosen type uncounterable."""
        if not (g.pod and g.pod.v2): return False
        ty = getattr(s, 'CAVERN_TYPE', None)
        if ty and g.on('Cavern of Souls') and 'Creature' in card(c)['type'] and ty in card(c)['type']: g.stats['cavern_uncounterable'] += 1; return False
        return g.pod.counters(c)
    def ping_cost(s, g, c):
        """Mandatory damage to each opponent that casting c would cause (deck modules override)."""
        return 0
    def harmonize(s, g):
        """Cast a card with harmonize from the graveyard (Winternight Stories), tapping our biggest idle creature to cut the cost; it is exiled after."""
        for c in list(g.gy):
            m = HARM.search(g.text(c))
            if not m or s.priority(g, c) is None: continue
            if g.early() and s.ping_cost(g, c) >= min((g.life[k] for k in g.alive()), default=99): continue   # house rule
            idle = [p for p in g.bf if g.is_cre_perm(p) and not p.tapped and p.name != g.cmd]
            big = max(idle, key=lambda p: p.p, default=None); pw = max(0, big.p) if big else 0
            if g.can_pay(m.group(1), -pw):
                g.pay(m.group(1), -pw); g.gy.remove(c); g.casts += 1; g.stats['harmonize'] += 1
                if pw: big.tapped = True
                s.resolve(g, c)
                if c in g.gy: g.gy.remove(c)
                return True
        return False
    def cost(s, g, c):
        if g.on('Aether Vial') and 'Creature' in card(c)['type'] and not getattr(g, 'vial_used', -1) == g.T:
            n = min(3, g.T - getattr(g, 'vial_T', 99))
            if card(c)['mv'] <= n: g.vial_free = c; return '', 0
        return card(c)['cost'], 0
    # -------- tutors --------
    KEY = []
    TUT = re.compile(r'search your library for (?:an?|one) ([^.]*?)card([^.]*(?:\.[^.]*)?)', re.I)
    def tutor_pick(s, g, kind, cond):
        def fits(x):
            u = card(x); t = u['type']
            if 'Land' in t and 'land' not in kind and not LANDWORD.search(kind): return False
            if LANDWORD.search(kind) and 'Land' not in t: return False                      # "a Forest or Plains card" finds lands only
            words = [w for w in re.findall(r'[a-z]+', kind) if w not in STOP]
            if words and not any(w in t.lower() for w in words): return False               # subtypes: Equipment, Aura, Elf, Forest, ...
            for w, col in (('white', 'W'), ('blue', 'U'), ('black', 'B'), ('red', 'R'), ('green', 'G')):
                if w in kind and col not in u['ci']: return False
            if re.search(r'(?<!non)legendary', kind) and 'Legendary' not in t: return False      # "a legendary card"
            if 'snow' in kind and 'Snow' not in t: return False
            if re.search(r'(?<!non)basic', kind) and 'Basic' not in t: return False                # "a basic Plains card" (Pilgrim of the Ages) - not Plateau
            for k in ('creature', 'artifact', 'equipment', 'enchantment', 'instant', 'sorcery', 'planeswalker'):   # planeswalker: Call the Gatewatch finds nothing in a deck with none
                if k in kind and k.title() not in t and not ('instant or sorcery' in kind and ('Instant' in t or 'Sorcery' in t)): return False
            m = re.search(r'(power|toughness|mana value) (\d+) or less', cond)
            if m:
                v = {'power': u['p'], 'toughness': u['t'], 'mana value': u['mv']}[m.group(1)]
                try:
                    if float(v) > int(m.group(2)): return False
                except Exception: return False
            return True
        pool = [x for x in g.lib if fits(x)]
        if not pool: return None
        import combo2
        cp = combo2.missing_from(g, pool)
        if cp: return cp
        for k in s.KEY:
            if k in pool: return k
        return max(pool, key=lambda x: card(x)['mv'])
    def do_tutor(s, g, c):
        m = s.TUT.search(g.text(c))
        if not m or 'into your hand' not in m.group(0) or 'land card' in m.group(0).lower(): return False
        if re.search(r'an opponent chooses|any opponent may', g.text(c), re.I): return True   # the opponent picks the worse branch for us: scored as its draw only (Distant Memories, Library of Lat-Nam)
        nm = re.match(r'\s*named ([^,.]+?)(?:,|\.| and | reveal| put)', m.group(2))
        if not m.group(1).strip() and nm:                                                  # "a card named X": only X (Screaming Seahawk, Relentless Rats) - not a free tutor
            pick = next((x for x in g.lib if card(x)['name'].lower() == nm.group(1).strip().lower()), None)
        elif re.match(r'\s*with the same name as', m.group(2), re.I):                       # Pattern Matcher: needs a second copy - never in singleton
            names = {p.name for p in g.bf}; pick = next((x for x in g.lib if x in names), None)
        else:
            spec = re.split(r', reveal|, put|\. ', m.group(2))[0]
            alts = [m.group(1)] + re.findall(r',? (?:or )?an? ([^,]*?)card', spec)            # "a snow permanent card, a legendary card, or a Saga card": any of them
            pick = next((p for p in (s.tutor_pick(g, k.lower(), m.group(2).lower()) for k in alts) if p), None) if len(alts) > 1 else s.tutor_pick(g, m.group(1).lower(), m.group(2).lower())
        if pick: g.lib.remove(pick); g.hand.append(pick); g.stats['tutored'] += 1; g.stats['tut:' + c] += 1
        else: g.stats['tutor_miss'] += 1; g.stats['miss:' + c] += 1
        return True
    def generic_etb(s, g, p):
        if not getattr(s, 'OWN_MOX', False) and p.name == 'Chrome Mox':     # imprint: exile our least useful nonartifact nonland card - no card, no mana (29 Nov: it tapped for free in Arcum / Winota / landfall)
            x = next((h for h in sorted(g.hand, key=lambda h: card(h)['mv'], reverse=True) if not g.is_land(h) and 'Artifact' not in card(h)['type'] and h not in s.KEY and h != g.cmd), None)
            if x: g.hand.remove(x); p.tags.add('imprinted'); g.stats['chrome_imprint'] += 1
            else: g.stats['chrome_blank'] += 1          # nothing to imprint: it stays, an artifact that makes no mana
        if not getattr(s, 'OWN_MOX', False) and p.name == 'Mox Diamond':    # discard a land card instead, or it goes to the graveyard
            x = next((h for h in g.hand if g.is_land(h)), None)
            if x and g.n_lands() + sum(1 for h in g.hand if g.is_land(h)) >= 3: g.hand.remove(x); g.gy.append(x); g.stats['diamond_discard'] += 1
            else: g.leave(p); return
        if p.name == 'Aether Vial': g.vial_T = g.T
        if 'Creature' in card(p.name)['type'] or 'Artifact' in card(p.name)['type']:
            if re.search(r'When [^.]* enters[^.]*search your library', g.text(p.name)): s.do_tutor(g, p.name)
    def resolve(s, g, c):
        u = card(c); t = u['type']
        if any(x in t for x in ('Creature', 'Artifact', 'Enchantment', 'Planeswalker', 'Battle')) and 'Instant' not in t and 'Sorcery' not in t:
            g.enter(c); return
        txt = g.text(c); g.control_shot(c)
        if re.search(r'(^|\n)(As an additional cost to cast this spell, sacrifice a land|Sacrifice a land)\.', txt):   # Harrow / Roiling Regrowth / Entish Restoration (28 Nov: was free)
            l = min((p for p in g.bf if 'land' in p.tags and not p.token), key=lambda p: (not p.tapped, len(g.land_colours(p.name)), 'Basic' not in card(p.name)['type']), default=None)
            if l: g.sacrifice(l); g.stats['ramp_sac_land'] += 1
        m = re.search(r'search your library for (up to )?(a|one|two|three)? ?(basic )?land cards?', txt, re.I)
        if m and 'onto the battlefield' in txt:
            n = WORD.get((m.group(2) or 'a').lower(), 1)
            if re.search(r'If you control a creature with power 4 or greater, instead search your library for up to three', txt) and any(g.is_cre_perm(p) and (s.pw(p) if hasattr(s, 'pw') else p.p + p.ctr + p.tmp) >= 4 for p in g.bf): n = 3   # Entish Restoration
            if re.search(r'put one onto the battlefield tapped and the other into your hand', txt):   # Cultivate / Kodama's Reach (28 Nov: both went onto the battlefield)
                g.put_lands(1, tapped=True)
                hb = [x for x in g.lib if g.is_land(x) and 'Basic' in card(x)['type']]
                if hb: x = max(hb, key=lambda x: len(g.land_colours(x))); g.lib.remove(x); g.hand.append(x)
            elif re.search(r'Morbid', txt) and getattr(g, 'died_T', -1) != g.T:   # Caravan Vigil without morbid: to hand
                hb = [x for x in g.lib if g.is_land(x) and 'Basic' in card(x)['type']]
                if hb: x = max(hb, key=lambda x: len(g.land_colours(x))); g.lib.remove(x); g.hand.append(x)
            else: g.put_lands(n, tapped=bool(re.search(r'onto the battlefield tapped', txt)))
        n = s.draw_n(g, c)
        if n: g.draw(n)
        if not m: s.do_tutor(g, c)
        s.on_spell(g, c)
        g.gy.append(c)
    # -------- hooks --------
    def on_spell(s, g, c): pass
    def on_enter(s, g, p): pass
    def on_token(s, g, p): pass
    def on_sac(s, g, p): pass
    def on_land(s, g, p): pass
    def upkeep(s, g): pass
    def end_step(s, g): pass
    def after_wipe(s, g): pass
    def engine_target(s, g): return next((p for p in g.bf if p.name == g.cmd), None)
    # -------- combat helper --------
    def attackers(s, g):
        out = []
        for p in g.bf:
            if p.sick or p.tapped or not g.is_cre_perm(p): continue
            if p.token and (s.power(g, p) if getattr(s, 'PERM_POWER', False) else s.token_power(g, p)) <= 0: continue   # a 0/0 Germ wearing its Equipment (or an Aura) / a Construct counting artifacts attacks with its real power
            if not p.token and re.search(r"can't attack(?! a player it has already attacked)|Defender", g.text(p.name)) and 'animated' not in p.tags: continue
            out.append(p)
        return out
    def token_power(s, g, p):
        """A token's power before combat pumps: printed + counters + until-end-of-turn, and a Construct's +1/+1 per artifact we control."""
        v = p.p + p.ctr + p.tmp
        if 'construct' in p.tags: v += sum(1 for q in g.bf if 'artifact' in q.tags or (not q.token and 'Artifact' in card(q.name)['type']))
        return v
    def evasive(s, g, p):
        if 'flying' in p.tags or 'unblockable' in p.tags: return True
        if p.token: return False
        t = g.text(p.name); kw = card(p.name).get('kw') or []
        return 'Flying' in kw or "can't be blocked" in t or 'Menace' in kw or 'Trample' in kw
    def real_blockers(s, g, n_ground):
        """29 Nov: the pod's real boards block (was an abstract 0-3 whatever they had - Krenko's twenty Goblins blocked like three).
        Our ground attackers are split evenly over the living opponents; each blocks the ones sent at it with its untapped creatures."""
        opp = [o for k, o in enumerate(g.pod.opp) if not o.dead and g.life[k] > 0]
        if not opp or not n_ground: return 0
        share = -(-n_ground // len(opp))
        k = sum(min(share, max(0, o.creatures() - o.tapped_n)) for o in opp)
        g.stats['real_blocks'] += min(k, n_ground); return min(k, n_ground)
    def swing(s, g, atk, power):
        """Return (connected attackers, total damage) after the table's blockers eat the biggest non-evasive ones."""
        ground = sorted([p for p in atk if not s.evasive(g, p)], key=power, reverse=True)
        k = s.real_blockers(g, len(ground)) if (BLKREAL and g.pod and g.pod.v2 and g.pod.opp) else g.blockers()
        blocked = set(ground[:k])
        hit = [p for p in atk if p not in blocked]
        for p in hit: p.hit_T = g.T
        return hit, sum(power(p) for p in hit)
