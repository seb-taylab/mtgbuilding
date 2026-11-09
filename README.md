# mtg-engine

Shared Commander engine for the `mtg-deck-architect` skill (§8 Universe roadmap).
One card-effect library, one engine, growing with every build. Every session loads this repo first and pushes additions at Gate 10.

| Path | What |
|---|---|
| `data/universe.json` | Every Commander-legal card, one record per `oracle_id` (Scryfall `legal:commander`). Re-pull with `tools/pull_universe.py` |
| `library/parse.py` | L1 parser: oracle text → effect primitives. Strips reminder text; rejects tribe-only, conditional and until-end-of-turn static matches |
| `library/cardlib.json` | L1 library output: `oracle_id → {name, ci, type, mv, prims, conf, parser}` |
| `library/hand.json` | Hand-verified records (never overwritten by the parser) — create as cards are verified |
| `library/coverage.txt` | Last parser run: coverage and class counts |
| `engine/HANDLERS.md` | Primitive → engine handler status |
| `engine/oneoff_wakanda/` | Stopgap one-off sim (Wakanda voltron). Its card code is to be ported into the library + generic engine (L2) |
| `regression/` | Regression decks, seeds and expected results. Every engine change re-runs them |
| `tools/` | Sweeps and coders used on the Wakanda build |

Status: see `ROADMAP.md`.
