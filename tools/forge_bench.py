"""Forge cross-check (owner: 'test my decks against real-world Bracket 3 decklists, not only modelled opponents').
python3 tools/forge_bench.py run <deck> [<deck> ...] [--games N] [--opp pod|b3] [--clock S]
python3 tools/forge_bench.py report

Forge is an independent full-rules engine with its own AI. Here it plays our engine decklists (exported as MY_<deck>.dck) in
4-player Commander against the REAL lists of the pod (B3_krenko_mob_boss, B3_sephiroth_fabled_soldier, B3_yshtola_nights_blessed),
or against three random real-world Bracket 3 lists (--opp b3). Our seat rotates 1-4. Every game is appended to
results/forge_games.csv, so the log grows across sessions; 'report' gives each deck's win rate with its 95% range and the model's
pod-win for the same list. What it is good for: a second opinion on the model's decisions (does v16 beat v14 in Forge too?)
and on how strong the decks really are against real lists. Limits: Forge's AI pilots both sides (it is not you, and it ignores
the turn-6 rule); games are slow (1-10 min each on this machine), so differences under ~10 points need 100+ games per deck."""
import sys, os, re, csv, json, random, subprocess, time, math, datetime
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
FORGE = os.path.join(ROOT, '..', 'forge'); JAR = os.path.join(FORGE, 'forge-gui-desktop-2.0.15-jar-with-dependencies.jar')
DECKDIR = os.path.expanduser('~/.forge/decks/commander'); LOG = os.path.join(ROOT, 'results', 'forge_games.csv')
POD = ['B3_krenko_mob_boss', 'B3_sephiroth_fabled_soldier', 'B3_yshtola_nights_blessed']
sys.path.insert(0, os.path.join(ROOT, 'tools')); import decklist as DL
_NAMES = None
def forge_names():
    global _NAMES
    if _NAMES is None:
        import zipfile; z = zipfile.ZipFile(os.path.join(FORGE, 'res', 'cardsfolder', 'cardsfolder.zip')); _NAMES = set()
        for f in z.namelist():
            if f.endswith('.txt'):
                for line in z.read(f).decode('utf-8', 'ignore').split('\n'):
                    if line.startswith('Name:'): _NAMES.add(line[5:].strip().lower())
    return _NAMES
CMDS = {}   # Forge deck name -> our commander's name (filled by export)
STANDIN = {'W': 'Plains', 'U': 'Island', 'B': 'Swamp', 'R': 'Mountain', 'G': 'Forest'}
def export(name):
    """Engine decklist -> Forge .dck (MY_<name>). A card this Forge build does not know (newer sets) would be dropped silently,
    so it is replaced by a basic land of the commander's colours and reported - both versions of a deck get the same stand-ins."""
    items = DL.load(name); dn = 'MY_' + name; known = forge_names(); U, idx = DL.universe()
    cmd = [n for q, n, c in items if c]; ci = sorted(U[idx[cmd[0].lower()]]['ci']) or ['W']; CMDS[dn] = cmd[0]
    main, missing = [], []
    for q, n, c in items:
        if c: continue
        if n.lower() in known or n.split(' // ')[0].lower() in known: main.append((q, n))
        else: missing.append(n); main.append((q, STANDIN[ci[len(missing) % len(ci)]]))
    if missing: print('%s: %d card(s) unknown to Forge, played as basic lands: %s' % (name, len(missing), ', '.join(missing)), flush=True)
    with open(os.path.join(DECKDIR, dn + '.dck'), 'w') as f:
        f.write('[metadata]\nName=%s\n[Commander]\n' % dn + ''.join('1 %s\n' % n for n in cmd) + '[Main]\n' + ''.join('%d %s\n' % (q, n) for q, n in main))
    return dn
def parse(out, decks, rule=False):
    """Forge log -> (winner, outcome 'Turn N', info about our seat). rule: the game was played with the pod's turn-6 rule."""
    turn = 0; win = 'draw'
    m = re.search(r'Game Outcome: Turn (\d+)', out)                       # the round the game ended in
    if m: turn = int(m.group(1))
    m = re.search(r'Game Outcome: Ai\(\d+\)-(\S+) has won', out)
    if m: win = m.group(1)
    me = re.escape(decks[[d.startswith('MY_') for d in decks].index(True)]) if any(d.startswith('MY_') for d in decks) else None
    info = {}
    if me:                                                                 # how OUR seat was piloted: mana by our 4th turn, commander cast turn, hand kept
        n = 0; lands = 0; cmdT = 0; gt = 0; first = 0; died = 0; dn = me.replace('\\', '')
        for line in out.split('\n'):
            if line.startswith('Turn: Turn '): gt = int(line.split()[2])
            lm = re.match(r'Life: Life: Ai\(\d+\)-(\S+) -?\d+ > (-?\d+)$', line.strip())
            if lm and int(lm.group(2)) <= 0:
                R6 = rule                                                 # house rule: at 0 life before global turn 24 you die only at turn 24
                first = first or (max(gt, 24) if R6 else gt)
                if lm.group(1) == dn and not died: died = max(n, 6) if R6 else n
            if re.match(r'Turn: Turn \d+ \(Ai\(\d+\)-' + me + r'\)', line): n += 1
            elif n <= 4 and re.match(r'Land: Ai\(\d+\)-' + me + ' played', line): lands += 1
            elif not cmdT and re.match(r'Add To Stack: Ai\(\d+\)-' + me + ' cast ', line) and CMDS.get(me.replace('\\', '')) and CMDS[me.replace('\\', '')] in line: cmdT = n
        k = re.search(r'Mulligan: Ai\(\d+\)-' + me + r' has kept a hand of (\d+)', out)
        info = dict(lands_t4=lands, cmd_turn=cmdT, kept=int(k.group(1)) if k else 0, our_turns=n, died_on=died, first_death_round=round(first / 4, 1) if first else '', rounds=round(gt / 4, 1))
    return win, turn, info
def play(decks, seed, clock):
    """One Forge game. Returns (winner deck name or 'draw', Forge's 'Game Outcome: Turn N', ms, info).
    CAUTION (27 Nov): Forge's outcome 'Turn N' is NOT rounds and NOT player-turns (a game of 39 player-turns reports 'Turn 20').
    Use info: rounds (player-turns / 4), our_turns (turns our seat took = the turn we won or died on), died_on, first_death_round."""
    args = ['java', '-Xmx1400m', '-jar', JAR, 'sim', '-d'] + [d + '.dck' for d in decks] + ['-D', DECKDIR, '-f', 'Commander', '-n', '1', '-s', str(seed), '-c', str(clock)]
    if os.environ.get('RULE') == '1' or os.environ.get('OURAI'):                                     # tools/podsim: same game with the pod's turn-6 rule card for every player
        args = ['java', '-Xmx1400m', '-cp', JAR + ':' + os.path.join(HERE, 'podsim'), 'PodSim', str(seed), str(clock), os.environ.get('RULE', '0'), DECKDIR] + list(decks)
    t0 = time.time()
    try:
        p = subprocess.run(args, cwd=FORGE, capture_output=True, text=True, timeout=clock + 180)
        out = p.stdout
        if os.environ.get('KEEPLOG'):                                      # full game log kept for tracing (tools/forge_trace.py)
            d = os.path.join(ROOT, 'results', 'forge_logs'); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, '%s_%s%s_%d.log' % ('-'.join(decks), os.environ.get('OURAI', 'Default'), 'T6' if os.environ.get('RULE') == '1' else '', seed)), 'w').write(out)   # pilot + rule in the name: paired runs must not overwrite each other
    except subprocess.TimeoutExpired: return 'draw', 0, int(1000 * (time.time() - t0)), {}
    win, turn, info = parse(out, decks, os.environ.get('RULE') == '1')
    return win, turn, int(1000 * (time.time() - t0)), info
def run(names, games, opp, clock, jobs=2):
    b3 = sorted(f[:-4] for f in os.listdir(DECKDIR) if f.startswith('B3_') and f[:-4] not in POD)
    tasks = []
    for name in names:
        dn = export(name)
        for i in range(games):
            rng = random.Random('%s-%d-%s' % (name, i, os.environ['SEEDBASE']) if os.environ.get('SEEDBASE') else hash((name, i, time.time())))   # SEEDBASE: same games for a paired pilot test
            others = POD if opp == 'pod' else rng.sample(b3, 3)
            seat = i % 4; decks = list(others); decks.insert(seat, dn)
            tasks.append((name, dn, seat, decks, rng.randrange(1, 10 ** 9), opp))
    random.shuffle(tasks)                                                 # interleave decks, so a stopped run still compares them fairly
    new = not os.path.exists(LOG)
    def one(t):
        name, dn, seat, decks, seed, o = t
        w, turn, ms, info = play(decks, seed, clock)
        row = dict(date=datetime.date.today().isoformat(), deck=name, opp=o, seat=seat + 1, seed=seed, winner=w, won=int(w == dn), draw=int(w == 'draw'), turns=turn, ms=ms,
                   lands_t4=info.get('lands_t4', ''), cmd_turn=info.get('cmd_turn', ''), kept=info.get('kept', ''),
                   our_turns=info.get('our_turns', ''), died_on=info.get('died_on', ''), first_death_round=info.get('first_death_round', ''), rounds=info.get('rounds', ''), rule=os.environ.get('RULE', '0'), pilot=os.environ.get('OURAI', 'Default'))
        with open(LOG, 'a', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(row));
            if f.tell() == 0: wr.writeheader()
            wr.writerow(row)
        print('%s seat %d vs %s: %s (turn %d, %ds)' % (name, seat + 1, o, 'WON' if row['won'] else 'draw' if row['draw'] else 'lost to ' + w, turn, ms // 1000), flush=True)
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(one, tasks))
def report():
    if not os.path.exists(LOG): print('no Forge games logged yet'); return
    rows = list(csv.DictReader(open(LOG))); by = {}
    for r in rows: by.setdefault((r['deck'], r['opp'] + ('+T6' if r.get('rule') == '1' else '') + ('+' + r['pilot'][:4] if r.get('pilot') not in (None, '', 'Default') else '')), []).append(r)
    print('%-16s %-12s %6s %8s %16s %7s %10s' % ('deck', 'opp', 'games', 'win %', '95% range', 'draws', 'avg turns'))
    for (d, o), rs in sorted(by.items()):
        n = len(rs); w = sum(int(r['won']) for r in rs) / n; h = 1.96 * math.sqrt(max(w * (1 - w), 1e-9) / n)
        t = [int(r['turns']) for r in rs if int(r['turns'])]
        lt = [int(r['lands_t4']) for r in rs if r.get('lands_t4') not in (None, '')]; ct = [int(r['cmd_turn']) for r in rs if r.get('cmd_turn') not in (None, '', '0')]
        print('%-16s %-12s %6d %7.0f%% %7.0f%% - %3.0f%% %6.0f%% %10.1f   %s' % (d, o, n, 100 * w, 100 * max(0, w - h), 100 * min(1, w + h), 100 * sum(int(r['draw']) for r in rs) / n, sum(t) / len(t) if t else 0,
              ('lands by our T4 %.1f (3 or fewer: %d%%), commander cast on our turn %.1f' % (sum(lt) / len(lt), 100 * sum(1 for x in lt if x <= 3) / len(lt), sum(ct) / len(ct) if ct else 0)) if lt else ''))
    print('(a fair 4-player share is 25%; the model figure to compare is its pod win)')
    print('\nSpeed (games with our-turn data only): how soon we win and die, counted in OUR turns - the model\'s T8 figure is "won by our turn 8"')
    print('%-16s %-12s %6s %14s %16s %16s %14s' % ('deck', 'opp', 'games', 'won by our T8', 'our turn at win', 'first death rnd', 'game rounds'))
    for (d, o), rs in sorted(by.items()):
        rs = [r for r in rs if r.get('our_turns') not in (None, '')]
        if not rs: continue
        n = len(rs); w = [int(r['our_turns']) for r in rs if r['won'] == '1']; fd = [float(r['first_death_round']) for r in rs if r.get('first_death_round')]
        med = sorted(w)[len(w) // 2] if w else 0
        print('%-16s %-12s %6d %13.0f%% %16s %16.1f %14.1f' % (d, o, n, 100 * sum(1 for x in w if x <= 8) / n, ('%d (of %d wins)' % (med, len(w))) if w else '-', sum(fd) / len(fd) if fd else 0,
              sum(float(r['rounds']) for r in rs) / n))
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'report': report(); sys.exit()
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    names = [x for x in a[1:] if not x.startswith('--') and x not in (opt('--games', None), opt('--opp', None), opt('--clock', None))]
    run(names, int(opt('--games', '10')), opt('--opp', 'pod'), int(opt('--clock', '900')))
    report()
