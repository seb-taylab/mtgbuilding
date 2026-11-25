"""Deck inspection: does the model actually use every card, and is any card scored for something it can't do?
python3 deckcheck.py <deck> <module> [games]
Per nonland card:
  seen%   games the card left the library (drawn or tutored)
  play%   of those, games it was played (not stuck in hand, not discarded)
  value   kill-by-T8 / pod-win score lost when the card is blanked (paired shuffles); <0 means the deck is better without it
  model   how the engine reads the card (audit.py): NOTHING = no handler, no parsed effect
Flags:
  IGNORED    model reads NOTHING and value is ~0 -> the engine probably drops the card's effect (fix the model, or the card is a real blank)
  STUCK      seen often but played < 35% of the time -> held forever (pilot rule, colour, cost) - check it is meant to be held
  DEAD TUTOR a tutor that finds nothing in most casts
  NEGATIVE   blanking the card helps with the low end of the range above 0 -> a real cut candidate
  OVERRATED  value is large for a card the engine reads as NOTHING -> some rule is giving it credit it should not get"""
import sys, os, re, math, random, importlib, collections
os.environ['AUDIT'] = '1'
import core
from core import card
deck, modname = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 600
mod = importlib.import_module(modname); D, C = core.load(deck)
sys.argv = ['audit.py', deck, modname, 'all']; import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    try: import audit                                    # static read of every card (prints its own report; captured)
    except SystemExit: pass
static = {}
for blk in re.split(r'\n(?=\?\?|  )', buf.getvalue()):
    m = re.match(r'\s*(?:\?\? )?(.+?) => (.*)', blk)
    if m: static[m.group(1).strip()] = m.group(2).strip()
def rows(d, seed, n):
    R, st = mod.run(d, C, n, seed, 'mix'); return [100.0 * (g[0] <= 8) + 50.0 * g[1] for g in R.games], st
def ci(x): m = sum(x) / len(x); sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)); h = 1.96 * sd / math.sqrt(len(x)); return m, m - h, m + h
base, st = rows(D, 21, max(N * 2, 1200))
B0 = base[:N]
out = []
for c in dict.fromkeys(D):
    if c == C or 'Land' in card(c)['type']: continue
    held, gone, disc = st.get('held:' + c, 0), st.get('out:' + c, 0), st.get('disc:' + c, 0)
    seen = held + gone; play = max(0.0, gone - disc) / seen if seen else 0
    d = list(D); d[d.index(c)] = core.BLANK; X, _ = rows(d, 21, N)
    v = ci([a - b for a, b in zip(B0, X)])
    hit, miss = st.get('tut:' + c, 0), st.get('miss:' + c, 0)
    mdl = static.get(c, '?'); fl = []
    if mdl.startswith('NOTHING') and abs(v[0]) < 1.0: fl.append('IGNORED')
    if mdl.startswith('NOTHING') and v[1] > 1.0: fl.append('OVERRATED?')
    if seen > 0.10 and play < 0.35: fl.append('STUCK')
    if hit + miss and miss > hit: fl.append('DEAD TUTOR')
    if v[2] < 0: fl.append('NEGATIVE')
    out.append((v[0], c, seen, play, v, mdl, fl))
    print(f"{c[:30]:30} seen {100*seen:3.0f}% play {100*play:3.0f}% value {v[0]:+6.2f} [{v[1]:+.2f},{v[2]:+.2f}] {mdl[:38]:38} {' '.join(fl)}", flush=True)
print('\nFLAGGED:')
for v, c, seen, play, r, mdl, fl in sorted(out):
    if fl: print(f"  {' '.join(fl):22} {c} (value {v:+.2f}, play {100*play:.0f}%) - {(card(c)['text'] or '').replace(chr(10), ' / ')[:150]}")
