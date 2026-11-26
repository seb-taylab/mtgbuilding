"""Synergy map: which cards in the legal pool link to a deck (owner, 26 Nov: 'upgrade and improve' - find synergy instead of hand-picking).
python3 tools/synergy.py <deck> [top N] [--json out]

Every card's Oracle text is read for ROLES it PRODUCES (makes artifacts, makes tokens, is a non-Human attacker, has an ETB...) and
roles it CONSUMES (counts artifacts, doubles triggers, rewards extra combats...). A pool card's link score with the deck is
  sum over roles of  produces(card, r) * consumers_in_deck(r)  +  consumes(card, r) * producers_in_deck(r)
with the commander's links weighted x3 (it is always there). Only cards inside the commander's colour identity, not in the deck,
not on the house red lines (monarch / initiative), mana value <= 7. The score is a lead list for certification and the engine search -
not a verdict: the engine decides."""
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decklist as DL

R = {   # role: (produce pattern, consume pattern) - both on lower-cased Oracle text; None = by type line (below)
 'artifact':   (r'create[^.]*artifact[^.]*token|treasure token|clue token|vibranium token', r'for each artifact|artifacts? you control|whenever an artifact[^.]*enters|metalcraft|improvise|affinity for artifacts|three or more artifacts'),
 'token':      (r'\bcreate[^.]*token', r'(whenever|if) [^.]*tokens?[^.]*(enter|would be created)|create twice that many|tokens you control get'),
 'human':      (None, r'\bhumans?\b(?! soldier)'),
 'nonhuman_attacker': (None, r'non-human creatures? you control attacks|whenever a non-human'),
 'etb':        (r'when [^.]*enters', r'triggers an additional time|exile (another )?target creature[^.]*return (it|that card) to the battlefield|blink'),
 'attack_trigger': (r'whenever [^.]* attacks', r'additional combat phase|untap all (attacking )?creatures'),
 'extra_combat': (r'additional combat phase', r'whenever [^.]* attacks'),
 'equipment':  (None, r'equipped creature|equipment you control|equip abilities|attach (it|target equipment)|equipment spell'),
 'counters':   (r'\+1/\+1 counters?', r'proliferate|with (a )?\+1/\+1 counter|counters? on it'),
 'lifegain':   (r'lifelink|you gain \d+ life|gain life', r'whenever you gain life|if you gained life'),
 'dies':       (r'sacrifice (a|another) creature', r'whenever [^.]*dies'),
 'cast_spell': (r'instant|sorcery', r'whenever you cast'),
 'go_wide':    (r'create (two|three|four|x|\d+)[^.]*creature tokens?', r'for each creature you control|creatures you control get \+'),
}
def roles(c):
    """(produces set, consumes set) for one card."""
    t = (c['text'] or '').lower(); ty = c['type']; P, Q = set(), set()
    for r, (pp, qq) in R.items():
        if pp and re.search(pp, t): P.add(r)
        if qq and re.search(qq, t): Q.add(r)
    if 'Artifact' in ty: P.add('artifact')
    if 'Equipment' in ty: P.add('equipment')
    if 'Creature' in ty and 'Human' in ty: P.add('human')
    if 'Creature' in ty and 'Human' not in ty: P.add('nonhuman_attacker')
    if 'Instant' in ty or 'Sorcery' in ty: P.add('cast_spell')
    return P, Q
def deck_roles(items, U, idx):
    prod, cons = collections.Counter(), collections.Counter(); cmd = None
    for q, n, iscmd in items:
        c = U[idx[n.lower()]]; P, Q = roles(c); w = 3 if iscmd else 1
        for r in P: prod[r] += w * q
        for r in Q: cons[r] += w * q
        if iscmd: cmd = c
    return prod, cons, cmd
def special(c, cmd):
    """Commander-specific consumers the generic patterns can't see."""
    t = (cmd['text'] or '').lower(); out = collections.Counter()
    if 'non-human' in t: out['nonhuman_attacker'] += 3; out['human'] += 3       # Winota: non-Human attackers find Humans
    return out
import math
def score(c, prod, cons, cmd=None):
    """Links counted with diminishing returns (log), commander-specific hooks, and a cost discount (a cheap link beats an expensive one)."""
    P, Q = roles(c); s = 0.0; why = []
    for r in P:
        if cons[r]: s += math.log1p(cons[r]); why.append('feeds %s x%d' % (r, cons[r]))
    for r in Q:
        if prod[r]: s += math.log1p(prod[r]); why.append('uses %s x%d' % (r, prod[r]))
    t = (c['text'] or '').lower(); kw = ' '.join(c.get('kw') or []).lower(); ty = c['type']
    ct = (cmd['text'] or '').lower() if cmd else ''
    if 'non-human' in ct:                                                   # Winota: what makes a non-Human attacker / a Human hit good
        if 'Creature' in ty and 'Human' not in ty and (re.search(r'haste|flying', kw) or re.search(r'at the beginning of combat[^.]*create|whenever [^.]* attacks[^.]*create', t)):
            s += 3; why.append('Winota trigger (haste / evasive / makes attackers)')
        if 'Creature' in ty and 'Human' in ty and re.search(r'when [^.]*enters|creatures you control (get|have)|attacking creatures', t):
            s += 3; why.append('Winota hit (ETB or team effect)')
    return s / (1 + c['mv'] / 4), why
def main():
    name = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 40
    U, idx = DL.universe(); items = DL.load(name)
    prod, cons, cmd = deck_roles(items, U, idx); cons += special(None, cmd)
    have = {n.lower() for _, n, _ in items}; ci = set(cmd['ci'])
    rows = []
    for c in U.values():
        if c['name'].lower() in have or set(c['ci']) - ci or c['mv'] > 7: continue
        if c.get('layout') not in ('normal', 'adventure', 'modal_dfc', 'transform', 'flip', 'split'): continue
        if any(x in c['type'] for x in ('Conspiracy', 'Attraction', 'Sticker', 'Basic', 'Scheme', 'Plane', 'Vanguard')): continue
        t = (c['text'] or '').lower()
        if re.search(r'monarch|the initiative', t): continue
        if re.search(r'\{[hpw]?[^}]*\}', '') : pass
        if 'Land' in c['type'] and not re.search(r'creature|attack|token|equip', t): continue
        s, why = score(c, prod, cons, cmd)
        if s > 0: rows.append((round(s, 2), c['name'], c['mv'], c['gc'], c['rar'], why))
    rows.sort(key=lambda r: (-r[0], r[2]))
    if '--json' in sys.argv: json.dump(rows[:N], open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    print('deck roles produced:', dict(prod.most_common(8))); print('deck roles consumed:', dict(cons.most_common(8)))
    for r in rows[:N]: print('%6.1f  %-40s mv%-3g %s %s' % (r[0], r[1], r[2], 'GC' if r[3] else '  ', '; '.join(r[5][:4])))
if __name__ == '__main__': main()
