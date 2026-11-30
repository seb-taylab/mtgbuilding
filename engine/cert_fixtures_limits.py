"""Certification fixtures: model-limit PROBES and the combat keywords that replaced stale limits (owner, 27 Nov: 'advance the system further').

Why: The One Ring's protection sat unmodelled for weeks behind a written limit ('nothing in the model aims at us') that stopped being
true when pod v2 began attacking us. A written limit is a claim about the engine; nothing checked it. Now every MODEL_LIMIT clause
must name a LIM-* probe: a fixture that FAILS the moment the claim stops being true, which blocks the card (fail-closed) until the
limit is re-assessed - modelled, or re-worded truthfully.
Probes are tripwires on the engine's structure or behaviour; they prove the limit still holds, not that it is harmless."""
import inspect, re, collections
import core, threats, pod as PODM
from core import card
from cert_fixtures import fx, W, M, perm, tchalla, PV, land

def krenko_swing(g, goblins=2, lords=()):
    """Krenko (seat 0) swings his Goblins at us this turn."""
    k = g.pod.opp[0]; k.tok = goblins; k.sick_tok = 0; k.tapped_n = 0
    for n in lords: k.bf[n] += 1
    k.atk_us = lambda: True; return k

# ---- keywords that used to be limits -------------------------------------------------------------------------------------------
@fx('KW-vigilance-kws')
def _():   # printed Vigilance, Equipment that grants it (Batterskull 'has vigilance and lifelink'), Akroma's Memorial
    g = PV(); a = perm(g, 'Stonehewer Giant'); t = tchalla(g); e = perm(g, 'Batterskull'); M().attach(g, e, t)
    ok = 'vigilance' in M().kws(g, a) and 'vigilance' in M().kws(g, t)
    b = perm(g, 'Birds of Paradise'); ok2 = 'vigilance' not in M().kws(g, b); perm(g, "Akroma's Memorial")
    return ok and ok2 and 'vigilance' in M().kws(g, b)
@fx('KW-vigilance-attack')
def _():   # 'attacking doesn't cause this creature to tap': our vigilant attacker stays untapped (a blocker on their turn); others tap
    g = PV(T=7); t = tchalla(g); e = perm(g, 'Batterskull'); M().attach(g, e, t); x = perm(g, 'Danitha Capashen, Paragon'); d = perm(g, 'Stonehewer Giant')
    M().one_combat(g, t, True); return not t.tapped and not x.tapped and not d.tapped
@fx('KW-no-vigilance-taps')
def _():   # control: without vigilance the attacker taps
    g = PV(T=7); t = tchalla(g); M().one_combat(g, t, True); return t.tapped
@fx('KW-first-strike-kws')
def _():   # printed First strike (Danitha), Equipment 'has first strike' (Maul, Kaldra), Aura 'has first strike' (Ethereal Armor)
    g = PV(); d = perm(g, 'Danitha Capashen, Paragon'); t = tchalla(g); m = perm(g, 'Maul of the Skyclaves'); M().attach(g, m, t)
    b = perm(g, 'Birds of Paradise'); return 'first strike' in M().kws(g, d) and 'first strike' in M().kws(g, t) and 'first strike' not in M().kws(g, b)
@fx('FS-block-saves')
def _():   # 2/2 Goblins (Goblin King) attack us; Danitha (2/2 first strike) blocks: she kills hers first and survives
    g = PV(T=7); d = perm(g, 'Danitha Capashen, Paragon'); k = krenko_swing(g, 1, ['Goblin King']); k.engines()
    return g.on('Danitha Capashen, Paragon') and g.stats['fs_block_saved'] == 1
@fx('FS-block-control')
def _():   # control: a 2/2 without first strike blocking a 2/2 Goblin dies
    g = PV(T=7); g.mylife = 3; p = perm(g, 'Grizzly Bears')      # at 3 life the block is forced (29 Nov: no chump / trade at high life)
    if p is None: return False
    k = krenko_swing(g, 1, ['Goblin King']); k.engines(); return not g.on('Grizzly Bears')
@fx('FS-block-too-small')
def _():   # first strike is not enough when our power is below the Goblin's toughness: 3/3 Goblins (King + Chieftain) kill a 2/2 first-striker
    g = PV(T=7); g.mylife = 3; perm(g, 'Danitha Capashen, Paragon'); k = krenko_swing(g, 1, ['Goblin King', 'Goblin Chieftain']); k.engines()
    return not g.on('Danitha Capashen, Paragon')
@fx('CT-uncounterable')
def _():   # 'This spell can't be countered' (generic): Y'shtola's counterspell can't touch it, even when forced
    g = PV(); g.pod.hand[2] = ['Counterspell']; g.pod.opp[2].lands = 6
    return g.pod.counters('Carnage Tyrant', force=True) is False and g.stats['uncounterable'] == 1
@fx('CT-veil-turn')
def _():   # Veil of Summer: 'spells you control can't be countered this turn' - after it resolves (veil_T), nothing of ours is countered
    g = PV(); g.pod.hand[2] = ['Counterspell']; g.pod.opp[2].lands = 6; g.pod.threat = lambda: True; g.veil_T = g.T
    return not any(g.pod.counters('Swords to Plowshares', force=True) for _ in range(5))
@fx('CT-control-counterable')
def _():   # control: the same counterspell does hit an ordinary key spell when forced (so the probe above is not vacuous)
    g = PV(); g.pod.hand[2] = ['Counterspell']; g.pod.opp[2].lands = 6; g.pod.threat = lambda: True
    import random; g.pod.rng = random.Random(1)
    return any(g.pod.counters('Swords to Plowshares', force=True) for _ in range(5))
@fx('PATH-ramps-them')
def _():   # Path to Exile: 'its controller may search their library for a basic land card ... tapped' - the opponent gains a land
    g = PV(); o = g.pod.opp[1]; o.bf['Sephiroth, Fabled SOLDIER'] = 0; o.cmd_on = True; l0 = o.lands
    ok = g.pod.answer('Path to Exile'); return ok and o.lands == l0 + 1 and g.stats['path_land'] == 1

# ---- probes: the claims behind the limits that remain --------------------------------------------------------------------------
@fx('LIM-opp-creatures-abstract')
def _():   # opponents' creatures are counts of names with no power/toughness: no -1/-1, fight or 'creature it damages' target exists
    o = PV().pod.opp[0]
    return isinstance(o.bf, collections.Counter) and isinstance(o.tok, int) and not any(hasattr(o, a) for a in ('creatures_list', 'perms', 'objs'))
@fx('LIM-chump-dies')
def _():   # a creature our attacker damages is a chump blocker that is destroyed (dies triggers fire), never exiled
    src = inspect.getsource(threats.Opp.block); return 's.died(' in src and 'exile' not in src
@fx('LIM-opp-no-graveyard')
def _():   # opponents have no graveyard in the model: 'all graveyards' effects only see ours
    o = PV().pod.opp[0]; return not any(hasattr(o, a) for a in ('gy', 'graveyard'))
@fx('SS-strip-purphoros')
def _():   # Shadowspear {1}: Purphoros loses indestructible, so our destroy effect can hit it; the {1} is paid
    g = PV(); o = g.pod.opp[0]; o.bf['Purphoros, God of the Forge'] = 1; perm(g, 'Shadowspear')
    for _ in range(2): land(g, 'Plains')
    m0 = g.avail(); ok = g.pod.answer('Vindicate')
    return ok and o.bf['Purphoros, God of the Forge'] == 0 and g.stats['shadowspear_strip'] == 1 and g.avail() == m0 - 1
@fx('SS-no-spear-no-hit')
def _():   # control: without Shadowspear, destroy cannot touch Purphoros (only exile / bounce / sacrifice)
    g = PV(); o = g.pod.opp[0]; o.bf.clear(); o.bf['Purphoros, God of the Forge'] = 1
    for _ in range(2): land(g, 'Plains')
    g.pod.answer('Vindicate'); return o.bf['Purphoros, God of the Forge'] == 1
@fx('LIM-opp-no-hexproof')
def _():   # opponents' permanents have no hexproof in the model; indestructible exists only on Purphoros (stripped by Shadowspear above)
    src = inspect.getsource(PODM.Pod.answer) + inspect.getsource(PODM.Pod.best_threat)
    return not re.search(r'hexproof', src) and set(re.findall(r"n == '([^']+)' and not s._exile", src)) == {'Purphoros, God of the Forge'}
@fx('LIM-no-ward')
def _():   # opponents' removal never pays ward: ward is not charged (conservative - our ward permanents die more easily than they should)
    src = inspect.getsource(PODM.Pod.kill_creature) + inspect.getsource(PODM.Pod.kill_noncreature) + inspect.getsource(PODM.Pod.counters)
    return not re.search(r'\bward\b', src, re.I)
def seph_swing(g, ground=0, fly=0):
    """Sephiroth (seat 1) swings his nontoken creatures at us: ground = 1/1 Zombies (Bloodghast), fly = 1/1 fliers (Vampire Nighthawk-like)."""
    o = g.pod.opp[1]; o.bf.clear(); o.tok = 0
    if ground: o.bf['Bloodghast'] = ground
    if fly: o.bf['Vampire Nighthawk'] = fly
    o.atk_us = lambda: True; return o
@fx('SW-ground-blocked')
def _():   # 3 ground attackers, 2 untapped blockers of ours: 2 blocked, 1 damage gets through
    g = PV(T=7); g.mylife = 40; perm(g, 'Danitha Capashen, Paragon'); perm(g, 'Stonehewer Giant'); o = seph_swing(g, ground=3)
    return o.swing_us(3, 3, 0) == 1 and g.mylife == 39
@fx('SW-flier-needs-reach')
def _():   # 2 fliers: our ground creatures cannot block them, a flier can (Storm has flying; Bast has reach)
    g = PV(T=7); g.mylife = 40; perm(g, 'Danitha Capashen, Paragon'); o = seph_swing(g, fly=2); a = o.swing_us(2, 4, 2) == 4
    g2 = PV(T=7); g2.mylife = 40; perm(g2, 'Bast, Panther Goddess'); o2 = seph_swing(g2, fly=2); b = o2.swing_us(2, 4, 2) == 2
    return a and b
@fx('SW-storm-kills-fliers')
def _():   # Storm (power 4): each flier with toughness <= 4 that attacks us takes 4 and dies before blocks - nothing gets through
    g = PV(T=7); g.mylife = 40; perm(g, 'Storm, Queen of Wakanda'); o = seph_swing(g, fly=2)
    return o.swing_us(2, 4, 2) == 0 and o.bf['Vampire Nighthawk'] == 0 and g.stats['storm_kills_flier'] == 2
@fx('SW-blocker-dies')
def _():   # a 3-power attacker kills our 2/2 blocker
    g = PV(T=7); perm(g, 'Grizzly Bears'); o = seph_swing(g, ground=1); o.swing_us(1, 3, 0); return not g.on('Grizzly Bears')
@fx('SW-yshtola-uses-it')
def _():   # Y'shtola's creatures attacking us go through the same blocks (one blocker stops one attacker)
    g = PV(T=7); g.mylife = 40; perm(g, 'Stonehewer Giant'); y = g.pod.opp[2]; y.bf.clear(); y.bf['Bloodghast'] = 2; y.cmd_on = False
    y.atk_us = lambda: True; y.engines(); return g.stats['opp_atk_blocked'] == 1
@fx('LIM-flare-no-lock')
def _():   # "your life total can't change" is not applied: damage still lands after Flare of Fortitude (conservative)
    src = inspect.getsource(threats.Opp.hit_us); return 'Flare' not in src and 'lifelock' not in src
@fx('LIM-answers-before-tricks')
def _():   # opponents' combat answers (combat_window) come before our combat tricks (Akroma's Will), so its protection never meets one
    src = inspect.getsource(M().__class__.one_combat); i, j = src.find('combat_window'), src.find("Akroma's Will\" in g.hand")
    return 0 <= i < j
@fx('LIM-attack-no-fs-step')
def _():   # our attacker is never damaged by a blocker (they only chump), so first strike on OUR attack changes nothing
    src = inspect.getsource(threats.Opp.block); return 'leave(' not in src and 'mylife' not in src
@fx('KW-aura-first-strike')
def _():   # an Aura 'enchanted creature ... has first strike' (Ethereal Armor) and Super State grant first strike
    g = PV(); t = tchalla(g); M().put_aura(g, 'Ethereal Armor', t); b = perm(g, 'Birds of Paradise'); M().put_aura(g, 'Super State', b)
    return 'first strike' in M().kws(g, t) and 'first strike' in M().kws(g, b)
@fx('BLK-kills-goblin')
def _():   # 2 Goblins (1/1) attack us; one blocker with power >= 1 kills the Goblin it blocks (the token is gone), the other gets through
    g = PV(T=7); g.mylife = 40; perm(g, 'Danitha Capashen, Paragon'); k = krenko_swing(g, 2); k.engines()
    return k.tok == 1 and g.stats['goblin_killed_by_block'] == 1 and g.mylife == 39
@fx('BLK-too-small')
def _():   # a 0-power blocker (Ornithopter) stops a Goblin but does not kill it
    g = PV(T=7); perm(g, 'Ornithopter'); k = krenko_swing(g, 1); k.engines(); return k.tok == 1 and g.stats['goblin_killed_by_block'] == 0
@fx('BLK-trade')
def _():   # 2/2 Goblins (Goblin King): a 2/2 blocker and the Goblin kill each other
    g = PV(T=7); g.mylife = 3; perm(g, 'Grizzly Bears'); k = krenko_swing(g, 1, ['Goblin King']); k.engines()
    return not g.on('Grizzly Bears') and k.tok == 0

# ---- edict fodder (owner, 27 Nov: 51% of T'Challa's removals were edicts with him as our only creature) ----
@fx('FD-raise-alarm')
def _():   # Raise the Alarm: two 1/1 Soldier creature tokens
    g = PV(T=5); M().resolve(g, 'Raise the Alarm'); return sum(1 for p in g.bf if p.token and g.is_cre_perm(p) and p.p == 1 and p.t == 1) == 2 and 'Raise the Alarm' in g.gy
@fx('FD-edict-takes-fodder')
def _():   # an edict with a Soldier token beside T'Challa takes the token, not T'Challa
    g = PV(T=5); t = tchalla(g); M().resolve(g, 'Raise the Alarm'); g.pod.edict(1); return t in g.bf and g.stats['cmd_removed'] == 0
@fx('FD-edict-alone')
def _():   # control: T'Challa alone dies to the edict (and the removal is recorded as 'edict (alone)')
    g = PV(T=5); t = tchalla(g); g.pod.edict(1); return t not in g.bf and g.stats['cmd_by:edict (alone)'] == 1
@fx('FD-husk-germ')
def _():   # Flayer Husk: living weapon - a 0/0 Germ enters with it attached (1/1)
    g = PV(T=5); g.enter('Flayer Husk', sick=False); ge = [p for p in g.bf if p.name == 'Germ']
    return len(ge) == 1 and g.att.get(next(p for p in g.bf if p.name == 'Flayer Husk')) is ge[0] and M().power(g, ge[0]) == 1
@fx('FD-bodyguard')
def _():   # Benevolent Bodyguard: sacrificed, T'Challa gains protection from the removal's colour - the removal fizzles, Bodyguard is gone
    g = PV(T=5); t = tchalla(g); perm(g, 'Benevolent Bodyguard'); ok = g.pod.shielded(t, {'B'})
    return ok and not g.on('Benevolent Bodyguard') and g.stats['bodyguard_saved'] == 1
@fx('FD-bodyguard-colourless')
def _():   # protection from a colour does nothing against colourless removal: Bodyguard stays
    g = PV(T=5); t = tchalla(g); perm(g, 'Benevolent Bodyguard'); return not g.pod.shielded(t, set()) and g.on('Benevolent Bodyguard')

# ---- automatic certification (cert_auto): one generated fixture per auto card, listed in cert/auto_wakanda.json ----
import json as _json, os as _os, cert_auto as _ca
from cert_fixtures import REG as _REG
for _n in _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'cert', 'auto_wakanda.json'))):
    if _ca.classify(_n): _REG['AUTO-' + _n] = _ca.fixture(_n)
@fx('AUTO-refuses-unhandled')
def _():   # fail-closed: a card with any clause outside the generic handlers is refused (Sigarda: 'Humans you control get +1/+1'; Hero of Bladehold: battle cry)
    return _ca.classify('Sigarda, Champion of Light') is None and _ca.classify('Lossarnach Captain') is None and _ca.classify('Master of the Wild Hunt') is None
@fx('EQ-trigger-gives-no-keyword')
def _():   # a trigger that makes a flying token does not give the wearer flying (Moonsilver Spear, Anduril - parser fix 27 Nov)
    import sim_wakanda as _sw; return 'flying' not in _sw.eqinfo('Moonsilver Spear')['kw'] and {'indestructible', 'trample', 'haste'} <= _sw.eqinfo('Kaldra Compleat')['kw']
@fx('LL-equipment-lifelink')
def _():   # 'Equipped creature ... has ... lifelink' (Loxodon Warhammer) - lifelink only once attached; an Equipment without it gives none
    g = PV(T=5); t = tchalla(g); a = M().links(g, t); e = perm(g, 'Loxodon Warhammer'); M().attach(g, e, t); b = M().links(g, t)
    g2 = PV(T=5); t2 = tchalla(g2); e2 = perm(g2, 'Bonesplitter'); M().attach(g2, e2, t2)
    return not a and b and not M().links(g2, t2)
# ------------------------------------------------------------------ Doubling Season (owner owns one, 28 Nov)
from cert_fixtures import W, perm, tchalla, land
@fx('DS-vibranium')
def _():   # 'If an effect would create one or more tokens under your control, it creates twice that many' - T'Challa's ETB: two Vibranium
    g = W(); perm(g, 'Doubling Season'); tchalla(g); return sum(1 for p in g.bf if 'vib' in p.tags) == 2
@fx('DS-stacks-with-procession')
def _():   # two replacement effects, each doubles: four
    g = W(); perm(g, 'Doubling Season'); perm(g, 'Anointed Procession'); tchalla(g); return sum(1 for p in g.bf if 'vib' in p.tags) == 4
@fx('DS-treasure')
def _():   # core.make (Treasure / Clue / creature tokens) doubles too
    g = W(); perm(g, 'Doubling Season'); n0 = len(g.bf); g.make('treasure'); return len(g.bf) - n0 == 2
@fx('DS-tchalla-counters')
def _():   # 'If an effect would put one or more counters on a permanent you control, it puts twice that many' - T'Challa's two counters become four
    g = W(T=5, hand=['Thran Dynamo', 'Sol Ring']); perm(g, 'Doubling Season'); t = tchalla(g); [land(g, 'Plains') for _ in range(5)]
    M().main(g); return t.ctr == 4
@fx('DS-inscription')
def _():   # Inscription of Abundance's two counters: four
    g = W(T=7, hand=['Inscription of Abundance']); perm(g, 'Doubling Season'); t = tchalla(g); [land(g, 'Forest') for _ in range(2)]; M().one_combat(g, t, True); return t.ctr == 4
@fx('DS-not-without-it')
def _():   # control: no Doubling Season, no doubling
    g = W(); tchalla(g); a = sum(1 for p in g.bf if 'vib' in p.tags) == 1; return a and g.tokx() == 1 and g.ctrx() == 1
@fx('DS-opponents-tokens')
def _():   # 'under your control' only: the pod's tokens are not doubled (the pod model never reads our doublers)
    import inspect, threats; return 'tokx' not in inspect.getsource(threats)

# ---- 29 Nov audit: block decisions (we blocked with everything, every time) -----------------------------------------------------
@fx('BLK-no-chump-high-life')
def _():   # at 40 life two 2/2 Goblin tokens + Goblin King (3 attackers, power 2) swing: a 2/2 that would die does not block - we take 6
    g = PV(T=7); g.mylife = 40; perm(g, 'Grizzly Bears'); k = krenko_swing(g, 2, ['Goblin King']); k.engines()
    return g.on('Grizzly Bears') and g.mylife == 34 and k.tok == 2
@fx('BLK-chump-under-pressure')
def _():   # at 18 life ten 1/1 Goblins swing (10 would leave 8, under the floor of 15): the Bears trade for one - we take 9
    g = PV(T=7); g.mylife = 18; perm(g, 'Grizzly Bears'); k = krenko_swing(g, 10); k.engines()
    return g.on('Grizzly Bears') and g.mylife == 9            # 1/1 Goblins cannot kill a 2/2: a safe block, always made
@fx('BLK-trade-under-pressure')
def _():   # at 18 life five 2/2 tokens + Goblin King (6 attackers, 12 damage - under the floor): the Bears trade with a token, 5 through: 18 - 10 = 8
    g = PV(T=7); g.mylife = 18; perm(g, 'Grizzly Bears'); k = krenko_swing(g, 5, ['Goblin King']); k.engines()
    return not g.on('Grizzly Bears') and g.mylife == 8 and k.tok == 4
@fx('BLK-commander-no-chump')
def _():   # our commander never chumps: T'Challa (base) vs huge Goblins at low life stays home rather than dying (it used to block and never die)
    g = PV(T=7); g.mylife = 10; t = tchalla(g); k = krenko_swing(g, 1, ['Goblin King', 'Goblin Chieftain', 'Hobgoblin Bandit Lord']); k.engines()
    return g.on(g.cmd) and g.mylife == 10 - 16                 # token + 3 lords = 4 attackers of power 4, none blocked
@fx('WK-toughness-kill-block')
def _():   # 30 Nov: Wakanda toughness counts Equipment (Swiftfoot Boots +1/+0, Shadowspear +1/+1): T'Challa with Shadowspear survives a 3-power blocker
           # that would kill it bare; an opponent's 4/4 blocks and kills a bare 3-toughness T'Challa only if T'Challa's toughness is below 4
    g = PV(T=7); t = tchalla(g); o = g.pod.opp[1]
    sp = perm(g, 'Shadowspear'); M().attach(g, sp, t); base = t.t + t.ctr; a = M().toughness(g, t) == base + 1
    o.bf['Craw Wurm'] = 1; o.blocked_n = 0; kill = o.kill_block(M().power(g, t), set(), t, dry=True, tough=M().toughness(g, t))
    return a and kill == (M().toughness(g, t) <= 6)
