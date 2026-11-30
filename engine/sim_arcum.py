"""Arcum Dagsson model on the main engine (29 Nov: ported from the old goldfish ar/sim_arcum.py so the deck plays the pod model v2).
Engine: Arcum ({T}: sacrifice an artifact creature, put a noncreature artifact from the library onto the battlefield) and Marvin
(has Arcum's ability). Untaps: Corridor Monitor, Sewer-veillance Cam, Twiddle, Minamo, Mind Over Matter, both Tezzerets, Dross Scorpion
(an artifact creature dies: untap Marvin), Voltaic Servant (end step: Marvin). Payoffs: Simulacrum Synthesizer Constructs (+1/+1 per
artifact), Urza / Urza's Saga Constructs, Akroma's Memorial, Portal to Phyrexia, God-Pharaoh's Statue, Blightsteel / Inkmoth infect,
Myr Battlesphere, Nexus of Becoming, Nettlecyst. Copies: Phyrexian Metamorph, Sculpting Steel, Machine God's Effigy.
Fodder: tokens and cheap artifact creatures, the Constructs only for a payoff."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import card
from base import Base

ARCUM = 'Arcum Dagsson'; MARVIN = 'Marvin, Murderous Mimic'; SYNTH = 'Simulacrum Synthesizer'; MEM = "Akroma's Memorial"; MYCO = 'Encroaching Mycosynth'
# sacrifice order: first the cheapest bodies (tokens that are not Constructs, 0-drops, walls), mana creatures only once mana is plentiful
FODDER = ['Thopter', 'Myr', 'Germ', 'Golem', 'Memnite', 'Phyrexian Walker', 'Shield Sphere', 'Ornithopter', 'Barkform Harvester', 'Tomb Trawler',
          'Cybernetic Specialist', 'Corridor Monitor', 'Hangarback Walker', 'Crashing Drawbridge', 'Voltaic Servant', 'Spellskite', 'Myr Convert',
          'Manakin', 'Silver Myr', 'Ornithopter of Paradise', 'Etherium Sculptor', 'Metalworker', 'Dross Scorpion']
BIG_FODDER = ['Construct', 'Metalwork Colossus', "Liberator, Urza's Battlethopter", 'Panther Robot', 'Thought Monitor']   # only to fetch a payoff
NEVER = {ARCUM, MARVIN, 'Blightsteel Colossus', 'Myr Battlesphere', 'Crystalline Entity', 'The Peregrine Dynamo'}
MANA_DORK = {'Myr Convert', 'Manakin', 'Silver Myr', 'Ornithopter of Paradise', 'Metalworker'}
PAYOFF = {SYNTH, MEM, 'Portal to Phyrexia', "God-Pharaoh's Statue"}
SAGA_PICK = ['Sol Ring', 'Mox Opal', 'Lotus Petal', 'Memnite', 'Ornithopter', 'Phyrexian Walker', 'Shield Sphere']   # not Everflowing Chalice: put onto the battlefield it has no counters
MANLAND = {'Inkmoth Nexus': (1, 1, ('flying', 'infect')), 'Blinkmoth Nexus': (1, 1, ('flying',)), "Mishra's Factory": (2, 2, ())}
INFECT = {'Blightsteel Colossus', 'Inkmoth Nexus'}
COPY_CRE = ['Blightsteel Colossus', 'Myr Battlesphere', 'Thought Monitor', SYNTH, 'Crystalline Entity', 'Panther Robot', 'Metalwork Colossus', 'Thran Dynamo']
COPY_ART = [SYNTH, 'Thran Dynamo', 'Basalt Monolith', 'Sol Ring', 'Mind Stone']

def mv(c): return int(card(c)['mv'] or 0)

class Arcum(Base):
    POD_READY = True               # 29 Nov: plays against the pod model v2 (certification in progress)
    KEY = [SYNTH, MEM, 'Blightsteel Colossus', 'Portal to Phyrexia', 'Myr Battlesphere']
    HOLD = {'Twiddle'}             # an untap for Arcum / Marvin, used by the engine
    HOLD_LIFE = 1
    CAVERN_TYPE = 'Construct'      # Cavern of Souls names Construct: the deck's most common creature type (Memnite, Manakin, Metalworker, Thought Monitor, ...)
    # ---------------------------------------------------------------- facts
    def nm(s, p):
        """The name a permanent acts as: a copy (Metamorph, Sculpting Steel, Effigy, a Nexus Golem) acts as what it copied."""
        for t in p.tags:
            if t.startswith('as:'): return t[3:]
        return p.name
    def has(s, g, n): return sum(1 for p in g.bf if s.nm(p) == n)
    def myco(s, g): return any(p.name == MYCO for p in g.bf)
    def is_art(s, g, p):
        if p.token: return 'artifact' in p.tags
        return 'Artifact' in card(p.name)['type'] or any(t.startswith('as:') for t in p.tags) or (s.myco(g) and not g.is_land(p.name))
    def isl(s, g, p): return 'land' in p.tags or (not p.token and g.is_land(p.name))
    def n_art(s, g): return sum(1 for p in g.bf if s.is_art(g, p))
    def art_cre(s, g, p): return s.is_art(g, p) and g.is_cre_perm(p)
    def pmv(s, p):
        n = s.nm(p)
        return 0 if p.token and n == p.name else mv(n)
    def token_power(s, g, p):
        v = p.p + p.ctr + p.tmp
        if 'construct' in p.tags: v += s.n_art(g)
        if 'germ' in p.tags and getattr(g, 'cyst', None) is p:
            v += sum(1 for q in g.bf if s.is_art(g, q) or (not q.token and 'Enchantment' in card(q.name)['type']))
        return v
    def pw(s, g, p):
        if p.token and 'as:' not in ''.join(p.tags): return s.token_power(g, p)
        v = p.p + p.ctr + p.tmp
        if getattr(g, 'cyst', None) is p: v += sum(1 for q in g.bf if s.is_art(g, q) or (not q.token and 'Enchantment' in card(q.name)['type']))
        return v
    def greaves_on_arcum(s, g):
        """Lightning Greaves (equip {0}) sits on Arcum - unless Swiftfoot Boots already give him haste and hexproof: then the pilot moves Greaves
        to another creature (not Marvin - he is an untap target too), so Arcum stays a legal target for our own untaps (30 Nov)."""
        if not g.on('Lightning Greaves'): return False
        a = next((q for q in g.bf if q.name == g.cmd), None)
        if a is not None and getattr(g, 'boots_att', None) is a and g.on('Swiftfoot Boots') and \
           any(g.is_cre_perm(q) and q.name not in (g.cmd, MARVIN) for q in g.bf): return False
        return True
    def our_target_ok(s, g, p):
        """Shroud (Lightning Greaves) stops OUR targeted spells and abilities too (Twiddle, Tezzeret, Corridor Monitor, Cam, Minamo); hexproof (Boots) does not."""
        return 'shroud' not in s.kws(g, p)
    def kws(s, g, p):
        k = set()
        if p.token: k |= {x for x in ('flying', 'trample', 'infect', 'indestructible') if x in p.tags}
        n = s.nm(p)
        if not p.token or n != p.name: k |= {x.lower() for x in (card(n).get('kw') or [])}
        if s.has(g, MEM) and g.is_cre_perm(p): k |= {'flying', 'first strike', 'vigilance', 'trample', 'haste'}
        if p.name == g.cmd and s.greaves_on_arcum(g): k |= {'shroud', 'haste'}
        if getattr(g, 'boots_att', None) is p and p in g.bf and g.on('Swiftfoot Boots'): k |= {'hexproof', 'haste'}
        if g.on('Padeem, Consul of Innovation') and s.is_art(g, p): k.add('hexproof')
        return k
    def act_hasty(s, g, p):
        """Activating {T} abilities: haste, or Thousand-Year Elixir (creatures you control can activate abilities as though they had haste - not attack)."""
        return s.hasty(g, p) or g.on('Thousand-Year Elixir')
    def hasty(s, g, p):
        if 'haste' in s.kws(g, p): return True
        return any(q.name == 'Crashing Drawbridge' and not q.sick for q in g.bf)     # {T}: creatures you control gain haste
    def on_carrier(s, g, p):
        """Equipment on p (pod.shielded reads it): Lightning Greaves is always on Arcum (equip {0}); Swiftfoot Boots once equipped ({1}); Nettlecyst on its carrier."""
        out = []
        if p.name == g.cmd and s.greaves_on_arcum(g): out += [e for e in g.bf if e.name == 'Lightning Greaves']
        if getattr(g, 'boots_att', None) is p: out += [e for e in g.bf if e.name == 'Swiftfoot Boots']
        if getattr(g, 'cyst', None) is p: out += [e for e in g.bf if e.name == 'Nettlecyst']
        return out
    def equip_boots(s, g):
        """Swiftfoot Boots: equip {1} (sorcery speed, our main phase) onto Arcum when he is out and not wearing them."""
        a = next((p for p in g.bf if p.name == ARCUM), None)
        if a and g.on('Swiftfoot Boots') and getattr(g, 'boots_att', None) is not a and g.can_pay('{1}'): g.pay('{1}'); g.boots_att = a; g.stats['boots_equip'] += 1
    def mana_of(s, g, p):
        """Dynamic mana: Command Chair X = Arcum's mana value (4) while he is out; Metalworker reveals artifacts in hand; copies of rocks."""
        n = s.nm(p)
        if n == 'Command Chair': return ({'U'}, 4 if g.on(ARCUM) else 3)
        if n == 'Metalworker':
            k = sum(1 for c in g.hand if 'Artifact' in card(c)['type'])
            return ({'C'}, 2 * k) if k else None
        if n == "Machine God's Effigy" or 'effigy' in p.tags: return ({'U'}, 1)
        if 'urzaU' in p.tags: return ({'U'}, 1)                      # Urza: tap an untapped artifact you control: add {U}
        if n == 'Everflowing Chalice': return ({'C'}, p.ctr) if p.ctr else None
        if p.token and n == p.name: return None
        return g.producer(n)
    # ---------------------------------------------------------------- casting
    def keep(s, g, hand):
        if super().keep(g, hand): return True
        lands = sum(1 for c in hand if g.is_land(c)); fast = sum(1 for c in hand if c in ('Sol Ring', 'Mox Opal', 'Lotus Petal', 'Ancient Tomb', 'City of Traitors'))
        return lands >= 1 and lands + fast >= 3
    def cost(s, g, c):
        base, extra = super().cost(g, c)
        u = card(c); txt = g.text(c)
        if c == 'Hangarback Walker':
            X = max(1, (g.avail() - g.reserve()) // 2); g.hang_X = X; return '', 2 * X
        if c == 'Walking Ballista':                                            # {X}{X}: cast for the largest X the spare mana allows (at least 1)
            X = max(1, (g.avail() - g.reserve()) // 2); g.ball_X = X; return '', 2 * X
        if c == 'Everflowing Chalice':
            k = max(1, min(2, (g.avail() - g.reserve()) // 2)); g.chalice_k = k; return '', 2 * k
        if c == 'Whir of Invention':
            t = s.whir_target(g); X = mv(t) if t else 0; g.whir_t = t          # chosen as it is cast (paid for X = its mana value)
            imp = s.improvisers(g); g.whir_imp = min(X, len(imp)); return '{U}{U}{U}', X - g.whir_imp
        if c == 'Transmute Artifact':
            pl = s.transmute_plan(g); g.tm_plan = pl; return base, max(0, pl[2]) if pl else 0
        art = 'Artifact' in u['type'] or (s.myco(g) and not g.is_land(c))
        red = 0
        if art: red += sum(1 for p in g.bf if s.nm(p) == 'Etherium Sculptor')
        if 'Affinity for artifacts' in txt: red += s.n_art(g)
        if c == 'Metalwork Colossus': red += sum(s.pmv(p) for p in g.bf if s.is_art(g, p) and not g.is_cre_perm(p))
        gen = core.pips(base).get('G#', 0) + extra
        return base, extra - min(red, gen)
    def improvisers(s, g):
        """Improvise: tap untapped noncreature artifacts that make no mana (their mana is not counted twice)."""
        return [p for p in g.bf if s.is_art(g, p) and not g.is_cre_perm(p) and not p.tapped and not s.isl(g, p) and not s.mana_of(g, p)]
    def priority(s, g, c):
        if c == 'Crystalline Entity':
            return 45 if (s.myco(g) or not g.on(ARCUM)) and g.pod and g.pod.opp and sum(o.creatures() for o in g.pod.opp if not o.dead) >= 4 else None
        if c == 'Whir of Invention': return 85 if s.whir_target(g) else None
        if c == 'Transmute Artifact': return 80 if s.transmute_plan(g) else None
        if c == 'Hangarback Walker': return 20 if g.avail() - g.reserve() >= 4 else None
        if c == 'Walking Ballista':                                            # the combo's mana sink (combo2): kept in hand while a Spellbook mana line is close; else a body / fodder for X >= 2
            import combo2
            if combo2.near(g): return None
            return 20 if g.avail() - g.reserve() >= 4 else None
        if c == 'Everflowing Chalice': return 70 if g.avail() >= 2 else None
        if c == 'Mind Over Matter': return 46
        if c == 'Raise the Palisade':                                     # a mass bounce naming Construct: only when an opponent has gone wide (Krenko)
            return 75 if g.pod and g.pod.v2 and g.pod.opp and max((o.creatures() for o in g.pod.opp if not o.dead), default=0) >= 7 else None
        if c == 'Blightsteel Colossus': return 99
        if c in (MEM, "God-Pharaoh's Statue", 'Portal to Phyrexia') and g.T < 4: return None
        if c in (SYNTH, MARVIN): return 88
        return super().priority(g, c)
    def resolve(s, g, c):
        if 'Artifact' in card(c)['type'] or (s.myco(g) and 'Instant' not in card(c)['type'] and 'Sorcery' not in card(c)['type']):
            for p in [p for p in g.bf if p.name == 'Sai, Master Thopterist']: s.thopter(g)                    # whenever you cast an artifact spell
        for p in [p for p in g.bf if p.name == "Liberator, Urza's Battlethopter"]:
            if mv(c) > s.pw(g, p): p.ctr += 1                                                            # mana spent greater than its power
        if c == 'Whir of Invention':
            t = getattr(g, 'whir_t', None); imp = s.improvisers(g); g.whir_t = None    # 29 Nov: re-chosen after paying, it found nothing affordable
            for p in imp[:getattr(g, 'whir_imp', 0)]: p.tapped = True
            if t: g.lib.remove(t); g.rng.shuffle(g.lib); g.enter(t); g.stats['whir:' + t] += 1
            g.gy.append(c); s.engine(g); return
        if c == 'Transmute Artifact':
            pl = getattr(g, 'tm_plan', None) or s.transmute_plan(g); g.tm_plan = None
            if pl:
                sac, tgt, _ = pl; g.sacrifice(sac); g.lib.remove(tgt); g.rng.shuffle(g.lib); g.enter(tgt); g.stats['transmute:' + tgt] += 1
            g.gy.append(c); s.engine(g); return
        if c == 'Raise the Palisade':
            s.palisade(g, 'Construct'); g.gy.append(c); s.engine(g); return
        if c == 'Crystalline Entity': g.cast_entity = True
        if c == 'Twiddle': g.gy.append(c); return
        super().resolve(g, c)
        g.cast_entity = False
        s.engine(g)
    def palisade(s, g, ty):
        """Raise the Palisade naming ty: every creature not of that type returns to its owner's hand - tokens cease to exist.
        Theirs: tokens gone, creature cards and the commander to hand (recast later). Ours: the same for non-Constructs."""
        from threats import is_cre
        if g.pod and g.pod.v2 and g.pod.opp:
            for o in g.pod.opp:
                if o.dead: continue
                g.stats['palisade_tokens'] += o.tok; o.tok = 0; o.fly_tok = 0; o.sick_tok = 0; o.tapped_n = 0
                for c in [c for c in list(o.bf) if o.bf[c] > 0 and is_cre(c) and ty not in card(c)['type']]:
                    o.hand += [c] * o.bf[c]; g.stats['palisade_bounced'] += o.bf[c]; o.bf[c] = 0
                if o.cmd_on and ty not in card(o.CMD)['type']: o.cmd_on = False; g.stats['palisade_cmd'] += 1
        for p in [p for p in g.bf if g.is_cre_perm(p) and not s.isl(g, p)]:
            if 'construct' in p.tags or (not p.token and ty in card(s.nm(p))['type']) or (not p.token and 'Changeling' in g.text(p.name)): continue
            g.leave(p, to='hand'); g.stats['palisade_ours'] += 1
    def whir_target(s, g):
        for t in s.fetch_order(g):
            if t in g.lib and g.can_pay('{U}{U}{U}', max(0, mv(t) - len(s.improvisers(g)))): return t
        return None
    def transmute_plan(s, g):
        """Transmute Artifact: sacrifice an artifact, search for any artifact; pay the mana value difference. Best target we can afford."""
        sacs = [p for p in g.bf if s.is_art(g, p) and not s.isl(g, p) and s.nm(p) not in NEVER | PAYOFF and not 'construct' in p.tags]
        if not sacs: return None
        room = g.avail() - 2
        for t in ['Blightsteel Colossus'] + [x for x in s.fetch_order(g) if x != 'Blightsteel Colossus'] + ['Myr Battlesphere']:
            if t not in g.lib: continue
            sac = max(sacs, key=lambda p: (s.pmv(p) if 'spent' in p.tags or s.nm(p) not in ('Sol Ring', 'Thran Dynamo') else -1))
            d = max(0, mv(t) - s.pmv(sac))
            if d <= room: return sac, t, d
        return None
    # ---------------------------------------------------------------- the engine
    def activators(s, g):
        out = []
        if g.cre_locked(): g.stats['drana_locked_arcum'] += 1; return out      # Drana and Linvala: Arcum's {T} ability can't be activated
        a = next((p for p in g.bf if p.name == ARCUM), None)
        if a and not a.tapped and (not a.sick or s.act_hasty(g, a)): out.append(a)
        if a:                                                            # Marvin has Arcum's activated ability while Arcum is ours
            out += [p for p in g.bf if p.name == MARVIN and not p.tapped and (not p.sick or s.act_hasty(g, p))]
        return out
    def fodder(s, g, pick):
        cand = [p for p in g.bf if s.art_cre(g, p) and s.nm(p) not in NEVER and p.name not in NEVER]
        if g.on(MARVIN): cand = [p for p in cand if p.name != 'Dross Scorpion']
        def rank(p):
            n = 'Construct' if 'construct' in p.tags else (p.name if not p.token else next((t for t in ('Thopter', 'Myr', 'Germ', 'Golem') if t.lower() in {x.lower() for x in p.tags} or p.name == t), 'Thopter'))
            if n in MANA_DORK and g.avail() < 6: return 50
            if n == 'Construct' and s.has(g, SYNTH) and mv(pick) >= 3: return 40      # it comes straight back (the fetched MV 3+ artifact makes a new one) and every Construct grows by one
            if n in FODDER: return FODDER.index(n)
            if n in BIG_FODDER: return 100 + BIG_FODDER.index(n) if pick in PAYOFF else None     # 29 Nov: not for Nettlecyst - a Construct traded for a 0/0 Germ
            return 60
        r = [(rank(p), i, p) for i, p in enumerate(cand)]
        r = [x for x in r if x[0] is not None]
        return min(r)[2] if r else None
    def fetch_order(s, g):
        """What Arcum (and Whir) fetch next."""
        o = []
        cre = sum(1 for p in g.bf if g.is_cre_perm(p))
        if not s.has(g, SYNTH): o.append(SYNTH)
        fod = sum(1 for p in g.bf if s.art_cre(g, p) and p.name not in NEVER)
        if g.avail() < 6: o += ['Thran Dynamo', 'Command Chair', 'Basalt Monolith', 'Sol Ring']
        if fod <= 1 and not g.on('Nettlecyst'): o.append('Nettlecyst')                  # 29 Nov: after the mana (was ahead of Thran Dynamo)
        if cre >= 3 and not s.has(g, MEM): o.append(MEM)
        o += ['Portal to Phyrexia', "God-Pharaoh's Statue", 'Nexus of Becoming', MYCO, 'Sculpting Steel', "Machine God's Effigy", 'Thran Dynamo', 'Command Chair',
              MEM, 'Repurposing Bay', 'Invasion Submersible', 'Basalt Monolith', 'Nettlecyst', 'Sewer-veillance Cam', 'Lightning Greaves', 'Mind Stone',
              'Arcane Signet', 'Sol Ring', 'Mox Opal', 'Everflowing Chalice', 'Lotus Petal']
        if s.myco(g): o += ['Thopter Spy Network', 'Mind Over Matter', 'Tezzeret the Seeker', 'Tezzeret, Cruel Captain', 'Mystic Remora']
        sp = os.environ.get('STATUE_POS', '')                              # 30 Nov owner question: where God-Pharaoh's Statue belongs in Arcum's fetch order
        if sp and "God-Pharaoh's Statue" in o:
            o = [x for x in o if x != "God-Pharaoh's Statue"]
            o = (["God-Pharaoh's Statue"] + o) if (sp == 'early' and g.T <= 5) or sp == 'first' else o + ["God-Pharaoh's Statue"]
        out = []
        for x in o:
            if x not in out and not (x in (SYNTH, MEM, 'Portal to Phyrexia', "God-Pharaoh's Statue", MYCO, 'Nexus of Becoming', 'Lightning Greaves') and s.has(g, x)): out.append(x)
        return out
    def fetchable(s, g, c):
        t = card(c)['type']
        if 'Creature' in t or g.is_land(c): return False
        return 'Artifact' in t or s.myco(g)
    def fetch_pick(s, g):
        for x in s.fetch_order(g):
            if x in g.lib and s.fetchable(g, x): return x
        return next((x for x in g.lib if s.fetchable(g, x) and 'Artifact' in card(x)['type']), None)
    def untap_one(s, g):
        """Untap a tapped Arcum or Marvin with the cheapest resource left this turn. True if one was untapped."""
        a = next((p for p in g.bf if p.name == ARCUM), None)
        if not a: return False
        tapped = [p for p in g.bf if p.tapped and (p is a or p.name == MARVIN) and (not p.sick or s.act_hasty(g, p)) and s.our_target_ok(g, p)]   # 30 Nov review: every untap here targets - not a shrouded (Greaves) Arcum
        if not tapped: return False
        tgt = tapped[0]; used = g.untap_used
        tz = next((p for p in g.bf if p.name == 'Tezzeret, Cruel Captain' and 'tcc0' not in used), None)
        if tz:
            used.add('tcc0'); tgt.tapped = False; g.stats['untap_tcc'] += 1
            if s.art_cre(g, tgt): tgt.ctr += g.ctrx()                        # an artifact creature also gets a +1/+1 counter
            return True
        ts = next((p for p in g.bf if p.name == 'Tezzeret the Seeker' and 'tzs+' not in used and s.is_art(g, tgt)), None)
        if ts:
            used.add('tzs+'); g.tzs_loy = getattr(g, 'tzs_loy', 4) + 1; tgt.tapped = False; g.stats['untap_tzs'] += 1
            b = next((x for x in g.bf if s.nm(x) == 'Basalt Monolith' and ('spent' in x.tags or x.tapped)), None)   # the second target: a spent Monolith
            if b: b.tags.discard('spent'); b.tapped = False
            return True
        el = next((p for p in g.bf if p.name == 'Thousand-Year Elixir' and not p.tapped), None)
        if el and g.is_cre_perm(tgt) and g.can_pay('{1}'):      # {1}, {T}: untap target creature
            g.pay('{1}'); el.tapped = True; tgt.tapped = False; g.stats['untap_elixir'] += 1; return True
        m = next((p for p in g.bf if p.name == "Minamo, School at Water's Edge" and not p.tapped), None)
        if m:
            m.tapped = True
            if g.can_pay('{U}'): g.pay('{U}'); tgt.tapped = False; g.stats['untap_minamo'] += 1; return True
            m.tapped = False
        if 'Twiddle' in g.hand and g.can_pay('{U}'):
            g.pay('{U}'); g.hand.remove('Twiddle'); g.gy.append('Twiddle'); g.casts += 1
            if s.countered(g, 'Twiddle'): return False
            tgt.tapped = False; g.stats['untap_twiddle'] += 1; return True
        if g.on('Mind Over Matter'):
            d = s.discardable(g)
            if d: g.hand.remove(d); g.gy.append(d); tgt.tapped = False; g.stats['untap_mom'] += 1; return True
        return False
    def discardable(s, g):
        """Mind Over Matter's cost: a spare land (four or more in play), then the cheapest card that is not an answer or a payoff."""
        lands = [c for c in g.hand if g.is_land(c)]
        if lands and (g.n_lands() >= 4 or len(lands) >= 2): return lands[0]
        keep = {'Force of Will', 'Force of Negation', 'Counterspell', 'Blightsteel Colossus', SYNTH, MEM, MARVIN}
        sp = [c for c in g.hand if not g.is_land(c) and c not in keep and c not in ('Whir of Invention', 'Transmute Artifact')]
        if len(g.hand) <= 2 or not sp: return None
        return min(sp, key=lambda c: mv(c))
    def engine(s, g):
        """Arcum / Marvin activations: sacrifice the cheapest artifact creature, fetch the next noncreature artifact. Loops while fodder
        and untaps last (each fetched MV 3+ artifact makes a Construct with Synthesizer out - the fodder grows)."""
        if getattr(g, 'in_engine', False) or not g.on(ARCUM): return
        g.in_engine = True
        if getattr(g, 'untap_T', -1) != g.T: g.untap_T = g.T; g.untap_used = set()
        try:
            for _ in range(60):
                act = s.activators(g)
                pick = s.fetch_pick(g)
                if not pick: g.stats['eng_stop_nopick'] += 1; break
                f = s.fodder(g, pick)
                if not f: g.stats['eng_stop_nofodder'] += 1; break
                if not act:
                    if not s.untap_one(g): g.stats['eng_stop_tapped'] += 1; break
                    continue
                if g.dead() or g.mylife <= 0: break
                act[0].tapped = True
                g.sacrifice(f); g.stats['arcum_act'] += 1
                if act[0].name == MARVIN: g.stats['marvin_act'] += 1
                if pick in g.lib: g.lib.remove(pick); g.rng.shuffle(g.lib); g.enter(pick); g.stats['fetch:' + pick] += 1
                if act[0].name == MARVIN: s.dynamo_copy(g)
        finally: g.in_engine = False
    def dynamo_copy(s, g):
        """The Peregrine Dynamo ({1},{T}, haste): copy Marvin's activation of Arcum's ability (Marvin is legendary and not a commander) - one more
        sacrifice-and-fetch. Arcum's own activation can't be copied (he is the commander)."""
        d = next((p for p in g.bf if p.name == 'The Peregrine Dynamo' and not p.tapped), None)
        if not d or g.cre_locked() or not g.can_pay('{1}'): return
        pick = s.fetch_pick(g); f = s.fodder(g, pick) if pick else None
        if not f: return
        g.pay('{1}'); d.tapped = True; g.sacrifice(f); g.stats['dynamo_copy'] += 1
        if pick in g.lib: g.lib.remove(pick); g.rng.shuffle(g.lib); g.enter(pick); g.stats['fetch:' + pick] += 1
    # ---------------------------------------------------------------- permanents
    def thopter(s, g, n=1):
        for _ in range(n * g.tokx()): g.enter('Thopter', token=True, p=1, t=1, tags=('creature', 'artifact', 'flying', 'thopter'))
    def construct(s, g, n=1):
        for _ in range(n * g.tokx()): g.enter('Construct', token=True, p=0, t=0, tags=('creature', 'artifact', 'construct')); g.stats['construct'] += 1
    def on_token(s, g, p):
        if 'artifact' in p.tags:
            for q in g.bf:
                if q.name == 'Tezzeret, Cruel Captain': g.tcc_loy = getattr(g, 'tcc_loy', 4) + 1
    def on_enter(s, g, p):
        n = p.name
        if n in ('Phyrexian Metamorph', 'Sculpting Steel', "Machine God's Effigy"):
            pool = COPY_CRE if n == 'Phyrexian Metamorph' else COPY_ART if n == 'Sculpting Steel' else [x for x in COPY_CRE if 'Creature' in card(x)['type']]
            on = {s.nm(q) for q in g.bf if q is not p}
            x = next((x for x in pool if x in on and 'Legendary' not in card(x)['type']), None)
            if x:
                p.tags.add('as:' + x); g.stats['copy:' + x] += 1
                if 'Creature' in card(x)['type'] and n != "Machine God's Effigy": p.p, p.t = core._int(card(x)['p']), core._int(card(x)['t']); p.tags.add('creature')   # 30 Nov review: Effigy's copy is not a creature
                if n == "Machine God's Effigy": p.tags.add('effigy')
                n = x
        s.etb(g, p, n)
        if s.is_art(g, p): s.artifact_entered(g, p)
    def artifact_entered(s, g, p):
        if s.pmv(p) >= 3:                                                    # Simulacrum Synthesizer: another artifact with mana value 3+ enters
            k = sum(1 for q in g.bf if s.nm(q) == SYNTH and q is not p)
            if k: s.construct(g, k)
        if not p.token:                                                   # tokens are counted in on_token
            for q in g.bf:
                if q.name == 'Tezzeret, Cruel Captain' and q is not p: g.tcc_loy = getattr(g, 'tcc_loy', 4) + 1
    def etb(s, g, p, n):
        if n == SYNTH: g.scry(2)
        elif n == 'Urza, Lord High Artificer': s.construct(g)
        elif n == 'Myr Battlesphere':
            for _ in range(4 * g.tokx()): g.enter('Myr', token=True, p=1, t=1, tags=('creature', 'artifact', 'myr'))
        elif n == 'Whirler Rogue': s.thopter(g, 2)
        elif n == 'Thought Monitor': g.draw(2)
        elif n == 'Command Chair': p.tapped = True
        elif n == 'Hangarback Walker': p.ctr = max(p.ctr, getattr(g, 'hang_X', 0) * g.ctrx()); g.hang_X = 0
        elif n == 'Walking Ballista': p.ctr = max(p.ctr, getattr(g, 'ball_X', 0) * g.ctrx()); g.ball_X = 0
        elif n == 'Everflowing Chalice': p.ctr = getattr(g, 'chalice_k', 0); g.chalice_k = 0
        elif n == 'Nettlecyst':
            germ = g.enter('Germ', token=True, p=0, t=0, tags=('creature', 'artifact', 'germ')); g.cyst = germ
        elif n in ('Corridor Monitor', 'Sewer-veillance Cam'): s.untap_engine(g, n)
        elif n == 'Portal to Phyrexia' and p.token and g.pod and g.pod.v2 and g.pod.opp: g.pod.our_edict(3); g.stats['portal_edict'] += 1   # a card's edict comes from core.control_shot (29 Nov: it ran twice - six creatures); a Nexus token copy's here
        elif n == 'Invasion Submersible' and g.pod and g.pod.v2 and g.pod.opp:   # return up to one other target nonland permanent: their best threat (any kind) to hand
            if g.pod.answer('Invasion Submersible'): g.stats['submersible_bounce'] += 1
        elif n == 'Cybernetic Specialist': g.surveil(1)
        elif n == 'Crystalline Entity' and getattr(g, 'cast_entity', False):
            for q in [q for q in g.bf if g.is_cre_perm(q) and not s.is_art(g, q)]: g.leave(q)
            if g.pod and g.pod.v2 and g.pod.opp: g.pod.our_wipe('Crystalline Entity')
            g.stats['entity_wipe'] += 1
        elif n == 'Tezzeret the Seeker':
            g.tzs_loy = 4
            if not s.has(g, SYNTH) and SYNTH in g.lib:                     # -3: Simulacrum Synthesizer onto the battlefield
                g.tzs_loy = 1; g.lib.remove(SYNTH); g.rng.shuffle(g.lib); g.enter(SYNTH); g.stats['tzs_fetch'] += 1
        elif n == 'Tezzeret, Cruel Captain': g.tcc_loy = 4
    def untap_engine(s, g, src):
        """Corridor Monitor / Sewer-veillance Cam: untap a tapped Arcum or Marvin (else a spent Basalt Monolith)."""
        t = next((q for q in g.bf if q.tapped and q.name in (ARCUM, MARVIN) and s.our_target_ok(g, q)), None)
        if t: t.tapped = False; g.stats['untap_' + src.split()[0].lower()] += 1; return
        b = next((q for q in g.bf if s.nm(q) == 'Basalt Monolith' and ('spent' in q.tags or q.tapped)), None)
        if b and src == 'Corridor Monitor': b.tags.discard('spent'); b.tapped = False
    def on_sac(s, g, p):
        if p.name == 'Sewer-veillance Cam': s.untap_engine(g, 'Sewer-veillance Cam')
        if getattr(g, 'cyst', None) is p: g.cyst = None
    def on_die(s, g, p):
        """A creature of ours dies (sacrificed, destroyed, wiped): Hangarback's Thopters, Dross Scorpion's untap."""
        if p.name == 'Hangarback Walker' and p.ctr: s.thopter(g, p.ctr)
        if getattr(g, 'cyst', None) is p: g.cyst = None
        if s.is_art(g, p) or p.token and 'artifact' in p.tags:
            for q in [q for q in g.bf if q.name == 'Dross Scorpion'] + ([p] if p.name == 'Dross Scorpion' else []):
                m = next((x for x in g.bf if x.name == MARVIN and x.tapped), None)       # untap target artifact: Marvin first, else a spent Monolith
                if m: m.tapped = False; g.stats['untap_scorpion'] += 1; continue
                b = next((x for x in g.bf if s.nm(x) == 'Basalt Monolith' and ('spent' in x.tags or x.tapped)), None)
                if b: b.tags.discard('spent'); b.tapped = False; g.stats['scorpion_basalt'] += 1
    # ---------------------------------------------------------------- turn structure
    def setup(s, g): g.saga = {}; g.cyst = None; g.untap_used = set(); g.untap_T = -1
    def on_land(s, g, land):
        if land.name == "Urza's Saga": g.saga[land] = g.T
        if land.name == 'Saprazzan Skerry': land.tapped = True; land.ctr = 2
    def urza(s, g):
        on = g.on('Urza, Lord High Artificer')
        for p in g.bf:
            if on and s.is_art(g, p) and not g.is_cre_perm(p) and not s.isl(g, p) and not s.mana_of(g, p) and not p.token: p.tags.add('urzaU')
            elif not on: p.tags.discard('urzaU')
    def saga(s, g):
        for p in [p for p in g.bf if p.name == "Urza's Saga"]:
            age = g.T - g.saga.get(p, g.T)
            if age >= 2:
                pick = next((n for n in (['Sol Ring'] if g.n_lands() < 5 else []) + SAGA_PICK if n in g.lib and re.fullmatch(r'(\{[01]\})?', card(n)['cost'] or '')), None)
                g.leave(p); g.stats['saga_sac'] += 1
                if pick: g.lib.remove(pick); g.enter(pick); g.stats['saga_tutor'] += 1
            elif age >= 1 and not p.tapped:
                p.tapped = True
                if g.can_pay('{2}'): g.pay('{2}'); s.construct(g); g.stats['saga_construct'] += 1
                else: p.tapped = False
    def upkeep(s, g):
        for p in [p for p in g.bf if p.name == "Inventors' Fair"]:
            if s.n_art(g) >= 3: g.gain_life(1)
        if g.on('Thopter Spy Network') and s.n_art(g):
            for _ in range(sum(1 for p in g.bf if p.name == 'Thopter Spy Network')): s.thopter(g)
        if g.on('Padeem, Consul of Innovation'):
            mine = max((s.pmv(p) for p in g.bf if s.is_art(g, p)), default=-1)
            theirs = max((mv(n) for o in (g.pod.opp or []) if not o.dead for n, q in o.bf.items() if q > 0 and 'Artifact' in card(n)['type']), default=0) if g.pod and g.pod.v2 else 0
            if mine >= theirs and mine >= 0: g.draw(1); g.stats['padeem_draw'] += 1
        for p in [p for p in g.bf if p.name == 'Mystic Remora' and not p.token]:
            p.ctr += 1                                                       # cumulative upkeep {1}: pay for three turns, then let it go
            if p.ctr > 3 or not g.can_pay('{%d}' % p.ctr): g.sacrifice(p)
            else: g.pay('{%d}' % p.ctr)
        for p in [p for p in g.bf if s.nm(p) == 'Portal to Phyrexia']:       # a creature card from a graveyard onto the battlefield under our control
            c = max((c for c in g.gy if g.is_cre(c)), key=mv, default=None)
            if c: g.gy.remove(c); g.enter(c); g.stats['portal_reanimate'] += 1
        if g.on('Tezzeret, Cruel Captain') and getattr(g, 'tcc_loy', 0) >= 7 and not getattr(g, 'tcc_emblem', False):
            g.tcc_emblem = True; g.tcc_loy -= 7; g.stats['tcc_emblem'] += 1
    def hall_arcum(s, g):
        """Hall of the Bandit Lord: cast Arcum with the Hall's {C} (pay 3 life) - he gains haste and activates this turn."""
        if not g.cmd_zone or g.one_spell and g.casts: return
        h = next((q for q in g.bf if q.name == 'Hall of the Bandit Lord' and not q.tapped), None)
        if not h or g.mylife <= 3: return
        h.tapped = True
        if not g.can_pay(card(ARCUM)['cost'], g.tax - 1): h.tapped = False; return
        g.pay(card(ARCUM)['cost'], g.tax - 1); g.lose_life(3, 'mana'); g.casts += 1
        if s.countered(g, ARCUM): g.tax += 2; g.stats['cmd_countered'] += 1; return
        g.cmd_zone = False; a = g.enter(ARCUM); a.sick = False; g.stats['cmd_cast'] += 1; g.stats['hall_haste'] += 1
    def skerry(s, g):
        """Saprazzan Skerry: {T}, remove a depletion counter: {U}{U} (this turn's mana, as two temporary sources); no counters left: sacrifice it."""
        for p in [p for p in g.bf if p.name == 'Saprazzan Skerry' and not p.tapped]:
            if p.ctr <= 0: g.sacrifice(p); continue
            p.tapped = True; p.ctr -= 1
            for _ in range(2): g.enter('Skerry mana', token=True, sick=False, tags=('treasure', 'temp'))
            if p.ctr <= 0: g.sacrifice(p)
    def seeker(s, g):
        """Tezzeret the Seeker, once a turn when the engine did not use him: -X for Akroma's Memorial (loyalty 7+, three creatures), else +1 untapping
        two spent mana artifacts (Basalt Monolith, Command Chair)."""
        if getattr(g, 'untap_T', -1) != g.T: g.untap_T = g.T; g.untap_used = set()
        for p in [p for p in g.bf if p.name == 'Tezzeret the Seeker']:
            if 'tzs+' in g.untap_used: continue
            L = getattr(g, 'tzs_loy', 4)
            if L >= 7 and MEM in g.lib and not s.has(g, MEM) and sum(1 for q in g.bf if g.is_cre_perm(q)) >= 3:
                g.tzs_loy = L - 7; g.lib.remove(MEM); g.rng.shuffle(g.lib); g.enter(MEM); g.stats['tzs_memorial'] += 1; g.untap_used.add('tzs+'); continue
            tg = [x for x in g.bf if s.is_art(g, x) and ('spent' in x.tags or x.tapped) and s.mana_of(g, x) and not g.is_cre_perm(x)][:2]
            if tg or L < 5:
                for x in tg: x.tags.discard('spent'); x.tapped = False
                g.tzs_loy = L + 1; g.untap_used.add('tzs+'); g.stats['tzs_plus'] += 1
    def colossus_back(s, g):
        """Metalwork Colossus in the graveyard: sacrifice two spare artifacts (Thopter / Myr / Germ tokens, Memnite, Walker, Ornithopter) - back to hand."""
        if 'Metalwork Colossus' not in g.gy: return
        spare = [p for p in g.bf if s.is_art(g, p) and (p.token and 'construct' not in p.tags or p.name in ('Memnite', 'Phyrexian Walker', 'Ornithopter', 'Shield Sphere'))]
        if len(spare) < 2: return
        for p in spare[:2]: g.sacrifice(p)
        g.gy.remove('Metalwork Colossus'); g.hand.append('Metalwork Colossus'); g.stats['colossus_back'] += 1
    def main(s, g, second=False):
        if not second: s.urza(g); s.saga(g); s.skerry(g); s.hall_arcum(g); s.seeker(g); s.colossus_back(g)
        s.engine(g)
        super().main(g, second)
        s.equip_boots(g); s.urza(g); s.engine(g)
        if second: s.sinks(g)
    def sinks(s, g):
        """Spare mana after combat: Repurposing Bay, Inventors' Fair, Hangarback counters, Sewer-veillance Cam draws."""
        bay = next((p for p in g.bf if p.name == 'Repurposing Bay' and not p.tapped), None)
        if bay and g.can_pay('{2}'):
            for sac in sorted([p for p in g.bf if p is not bay and s.is_art(g, p) and not s.isl(g, p) and s.nm(p) not in NEVER | PAYOFF and 'construct' not in p.tags],
                              key=lambda p: (-('spent' in p.tags), s.pmv(p))):
                t = next((x for x in s.fetch_order(g) + list(g.lib) if x in g.lib and 'Artifact' in card(x)['type'] and mv(x) == s.pmv(sac) + 1), None)
                if t: g.pay('{2}'); bay.tapped = True; g.sacrifice(sac); g.lib.remove(t); g.rng.shuffle(g.lib); g.enter(t); g.stats['bay:' + t] += 1; break
        fair = next((p for p in g.bf if p.name == "Inventors' Fair" and not p.tapped), None)
        if fair and s.n_art(g) >= 3:
            fair.tapped = True
            if g.can_pay('{4}'):
                t = next((x for x in [SYNTH, MEM, 'Blightsteel Colossus'] if x in g.lib), None)
                if t: g.pay('{4}'); g.sacrifice(fair); g.lib.remove(t); g.hand.append(t); g.stats['fair'] += 1
                else: fair.tapped = False
            else: fair.tapped = False
        ruin = next((p for p in g.bf if p.name == 'Buried Ruin' and not p.tapped), None)
        if ruin:                                                          # {2}, {T}, sacrifice: an artifact card from our graveyard to hand - a payoff / missing combo piece first
            arts = [x for x in g.gy if 'Artifact' in card(x)['type']]
            import combo2
            t = combo2.missing_from(g, arts) or next((x for x in s.KEY + [SYNTH, MEM, 'Portal to Phyrexia', 'Blightsteel Colossus'] if x in arts), None) or max(arts, key=mv, default=None)
            if t:
                ruin.tapped = True
                if g.can_pay('{2}'): g.pay('{2}'); g.sacrifice(ruin); g.gy.remove(t); g.hand.append(t); g.stats['ruin:' + t] += 1
                else: ruin.tapped = False
        for p in [p for p in g.bf if p.name == 'Hangarback Walker' and not p.tapped and not p.sick]:
            if g.avail() - g.reserve() >= 1 and g.can_pay('{1}'): g.pay('{1}'); p.tapped = True; p.ctr += g.ctrx()
        for p in [p for p in g.bf if p.name == 'Walking Ballista']:
            while g.avail() - g.reserve() >= 4 and g.can_pay('{4}'): g.pay('{4}'); p.ctr += g.ctrx(); g.stats['ballista_grow'] += 1   # {4}: a +1/+1 counter
            if not g.early():                                              # remove a counter: 1 damage to any target - finish an opponent at or below its counters
                for k in sorted(g.alive(), key=lambda k: g.life[k]):
                    if p.ctr >= g.life[k] > 0:
                        n = g.life[k]; p.ctr -= n; g.life[k] = 0; g.lost_turn[k] += n; g.stats['ballista_ping_kill'] += 1
                if p.ctr <= 0 and p in g.bf: g.leave(p)                     # 0 toughness: it dies
        u = next((p for p in g.bf if p.name == 'Urza, Lord High Artificer'), None)       # {5}: shuffle, exile the top card, play it free this turn
        if u and g.avail() - g.reserve() >= 5 and g.can_pay('{5}') and g.lib:
            g.pay('{5}'); g.rng.shuffle(g.lib); x = g.lib.pop(0); g.stats['urza_free'] += 1
            if g.is_land(x):
                if g.drops_used < 1 + s.extra_drops(g): g.drops_used += 1; g.hand.append(x); g.play_land(x)
                else: g.stats['urza_wasted'] += 1                      # a land with no drop left: stays exiled
            elif 'Instant' in card(x)['type'] and g.PROTECT.search(g.text(x)): g.stats['urza_wasted'] += 1      # a counterspell with nothing to counter now: stays exiled
            else: s.resolve(g, x)
        sub = next((p for p in g.bf if p.name == 'Invasion Submersible' and 'exhausted' not in p.tags), None)   # exhaust - waterbend {3}: an artifact creature with three +1/+1 counters (idle artifacts help pay)
        if sub:
            idle = [q for q in s.improvisers(g) if q is not sub][:3]; need = 3 - len(idle)
            if g.avail() - g.reserve() >= need and g.can_pay('{%d}' % need) if need else True:
                if need: g.pay('{%d}' % need)
                for q in idle: q.tapped = True
                sub.tags |= {'exhausted', 'creature'}; sub.ctr += 3 * g.ctrx(); g.stats['submersible_crewed'] += 1
        ms = next((p for p in g.bf if p.name == 'Mind Stone' and not p.tapped), None)       # {1},{T}, sacrifice: draw - once the mana is no longer needed
        if ms and g.n_lands() >= 6:
            ms.tapped = True
            if g.avail() - g.reserve() >= 1 and g.can_pay('{1}'): g.pay('{1}'); g.sacrifice(ms); g.draw(1); g.stats['mindstone_draw'] += 1
            else: ms.tapped = False
        cam = next((p for p in g.bf if p.name == 'Sewer-veillance Cam'), None)
        if cam and g.avail() - g.reserve() >= 4 and g.can_pay('{3}{U}'): g.pay('{3}{U}'); g.sacrifice(cam); g.draw(2); g.stats['cam_draw'] += 1
    def end_step(s, g):
        r = next((p for p in g.bf if p.name == 'Academy Ruins' and not p.tapped), None)       # {1}{U},{T}: a key artifact from the graveyard back on top
        if r:
            x = next((c for c in (SYNTH, MEM, 'Portal to Phyrexia', MARVIN, 'Thran Dynamo', 'Nettlecyst') if c in g.gy), None)
            r.tapped = True
            if x and g.can_pay('{1}{U}'): g.pay('{1}{U}'); g.gy.remove(x); g.lib.insert(0, x); g.stats['ruins'] += 1
            else: r.tapped = False
        for p in [p for p in g.bf if p.name == "God-Pharaoh's Statue" or 'as:God-Pharaoh\'s Statue' in p.tags]: g.drain(1); g.stats['statue_drain'] += 1
        for p in [p for p in g.bf if p.name == 'Voltaic Servant']:          # untap target artifact: Marvin (one more activation)
            m = next((x for x in g.bf if x.name == MARVIN and x.tapped), None)
            if m: m.tapped = False; g.stats['untap_voltaic'] += 1; s.engine(g)
    def on_block(s, g, p):
        if p.name == 'Shield Sphere': p.t -= 1; g.stats['sphere_block'] += 1        # whenever it blocks: a -0/-1 counter
    def opp_end(s, g, k):
        if not (g.pod and g.pod.v2): return
        for p in [p for p in g.bf if p.name == 'Mystic Remora']:          # an opponent's noncreature spell: we draw unless they pay {4}
            n = g.pod.noncre_n[k] if hasattr(g.pod, 'noncre_n') else 0
            o = g.pod.opp[k] if g.pod.opp else None
            if n and o is not None and o.mana() - o.spent >= 4: g.stats['remora_paid'] += 1; continue      # they pay {4} when they can spare it
            if n: g.draw(1); g.stats['remora_draw'] += 1
        o = g.pod.opp[k] if g.pod.opp else None
        if o is not None and not o.dead and getattr(o, 'drawn_T', (-1, 0))[0] == g.T and o.drawn_T[1] >= 2:     # an opponent drew a second card this turn (their draw step + one more)
            for _ in range(sum(1 for p in g.bf if p.name == 'Faerie Mastermind')): g.draw(1); g.stats['mastermind_draw'] += 1
    # ---------------------------------------------------------------- combat
    def evasive(s, g, p):
        k = s.kws(g, p)
        return bool(k & {'flying', 'trample'}) or 'unblockable' in p.tags
    def nexus(s, g):
        """Nexus of Becoming, beginning of combat: draw, then exile an artifact or creature card from hand - a 3/3 Golem token copy of it."""
        for p in [p for p in g.bf if p.name == 'Nexus of Becoming']:
            g.draw(1)
            pref = [MEM, 'Blightsteel Colossus', 'Myr Battlesphere', 'Portal to Phyrexia', 'Thought Monitor', SYNTH, 'Metalwork Colossus', 'Panther Robot']
            c = next((c for c in pref if c in g.hand), None)
            if not c: continue
            g.hand.remove(c)
            t = g.enter(c, token=True, sick=True, p=3, t=3, tags=('creature', 'artifact', 'golem', 'as:' + c) + tuple(x for x in ('flying', 'trample', 'infect', 'indestructible') if x.title() in (card(c).get('kw') or [])))
            s.etb(g, t, c); s.artifact_entered(g, t); g.stats['nexus:' + c] += 1
    def combat(s, g):
        s.nexus(g)
        if getattr(g, 'tcc_emblem', False):
            tg = max((p for p in g.bf if 'construct' in p.tags or s.nm(p) in ('Blightsteel Colossus',)), key=lambda p: s.pw(g, p), default=None)
            if tg: tg.ctr += 3 * g.ctrx()
        anim = []
        mls = [p for p in g.bf if p.name in MANLAND and not p.tapped and 'animated' not in p.tags and (p.born < g.T or s.hasty(g, p))]   # a manland played this turn is summoning sick once animated (29 Nov audit)
        for p in mls: p.tapped = True                                      # {1} each from our other mana, not from the manlands themselves
        for p in sorted(mls, key=lambda p: p.name != 'Inkmoth Nexus'):
            if g.can_pay('{1}'):
                g.pay('{1}'); a, b, kw = MANLAND[p.name]; p.p, p.t = a, b; p.tags |= {'animated', 'creature', 'artifact'} | set(kw); anim.append(p)
        for p in mls: p.tapped = False
        if g.cyst is None and g.on('Nettlecyst') and g.can_pay('{2}'):
            best = max((p for p in g.bf if g.is_cre_perm(p) and not p.tapped and s.evasive(g, p) and p.name not in (ARCUM, MARVIN)), key=lambda p: s.pw(g, p), default=None)
            if best: g.pay('{2}'); g.cyst = best
        atk = [p for p in g.bf if g.is_cre_perm(p) and not p.tapped and (not p.sick or s.hasty(g, p) or p in anim)
               and p.name not in (ARCUM, MARVIN) and not (not p.token and re.search(r'(^|\n)Defender', g.text(p.name))) and s.pw(g, p) > 0]
        if g.on('Tezzeret the Seeker') and getattr(g, 'tzs_loy', 0) >= 5:     # -5: artifacts become 5/5 artifact creatures (old model: when it adds 10+)
            arts = [p for p in g.bf if s.is_art(g, p) and not s.isl(g, p) and not p.tapped and (not p.sick or s.hasty(g, p))]   # an artifact that entered this turn is summoning sick once animated (29 Nov audit)
            if sum(5 for _ in arts) > sum(s.pw(g, p) for p in atk) + 10:
                for p in arts: p.tags |= {'creature', 'five'}
                g.tzs_loy -= 5; g.stats['tzs_five'] += 1; atk = arts
        if not atk:
            s.unanimate(g, anim); return
        if g.on('Whirler Rogue'):                                          # tap two untapped artifacts: target creature can't be blocked
            idle = [p for p in g.bf if s.is_art(g, p) and not p.tapped and p not in atk and not g.is_cre_perm(p) and not s.mana_of(g, p)]
            for p in sorted([p for p in atk if not s.evasive(g, p)], key=lambda p: -s.pw(g, p))[:len(idle) // 2]: p.tags.add('unblockable'); g.stats['whirler'] += 1
        db = next((q for q in g.bf if q.name == 'Crashing Drawbridge' and not q.sick and not q.tapped), None)
        if db and any(p.sick and 'haste' not in s.kws(g, p) and p not in anim for p in atk): db.tapped = True; g.stats['drawbridge_haste'] += 1   # {T}: creatures gain haste
        for p in [p for p in atk if s.nm(p) == 'Colossal Whale']:           # attacks: exile a creature of the defending player (theirs comes back if the Whale leaves - not tracked)
            b = g.pod.best_threat({'creature'}) if g.pod and g.pod.v2 and g.pod.opp else None
            if b: b[1].remove(b[2], exile=True); g.stats['whale_exile'] += 1
        sphere = [p for p in atk if s.nm(p) == 'Myr Battlesphere']
        bonus = 0
        if sphere:
            myr = [p for p in g.bf if ('myr' in p.tags or (not p.token and 'Myr' in card(p.name)['type'])) and not p.tapped and p not in sphere]
            for q in myr: q.tapped = True
            atk = [p for p in atk if p not in myr]; bonus = len(myr)
            for sp in sphere: sp.tmp += bonus
        power = lambda p: s.pw(g, p) if 'five' not in p.tags else 5 + p.ctr
        s.HOLD_LIFE = 1 + s.has(g, "God-Pharaoh's Statue")                  # the end-step drain must not eliminate anyone before the floor
        hit, _ = s.swing(g, atk, power)
        dmg = sum(power(p) for p in hit if not s.infect(g, p))
        inf = sum(power(p) for p in hit if s.infect(g, p))
        for p in atk:                                                      # a blocked trampler still pushes damage past ~2 toughness
            if p not in hit and 'trample' in s.kws(g, p):
                if s.infect(g, p): inf += max(0, power(p) - 2)
                else: dmg += max(0, power(p) - 2)
        if bonus: dmg += bonus * len(sphere)                               # Battlesphere: X damage to the player it attacks
        tox = sum(1 for p in hit if not p.token and re.search(r'(^|\n)Toxic 1', g.text(p.name)) and not s.infect(g, p))   # Myr Convert: toxic 1 - a poison counter as well as its damage
        g.damage(dmg); s.poison(g, inf + tox)
        if any(s.art_cre(g, p) for p in hit):
            for _ in range(sum(1 for p in g.bf if p.name == 'Thopter Spy Network')): g.draw(1); g.stats['spy_draw'] += 1
        for p in atk:
            if 'vigilance' not in s.kws(g, p): p.tapped = True
            p.tags.discard('unblockable')
        for p in g.bf: p.tags.discard('five')
        s.unanimate(g, anim)
    def unanimate(s, g, anim):
        for p in anim: p.tags -= {'animated', 'creature', 'flying', 'infect'} | ({'artifact'} if 'Artifact' not in card(p.name)['type'] else set())
    def infect(s, g, p): return s.nm(p) in INFECT or 'infect' in p.tags
    def poison(s, g, n):
        """Infect damage to a player is poison counters; ten kills. Before the floor the pilot keeps everyone below ten."""
        while n > 0 and g.alive():
            al = g.alive(); k = max(al, key=lambda k: g.poison[k])
            room = 10 - g.poison[k]
            if g.early():
                ok = [x for x in al if 10 - g.poison[x] > 1]
                if not ok: g.stats['held_dmg'] += n; g.ready_T = min(g.ready_T, g.T); return
                k = max(ok, key=lambda k: g.poison[k]); room = 9 - g.poison[k]
            d = min(n, room); g.poison[k] += d; n -= d
            if g.poison[k] >= 10: g.life[k] = 0; g.stats['poison_kill'] += 1
    def after_wipe(s, g):
        if getattr(g, 'cyst', None) is not None and g.cyst not in g.bf: g.cyst = None
    def engine_target(s, g):
        """What the table's artifact removal hits: the Synthesizer, then the Memorial, Portal, Statue, Nexus (noncreature only)."""
        for n in (SYNTH, MEM, 'Portal to Phyrexia', "God-Pharaoh's Statue", 'Nexus of Becoming', MYCO, 'Thran Dynamo'):
            p = next((p for p in g.bf if p.name == n and not p.token), None)
            if p: return p
        return None
    def wipe_keep(s, g, n=1):
        return [p for p in g.bf if p.name == ARCUM][:n]

MOD = Arcum()
def run(deck, cmd, N=4000, seed=1, mode='gold'): return core.run(deck, cmd, MOD, N, seed, mode)

if __name__ == '__main__':
    d, c = core.load('../decks/' + (sys.argv[1] if len(sys.argv) > 1 else 'arcum_v54'))
    for mode in ('gold', 'pod'):
        K, ST = run(d, c, int(sys.argv[2]) if len(sys.argv) > 2 else 1000, 11, mode)
        print(mode, 'T6', core.cum(K, 6), 'T8', core.cum(K, 8), 'T10', core.cum(K, 10), 'podwin', K.pw,
              {k: round(v, 2) for k, v in sorted(ST.items()) if not k.startswith(('fetch:', 'disc:', 'held:', 'out:', 'tut:', 'miss:', 'cmd_by'))})
