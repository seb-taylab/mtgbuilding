"""Per-game anatomy of saved Forge logs (results/forge_logs, written when KEEPLOG=1): for our seat, turn by turn -
commander cast / removed, attackers, damage we dealt to players, damage we took and from whom. Answers 'why didn't we kill?'.
python3 tools/forge_trace.py [deck filter] [--brief]"""
import sys, os, re, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
def trace(L, brief=False):
    decks = re.sub(r'_\d+\.log$', '', os.path.basename(L)).split('-'); me = [d for d in decks if d.startswith('MY_')][0]
    cmd = {'MY_winota': 'Winota, Joiner of Forces', 'MY_wakanda': "T'Challa"}
    cname = next(v for k, v in cmd.items() if me.startswith(k))
    n = 0; cur = None; per = collections.OrderedDict(); out = dict(me=me, seat=decks.index(me) + 1, cmd_cast=[], cmd_left=[], dealt=0, taken=collections.Counter(), atk_turns=0, died=None)
    seats = {}
    for line in open(L):
        line = line.rstrip('\n')
        m = re.match(r'Turn: Turn (\d+) \(Ai\(\d+\)-(\S+)\)', line)
        if m:
            cur = m.group(2)
            if cur == me: n += 1; per[n] = dict(atk=[], dealt=0, took=0)
            continue
        if not n: continue
        if re.match(r'Add To Stack: Ai\(\d+\)-%s cast %s' % (re.escape(me), re.escape(cname)), line): out['cmd_cast'].append(n)
        if cname in line and line.startswith('Zone Change:') and 'Battlefield' in line.split(' to ')[0] if ' to ' in line else False: out['cmd_left'].append((n, line[13:110]))
        m = re.match(r'Combat: Ai\(\d+\)-%s assigned (.*) to attack Ai\(\d+\)-(\S+)\.' % re.escape(me), line)
        if m: per[n]['atk'].append((m.group(1)[:90], m.group(2)[3:12])); out['atk_turns'] += cur == me
        m = re.match(r'Damage: (.*) deals (\d+) (combat )?damage to Ai\(\d+\)-(\S+)\.', line)
        if m:
            src, d, tgt = m.group(1), int(m.group(2)), m.group(4)
            if tgt == me: per[n]['took'] += d; out['taken'][cur[3:15]] += d
            elif cur == me or True:
                pass
        m = re.match(r'Life: Life: Ai\(\d+\)-(\S+) (-?\d+) > (-?\d+)', line)
        if m:
            who, a, b = m.group(1), int(m.group(2)), int(m.group(3)); seats[who] = b
            if who != me and cur == me and b < a: per[n]['dealt'] += a - b; out['dealt'] += a - b
            if who == me and b <= 0 and out['died'] is None: out['died'] = n
    out['opp_life_end'] = {k[3:12]: v for k, v in seats.items() if k != me}
    if not brief:
        print('\n== %s seat %d | %s cast on our turn %s | died on our turn %s | life lost by turn: %s' % (me, out['seat'], cname.split(',')[0], out['cmd_cast'], out['died'], dict(out['taken'])))
        for t, v in per.items():
            print('  our T%-2d opp life lost on our turn %3d | we took %2d | attacks: %s' % (t, v['dealt'], v['took'], '; '.join('%s -> %s' % a for a in v['atk']) or '-'))
        print('  commander left play:', out['cmd_left'] or 'never', '| opponents end life:', out['opp_life_end'])
    return out, per
if __name__ == '__main__':
    f = [a for a in sys.argv[1:] if not a.startswith('--')]
    for L in sorted(glob.glob(os.path.join(HERE, '..', 'results', 'forge_logs', '*.log'))):
        if not f or f[0] in L: trace(L, '--brief' in sys.argv)
