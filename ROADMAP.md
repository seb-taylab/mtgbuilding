# Roadmap status — 2026-11-09

Universe: **32,643** Commander-legal cards (31,408 non-land, 1,223 non-basic lands).

| Layer | Done when | Status |
|---|---|---|
| L1 Card-effect library | ≥70% of cards with rules text coded; spot-check false positives ≤5% per class | **Parser 1.1: 18,388 / 32,278 = 57.0%.** By colour: W 60% · R 57% · C 56% · B 54% · G 52% · U 47% · multicolour 69%. Spot-checked (≤8–10 cards each, 2026-11-09): removal, token, tutor, draw engine, drain, burn, counterspell, sac outlet, copy, ritual, dork, rock, death trigger — clean or fixed in 1.1. **Watch:** doubler (~2/8 loose matches), copy (a few loose). Still to check (20 each): the other 26 classes |
| L2 Generic engine | Reproduces every regression deck within the noise bar | Not started. Stopgap: `engine/oneoff_wakanda` |
| L3 Win-route modules | Voltron · tokens · drain · spellslinger · combo · alt-win | Voltron (one-off) |
| L4 Opponent agents | Pod win from agents | Archetype curves (`opp_sim.py`); removal unvalued |
| L5 Calibration | Pod `calibrated` | Assumed EDHREC lists |

## Next steps (demand-driven)
1. Spot-check the remaining classes (20 random cards each); fix any class above 5% false positives.
2. L2: generic engine core (mana, mulligan, draw, casting, combat, commander rules) plus handlers for the primitives Wakanda uses. Port the one-off card code into the library as plug-ins. Gate: Wakanda v4.1 reproduces within the noise bar.
3. L3 / L4 with the next deck: Lathril (black: tokens, drain, sacrifice) brings the go-wide and drain modules and the first opponent agents.
