"""Model pod vs Forge, side by side (27 Nov): Y'shtola's card flow and the life we lose to each opponent by our turn k.
python3 tools/pod_vs_forge.py [deck] [games]   - the Forge side is read from results/forge_logs (saved game logs)."""
import sys, os, re, glob, collections, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'engine')); os.chdir(os.path.join(HERE, '..', 'engine'))
os.environ['AUDIT'] = '1'; os.environ.setdefault('POD', '1'); os.environ['JOBS'] = '1'
import core, threats
from core import card
def bigc(c):
    try: x = card(c.split('#')[0])
    except Exception: return False
    return 'Creature' not in x['type'] and x['mv'] >= 3 and 'Land' not in x['type']
def model(deck, mod, N):
    ot = threats.Yshtola.trigger
    def tr(s, c):
        if bigc(c): s.g.stats['YB_%d' % s.g.T] += 1
        if s.cmd_on and s.big(c): s.g.stats['YT_%d' % s.g.T] += 1
        return ot(s, c)
    threats.Yshtola.trigger = tr
    oh = threats.Opp.hit_us
    def hu(s, n, each=False):
        b = s.g.mylife; r = oh(s, n, each); d = b - s.g.mylife
        if d > 0: s.g.stats['L_%d_%s' % (s.g.T, 'KSY'[s.k])] += d
        return r
    threats.Opp.hit_us = hu
    m = importlib.import_module(mod); D, C = core.load('../decks/' + deck); R, _ = m.run(D, C, N, 777, 'mix'); A = R.audit
    threats.Yshtola.trigger = ot; threats.Opp.hit_us = oh
    out = {}
    for k in (5, 6, 7):
        al = [a for a in A if a['t'] >= k or not a['w']]
        s = lambda p: sum(v for a in al for kk, v in a['st'].items() if kk.startswith(p) and int(kk.split('_')[1]) < k) / len(al)
        out[k] = dict(big=s('YB_'), trig=s('YT_'), K=s('L_') and sum(v for a in al for kk, v in a['st'].items() if kk.startswith('L_') and kk.endswith('K') and int(kk.split('_')[1]) < k) / len(al),
                      S=sum(v for a in al for kk, v in a['st'].items() if kk.startswith('L_') and kk.endswith('S') and int(kk.split('_')[1]) < k) / len(al),
                      Y=sum(v for a in al for kk, v in a['st'].items() if kk.startswith('L_') and kk.endswith('Y') and int(kk.split('_')[1]) < k) / len(al))
    pw = sum(a['w'] for a in A) / N; died = sum(1 for a in A if a['st'].get('killed_by_pod')) / N
    return out, pw, died, sum(sum(v for kk, v in a['st'].items() if kk.startswith('y_draw_')) for a in A) / N
def forge():
    big = collections.Counter(); trig = collections.Counter(); lost = {k: collections.Counter() for k in (5, 6, 7)}; g = 0
    for L in glob.glob(os.path.join(HERE, '..', 'results', 'forge_logs', '*.log')):
        g += 1; gt = 0; me = [d for d in re.sub(r'_[A-Za-z]*T?6?_?\d+\.log$|_\d+\.log$', '', os.path.basename(L)).split('-') if d.startswith('MY_')][0]
        n = 0; last = None; lo = collections.Counter(); done = set()
        for line in open(L):
            m = re.match(r'Turn: Turn (\d+) \(Ai\(\d\)-(\S+)\)', line)
            if m:
                gt = int(m.group(1))
                if m.group(2) == me:
                    n += 1
                    if n in lost: lost[n].update(lo); done.add(n)
            r = (gt + 3) // 4
            m = re.match(r"Add To Stack: Ai\(\d\)-B3_yshtola\S+ cast (.+?)( targeting.*)?$", line.strip())
            if m and bigc(re.sub(r' \(\d+\)$', '', m.group(1))): big[r] += 1
            if "Resolve Stack: Whenever you cast a noncreature spell with mana value 3 or greater, Y'shtola" in line: trig[r] += 1
            m = re.match(r'Add To Stack: Ai\(\d\)-B3_(\w)', line)
            if m: last = m.group(1).upper()
            m = re.match(r'Life: Life: Ai\(\d\)-(\S+) (-?\d+) > (-?\d+)', line)
            if m and m.group(1) == me and int(m.group(3)) < int(m.group(2)): lo[last or '?'] += int(m.group(2)) - int(m.group(3))
        for k in lost:
            if k not in done: lost[k].update(lo)
    out = {}
    for k in (5, 6, 7):
        out[k] = dict(big=sum(v for r, v in big.items() if r < k) / g, trig=sum(v for r, v in trig.items() if r < k) / g, **{o: lost[k][o] / g for o in 'KSY'})
    return out, g
if __name__ == '__main__':
    deck = sys.argv[1] if len(sys.argv) > 1 else 'wakanda_v16'; N = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    mod = 'sim_winota' if 'winota' in deck else 'sim_wakanda'
    F, g = forge(); Mo, pw, died, yd = model(deck, mod, N)
    print('%s: model pod win %.0f%%, we are killed %.0f%%, Y\'shtola extra cards per game %.1f | Forge: %d saved games (both decks)' % (deck, 100 * pw, 100 * died, yd, g))
    print('%-10s %-26s %-26s %-40s' % ('', "Yshtola 3+ noncreature", "Yshtola damage triggers", 'life we lost: Krenko / Sephiroth / Yshtola'))
    for k in (5, 6, 7):
        f, m = F[k], Mo[k]
        print('before T%d  Forge %4.1f  model %4.1f     Forge %4.1f  model %4.1f     Forge %4.1f/%4.1f/%4.1f  model %4.1f/%4.1f/%4.1f' % (k, f['big'], m['big'], f['trig'], m['trig'], f['K'], f['S'], f['Y'], m['K'], m['S'], m['Y']))
