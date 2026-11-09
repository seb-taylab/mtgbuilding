# Roadmap status — 2026-11-09

Universe: **32,643** Commander-legal cards (31,408 non-land, 1,223 non-basic lands).

| Layer | Done when | Status |
|---|---|---|
| L1 Card-effect library | ≥70% of cards with rules text coded; spot-check false positives ≤5% per effect class (≤10% per synergy tag) | **Parser 1.5: 22,902 / 32,278 = 71.0% coded ✅** (17,838 = 55.3% with a playable effect; the rest are synergy tags only). By type: lands 99% · planeswalkers 91% · instants 77% · artifacts 71% · sorceries 71% · creatures 66% · enchantments 59%. By colour: W 70% · B 68% · U 67% · R 66% · C 66% · G 64% · multicolour 77%. Spot-check table below |
| L2 Generic engine | Reproduces every regression deck within the noise bar | Not started. Stopgap: `engine/oneoff_wakanda` |
| L3 Win-route modules | Voltron · tokens · drain · spellslinger · combo · alt-win | Voltron (one-off) |
| L4 Opponent agents | Pod win from agents | Archetype curves (`opp_sim.py`); removal unvalued |
| L5 Calibration | Pod `calibrated` | Assumed EDHREC lists |
| L6 Deck builder | Builds the best deck for given conditions + theme (BUILDER_SPEC.md) | Designed; manual today via the skill's gates |

## Next steps (demand-driven)
1. Spot-check the remaining classes (20 random cards each); fix any class above 5% false positives.
2. L2: generic engine core (mana, mulligan, draw, casting, combat, commander rules) plus handlers for the primitives Wakanda uses. Port the one-off card code into the library as plug-ins. Gate: Wakanda v4.1 reproduces within the noise bar.
3. L3 / L4 with the next deck: Lathril (black: tokens, drain, sacrifice) brings the go-wide and drain modules and the first opponent agents.

## L1 spot-check log (parser 1.2–1.5, 2026-11-09; ~20 random cards per class)

| Class | Result | Fix |
|---|---|---|
| removal | ~0/10 after fix | 1.1: graveyard-card exile excluded; 1.4: "nonblack" etc. adjectives |
| tutor | 3/10 → ~1/10 | 1.1: basic-land searches excluded, named-card and to-graveyard tutors tagged |
| phase | 8/20 → 1/7 | 1.2: only phasing of your own permanents; phasing keyword drawbacks excluded |
| grant | 4/20 → ~1/20 | 1.2: conditions (as long as, graveyard, kicked, max speed), land/token creatures excluded |
| anthem | 2/20 → ~1/20 | 1.2: planeswalker loyalty lines and +0 boosts excluded |
| alt_win | 3/20 → ~1/20 | 1.2: "when a player loses the game" payoffs excluded |
| stax | 4/20 one-shots → permanents only | 1.2 |
| flag_monarch | ~3/20 → 0 | 1.2: requires becoming the monarch / taking the initiative |
| reducer | scope missing | 1.2: scope + amount recorded (tribal, colour, type, equip) |
| lifegain, regenerate, protect, draw_spell, attach, extra_combat, counterspell, sac_outlet, ritual, rock, burn, drain, token, ramp | ≤1/20 | — |
| doubler, copy, counters, flicker | ~2/20 (loose) | watch; tighten when a deck depends on them |
| trigger tags (cast/etb/attack/death/combat-damage) | ≤2/20 | tags, 10% bar |
| Known parser misses | "you and target opponent each draw" counted as our draw (Secret Rendezvous) | add a who-benefits field in 1.6 |
