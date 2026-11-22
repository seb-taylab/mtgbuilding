"""Shared goldfish / disruption core for the deck sims (Landfall-Aesi, Winota, Korvold, Yuriko).

Scope (stated, not hidden):
- 3 opponents x 40 life. A game is won when every opponent is at 0 life or has taken 21 commander damage.
- Mana: each producer has a colour set and an amount; colourless/generic is paid last. Fetchlands crack at once.
- Card behaviour comes from a deck module (engine + kill). The core only knows lands, mana producers,
  land-search ramp, plain "draw N" spells, and which cards are held up as protection.
- Modes:  gold    = nobody interacts.
          disrupt = commander removed once on T3-6 (p .5), creature wipe on T5-7 (p .6),
                    the lethal turn is stopped once (p .3), blockers from T4 (k = 1..3).
          pod     = same but harsher (wipe .68, commander .75, lethal stop .4, engine removal .5).
  Held protection (counterspells, Heroic Intervention-type) can stop a removal/wipe/lethal-stop if its mana is open.
- Results are for comparing versions of the same deck, not exact win turns. Calibration status: assumed (0 logged games).
"""
import json, os, random, re, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
IVAL = float(os.environ.get('IVAL', '0.4'))   # turns the fastest opponent is slowed per answer we spend on them (0 = old model)
ICAP = 1.2; IQ = 0.5; CCAP = 2.4; ANN = 0.3   # CCAP: total delay cap once board-control engines count; ANN: delay per annihilator point per attack
CTRL_ETB = re.compile(r'(when|whenever)[^.]*enters[^.]*(destroy|exile) (up to one )?(other |another )?target (creature|artifact|enchantment|permanent|nonland|planeswalker)', re.I)
FLICKER = re.compile(r'exile (another )?target (creature|nonland permanent|permanent) you control, then return', re.I)
# (ICAP: max delay from instant answers per game; IQ: chance per opp round a threat worth answering appears)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import decklist as DL
U, IDX = DL.universe()

PROF = {'gold': dict(cmd=0, wipe=0, stop=0, engine=0, block=False),
        'disrupt': dict(cmd=.5, wipe=.6, stop=.3, engine=.0, block=True),
        'pod': dict(cmd=.75, wipe=.68, stop=.4, engine=.5, block=True),
        # archenemy: the table has spotted us as the threat and focuses us - a second commander removal, a second lethal stop.
        # Why: measured 4-player data shows even decks two brackets above the table win only ~30%, i.e. leaders get ganged up on.
        'arch': dict(cmd=.9, wipe=.8, stop=.6, engine=.7, block=True, again=.6, stops=2)}
KEEP_MODE = 'smart'   # 'smart' uses the deck module's keep() rule
NUM = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}
WUBRG = 'WUBRG'

def card(n):
    return U[IDX[n.lower()]]

def pips(cost):
    c = collections.Counter()
    for sym in re.findall(r'\{([^}]+)\}', cost or ''):
        if sym.isdigit(): c['G#'] += int(sym)
        elif sym in WUBRG: c[sym] += 1
        elif sym == 'C': c['C'] += 1
        elif sym == 'X': pass
        elif '/' in sym:
            a, b = sym.split('/')
            c[a if a in WUBRG else 'G#'] += 1 if a in WUBRG else 1
    return c

class Perm:
    __slots__ = ('name', 'sick', 'tapped', 'p', 't', 'ctr', 'token', 'tags', 'tmp')
    def __init__(s, name, sick=True, token=False, p=0, t=0, tags=()):
        s.name, s.sick, s.tapped, s.token = name, sick, False, token
        s.p, s.t, s.ctr, s.tags, s.tmp = p, t, 0, set(tags), 0

class Game:
    def __init__(s, deck, cmd, mod, rng, mode='gold', maxT=14):
        if mode == 'mix': mode = 'arch' if rng.random() < 0.5 else 'pod'   # half the games the table focuses us
        s.rng, s.mod, s.mode, s.prof, s.maxT = rng, mod, mode, PROF[mode], maxT
        s.cmd = cmd; s.ci = set(card(cmd)['ci'])
        s.lib = [c for c in deck if c != cmd]; rng.shuffle(s.lib)
        s.hand, s.gy, s.bf, s.lands = [], [], [], []
        s.cmd_zone, s.tax = True, 0
        s.life = [40, 40, 40]; s.cdmg = [0, 0, 0]; s.lost_turn = [0, 0, 0]
        s.T = 0; s.drops_used = 0; s.pool_left = 0; s.stop_used = False
        s.cmd_out_T = rng.choice([3, 4, 5, 6]) if rng.random() < s.prof['cmd'] else 99
        s.wipe_T = rng.choice([5, 6, 7]) if rng.random() < s.prof['wipe'] else 99
        s.eng_T = rng.choice([4, 5, 6, 7]) if rng.random() < s.prof['engine'] else 99
        s.stop_p = s.prof['stop']; s.stats = collections.Counter(); s.delay = 0.0
        s.cmd_out_T2 = s.cmd_out_T + rng.choice([2, 3]) if s.prof.get('again') and s.cmd_out_T < 99 and rng.random() < s.prof['again'] else 99
        s.mulligan()
        mod.setup(s)

    # ---------------- library ----------------
    def mulligan(s):
        for size in (7, 7, 6):
            hand = s.lib[:7]
            nl = sum(1 for c in hand if s.is_land(c))
            keep = s.mod.keep(s, hand) if hasattr(s.mod, 'keep') and KEEP_MODE == 'smart' else 2 <= nl <= 5
            if keep or size == 6:
                s.hand = hand; s.lib = s.lib[7:]; s.stats['open_lands'] = nl
                if size == 6:   # put the worst card on the bottom
                    worst = max(s.hand, key=lambda c: (s.is_land(c) and nl > 3, card(c)['mv']))
                    s.hand.remove(worst); s.lib.append(worst)
                return
            s.rng.shuffle(s.lib); s.stats['mull'] += 1
    def draw(s, n=1):
        for _ in range(n):
            if not s.lib: s.decked = True; return
            s.hand.append(s.lib.pop(0)); s.stats['drawn'] += 1

    # ---------------- card facts ----------------
    def is_land(s, c): return 'Land' in card(c)['type'] and not card(c)['type'].startswith('Land Creature') or c == 'Dryad Arbor'
    def is_cre(s, c): return 'Creature' in card(c)['type']
    def text(s, c): return (card(c)['text'] or '')
    def on(s, n): return any(p.name == n for p in s.bf)
    def count(s, pred): return sum(1 for p in s.bf if pred(p))

    def land_colours(s, c):
        u = card(c); prod = set(u.get('prod') or [])
        if 'any' in prod or not prod and re.search(r'search your library for a', s.text(c), re.I): return set(s.ci) | {'C'}
        return {x for x in prod if x in WUBRG or x == 'C'} or {'C'}
    def producer(s, c):
        """(colours, amount) if a nonland permanent taps for mana."""
        t = s.text(c)
        m = re.search(r'\{T\}(?:, [^:]*)?: Add ([^.]*)', t)
        if not m or 'Land' in card(c)['type']: return None
        add = m.group(1)
        if 'any color' in add or 'any one color' in add: cols = set(s.ci)
        else: cols = set(re.findall(r'\{([WUBRGC])\}', add)) or {'C'}
        amt = max(1, len(re.findall(r'\{[WUBRGC]\}', add)))
        if re.search(r'Add \{[WUBRGC]\} or \{', add) or ' or ' in add: amt = 1
        return cols, amt

    # ---------------- mana ----------------
    def sources(s):
        out = []
        for p in s.bf:
            if p.tapped: continue
            if 'land' in p.tags:
                if not p.token and 'Land' not in card(p.name)['type'] and s.is_cre(p.name):
                    if p.sick: continue                      # creature-land (Ashaya Forest) still summoning sick
                    pr = s.producer(p.name); out.append([p, {'G'} | (pr[0] if pr else set()), max(1, pr[1] if pr else 1)])
                else: out.append([p, s.land_colours(p.name), 1])
            elif 'treasure' in p.tags: out.append([p, set(s.ci), 1])
            else:
                if p.name == 'Mox Opal' and sum(1 for q in s.bf if 'Artifact' in (card(q.name)['type'] if not q.token else '') or 'artifact' in q.tags) < 3: continue
                if p.name == 'Mox Amber' and not any((not q.token) and 'Legendary' in card(q.name)['type'] and ('Creature' in card(q.name)['type'] or 'Planeswalker' in card(q.name)['type']) for q in s.bf): continue
                pr = s.producer(p.name) if not p.token else None
                if pr and not (p.sick and s.is_cre(p.name)): out.append([p, pr[0], pr[1]])
        return out
    def avail(s): return sum(a for _, _, a in s.sources())
    def pay(s, cost, extra_generic=0, dry=False):
        need = pips(cost); gen = need.pop('G#', 0) + extra_generic + need.pop('C', 0)
        src = sorted(s.sources(), key=lambda x: (len(x[1]), 'treasure' in x[0].tags))
        used = []
        for col, k in need.items():
            for _ in range(k):
                hit = next((x for x in src if col in x[1] and x not in used), None)
                if not hit: return False
                used.append(hit)
        rest = [x for x in src if x not in used]
        rest.sort(key=lambda x: ('treasure' in x[0].tags, -x[2]))
        g = gen - sum(x[2] - 1 for x in used)   # multi-mana producers used for a pip pay extra generic
        for x in rest:
            if g <= 0: break
            used.append(x); g -= x[2]
        if g > 0: return False
        if not dry:
            for p, _, _ in used:
                p.tapped = True
                if 'treasure' in p.tags: s.sacrifice(p)
        return True
    def can_pay(s, cost, extra=0): return s.pay(cost, extra, dry=True)

    # ---------------- permanents ----------------
    def enter(s, c, token=False, sick=True, tags=(), p=None, t=None):
        u = card(c) if not token else None
        pw = p if p is not None else _int(u['p']) if u else 0
        tg = t if t is not None else _int(u['t']) if u else 0
        perm = Perm(c, sick=sick, token=token, p=pw, t=tg, tags=tags)
        if u and 'Haste' in (u.get('kw') or []): perm.sick = False
        s.bf.append(perm)
        if not token:
            if hasattr(s.mod, 'generic_etb'): s.mod.generic_etb(s, perm)
            if IVAL and s.T >= 3 and s.prof['wipe'] and 'you control' not in (u['text'] or '').split('enters')[-1][:90] and CTRL_ETB.search(u['text'] or ''):
                s.delay = min(CCAP, s.delay + IVAL); s.stats['etb_answers'] += 1      # removal stapled to a body (Solitude, Skyclave Apparition)
            s.mod.on_enter(s, perm)
        else: s.mod.on_token(s, perm)
        return perm
    def leave(s, perm, to='gy'):
        if perm in s.bf: s.bf.remove(perm)
        if perm.token: return
        if perm.name == s.cmd: s.cmd_zone = True; s.tax += 2; return
        if to == 'gy': s.gy.append(perm.name)
    def sacrifice(s, perm):
        s.leave(perm); s.mod.on_sac(s, perm)
    def make(s, kind, n=1):
        for _ in range(n):
            if kind in ('treasure', 'clue', 'food'):
                s.enter(kind.title(), token=True, sick=False, tags=('artifact', kind))
            else:
                p, t, tags = kind
                s.enter(tags[0] if tags else 'Token', token=True, p=p, t=t, tags=('creature',) + tuple(tags))

    # ---------------- lands ----------------
    def play_land(s, c):
        s.hand.remove(c); t = s.text(c)
        tapped = bool(re.search(r'enters tapped', t)) and not re.search(r'unless|you may pay', t)
        perm = s.enter(c, sick=False, tags=('land',)); perm.tapped = tapped
        s.landfall(perm)
        if re.search(r'Sacrifice (this land|it|' + re.escape(c) + r'): Search your library for', t) or \
           re.search(r'\{T\}, Sacrifice [^:]*: Search your library for', t):
            s.fetch_crack(perm)
    def fetch_crack(s, perm):
        s.sacrifice(perm)
        tgt = next((c for c in s.lib if s.is_land(c) and 'Basic' in card(c)['type']), None) or \
              next((c for c in s.lib if s.is_land(c) and not re.search('search your library', s.text(c), re.I)), None)
        if tgt:
            s.lib.remove(tgt); p = s.enter(tgt, sick=False, tags=('land',)); s.landfall(p)
    def put_lands(s, n, tapped=True, from_hand=False):
        for _ in range(n):
            pool = s.hand if from_hand else s.lib
            tgt = next((c for c in pool if s.is_land(c) and 'Basic' in card(c)['type']), None) or \
                  next((c for c in pool if s.is_land(c)), None)
            if not tgt: return
            pool.remove(tgt); p = s.enter(tgt, sick=False, tags=('land',)); p.tapped = tapped; s.landfall(p)
    def landfall(s, perm):
        s.stats['landfall'] += 1; s.mod.on_land(s, perm)
    def n_lands(s): return s.count(lambda p: 'land' in p.tags)

    # ---------------- damage / win ----------------
    def alive(s): return [k for k in range(3) if s.life[k] > 0 and s.cdmg[k] < 21]
    def dead(s): return not s.alive()
    def drain(s, n):
        for k in s.alive(): s.life[k] -= n; s.lost_turn[k] += n
    def damage(s, n, cmd=False):
        """Assign n damage to the opponent closest to death (commander damage counts toward 21)."""
        while n > 0 and s.alive():
            k = min(s.alive(), key=lambda k: min(s.life[k], 21 - s.cdmg[k] if cmd else 99))
            room = min(s.life[k], (21 - s.cdmg[k]) if cmd else s.life[k])
            d = min(n, room); s.life[k] -= d; s.lost_turn[k] += d
            if cmd: s.cdmg[k] += d
            n -= d

    # ---------------- protection held up ----------------
    PROTECT = re.compile(r'Counter target|counter target spell|gain(s)? indestructible|protection from|phase out|hexproof|change the target', re.I)
    SINGLE = re.compile(r'(?<!any number of )target (creature|permanent|artifact)[^.]*you control', re.I)
    SWAP = re.compile(r'choose new targets|change the target', re.I)
    def try_protect(s, kind='any'):
        """kind: 'wipe' (mass removal), 'target' (one-target removal), 'stop' (lethal answered).
        Returns 'all' (fully stopped), 'one' (single-target protection used on a wipe: only the commander survives) or False."""
        best = None
        for c in list(s.hand):
            t = s.text(c)
            if 'Instant' not in card(c)['type']: continue
            swap = bool(s.SWAP.search(t)) and 'target spell' in t
            if not (s.PROTECT.search(t) or swap): continue
            if swap and kind == 'wipe': continue            # redirect spells do nothing to a wrath
            free = 'without paying its mana cost' in t and not s.cmd_zone or 'rather than pay' in t
            if not (free or s.pool_left >= card(c)['mv']): continue
            single = bool(s.SINGLE.search(t)) and not re.search(r'counter target', t, re.I)
            res = 'one' if (single and kind == 'wipe') else 'all'
            if best is None or (res == 'all' and best[1] == 'one'): best = (c, res, free)
        if not best: return False
        c, res, free = best
        s.hand.remove(c); s.gy.append(c)
        if not free: s.pool_left -= int(card(c)['mv'])
        s.stats['protected'] += 1
        return res

    # ---------------- turn ----------------
    def cast_cmd_cost(s): return s.tax
    def run(s):
        while s.T < s.maxT:
            s.T += 1; s.lost_turn = [0, 0, 0]; s.drops_used = 0
            for p in s.bf: p.tapped = False; p.sick = False; p.tmp = 0
            s.mod.upkeep(s)
            if s.dead(): return s.T
            if s.T > 1: s.draw(1)
            s.mod.main(s)
            if s.dead(): return s.T
            before = [l for l in s.life]
            s.mod.combat(s)
            if s.dead():
                if s.rng.random() < s.stop_p and s.stop_used < s.prof.get('stops', 1) and not s.try_protect('stop'):
                    s.stop_used += 1; s.life = before; s.stats['lethal_stopped'] += 1
                else: return s.T
            s.mod.main(s, second=True)
            s.mod.end_step(s)
            if s.dead(): return s.T
            s.pool_left = s.avail()
            s.opponents_turns()
        return 99
    def opponents_turns(s):
        if s.T + 1 in (s.cmd_out_T, s.cmd_out_T2) and not s.cmd_zone:
            if any(p.name in ('Swiftfoot Boots', 'Lightning Greaves', 'Whispersilk Cloak') for p in s.bf) and s.rng.random() < .6:   # hexproof/shroud stops targeted removal, not edicts or bounce-all
                s.stats['shielded'] += 1
            elif not s.try_protect('target'):
                p = next(p for p in s.bf if p.name == s.cmd); s.leave(p); s.stats['cmd_removed'] += 1
        if s.T + 1 == s.wipe_T:
            spirit = next((p for p in s.bf if p.name in ('Selfless Spirit',)), None)
            if spirit:                                    # sac it in response: everything else survives
                s.leave(spirit); s.stats['protected'] += 1
            else:
                r = s.try_protect('wipe')
                if r != 'all':
                    hook = getattr(s.mod, 'before_wipe', None)
                    if hook: hook(s)
                    keep = s.mod.engine_target(s) if r == 'one' else None
                    for p in [p for p in s.bf if s.is_cre_perm(p) and 'indestructible' not in p.tags and p is not keep]: s.leave(p)
                    s.stats['wiped'] += 1
                    s.mod.after_wipe(s)
        if s.T + 1 == s.eng_T:
            tgt = s.mod.engine_target(s)
            if tgt and not s.try_protect('target'): s.leave(tgt); s.stats['engine_removed'] += 1
        s.interact()
    REMOVAL = re.compile(r'(destroy|exile) target (creature|artifact|enchantment|permanent|nonland|planeswalker)|return target (creature|nonland permanent|permanent)[^.]*to its owner.s hand|counter target (spell|creature spell|noncreature spell|artifact)', re.I)
    def interact(s):
        """Spend leftover mana on an opponent's threat: each answer slows the fastest opponent by IVAL turns (capped)."""
        if not IVAL or s.prof['wipe'] == 0 or s.T < 3: return
        for p in s.bf:                                   # annihilator: every attack strips permanents from the defender
            if p.token or p.sick: continue
            m = re.search(r'Annihilator (\d)', s.text(p.name))
            if m: s.delay = min(CCAP, s.delay + ANN * int(m.group(1))); s.stats['annihilate'] += 1
        etb = any(not p.token and CTRL_ETB.search(s.text(p.name)) for p in s.bf)
        if etb and s.delay < CCAP:                       # flicker a removal body at instant speed = a second answer
            f = next((c for c in s.hand if 'Instant' in card(c)['type'] and FLICKER.search(s.text(c)) and s.pool_left >= card(c)['mv']), None)
            if f and s.rng.random() < IQ:
                s.hand.remove(f); s.gy.append(f); s.pool_left -= int(card(f)['mv']); s.delay = min(CCAP, s.delay + IVAL); s.stats['flicker_answers'] += 1
        if s.delay >= ICAP or s.rng.random() > IQ: return
        opts = []
        for c in s.hand:
            u = card(c); t = s.text(c)
            if 'Instant' not in u['type'] or not s.REMOVAL.search(t): continue
            if re.search(r'target (creature|permanent)[^.]*you control', t) and not re.search(r'(destroy|exile) target', t, re.I): continue
            free = 'rather than pay' in t
            if not (free or s.pool_left >= u['mv']): continue
            ctr = bool(re.search(r'counter target', t, re.I))
            if ctr and sum(1 for x in s.hand if 'Instant' in card(x)['type'] and s.PROTECT.search(s.text(x))) < 2: continue   # keep the last counter as protection
            opts.append((ctr, u['mv'], c, free))
        if not opts: return
        ctr, mv, c, free = min(opts)
        s.hand.remove(c); s.gy.append(c)
        if not free: s.pool_left -= int(mv)
        s.delay = min(ICAP, s.delay + IVAL); s.stats['answers'] += 1
    def is_cre_perm(s, p): return 'creature' in p.tags or (not p.token and s.is_cre(p.name)) or 'animated' in p.tags
    def blockers(s):
        if not s.prof['block']: return 0
        return min(3, max(0, (s.T - 1) // 2))

def _int(x):
    try: return int(x)
    except Exception: return 0

def run(deck, cmd, mod, N=4000, seed=1, mode='gold', maxT=14, trace=False):
    rng = random.Random(seed); K = collections.Counter(); ST = collections.Counter(); pw = 0.0; G = []
    for _ in range(N):
        g = Game(deck, cmd, mod, random.Random(rng.random()), mode, maxT)
        t = g.run(); K[t] += 1; ST.update(g.stats)
        w = _pwin(max(t, FLOOR), g.delay) if t < 99 else 0.0
        pw += w
        if trace: G.append((t, w, g.stats.get('mull', 0), g.stats.get('open_lands', 0)))
    R = KDist({t: v / N for t, v in K.items()}); R.pw = round(100 * pw / N, 1); R.games = G
    return R, {k: v / N for k, v in ST.items()}

class KDist(dict): pw = None; games = None
FLOOR = int(os.environ.get('FLOOR', '6'))   # house rule: everybody plays a turn 6 - earlier kills are held back to turn 6
SEAT = os.environ.get('SEAT', 'avg')   # avg = random seat (default) | first = we always act before a tied opponent | last = always after
def _tab():
    """Fastest-opponent kill turn -> {how many opponents kill on that same turn: games}. Seat order decides same-turn races."""
    global _TAB
    if _TAB is None:
        sys.path.insert(0, os.path.join(HERE, 'oneoff_wakanda')); import opp_sim as O
        D = O.dists(8000, seed=7); _TAB = collections.defaultdict(collections.Counter)
        for trio in zip(*D.values()):
            m = min(trio); _TAB[m][sum(1 for x in trio if x == m)] += 1
    return _TAB
def _tie(cnt, seat=None):
    """P(we act before every opponent that kills on the same turn). Random seat: 1/(k+1) for k tied opponents."""
    seat = seat or SEAT; n = sum(cnt.values())
    if not n: return 0.0
    if seat == 'first': return 1.0
    if seat == 'last': return 0.0
    return sum(v / (k + 1) for k, v in cnt.items()) / n
def _pwin(t, d=0.0, seat=None):
    """P(we kill on turn t before the fastest opponent), opponents slowed by d turns (linear between whole shifts)."""
    tab = _tab(); n = sum(sum(c.values()) for c in tab.values()); lo = int(d); f = d - lo
    def at(sh):
        e = tab.get(t - sh)
        return sum(sum(c.values()) for k, c in tab.items() if k + sh > t) / n + (_tie(e, seat) * sum(e.values()) / n if e else 0.0)
    return (1 - f) * at(lo) + f * at(lo + 1)

def cum(K, t): return round(100 * sum(v for k, v in K.items() if k <= t), 1)

_TAB = None
def podwin(K, shift=0, seat=None):
    """Chance we win before the fastest opponent in the assumed pod (opp_sim models); same-turn races go by seat order."""
    if shift == 0 and seat is None and getattr(K, 'pw', None) is not None: return K.pw
    return round(100 * sum(p * _pwin(max(t, FLOOR), shift, seat) for t, p in K.items() if t < 99), 1)

def load(deckname):
    L = DL.load(deckname); cmd = next(n for q, n, c in L if c)
    deck = [n for q, n, c in L for _ in range(q)]
    return [card(n)['name'] for n in deck], card(cmd)['name']
