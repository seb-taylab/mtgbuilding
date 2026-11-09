# BUILDER_SPEC — L6 deck builder

Goal: build the strongest synergistic deck that meets a set of conditions, with selectable themes. It sits on top of the L1 library and the L2–L4 engine (see ENGINE_SPEC.md) and automates the skill's Gates 1–10.

## 1. Inputs

```yaml
conditions:
  bracket: 3                 # 1-5; caps Game Changers, tutors, combos per bracket doctrine
  house_rules: {no_2card_infinite: true, allow_3card_combo: true, snowball_ok: true, max_gc: 3, finite_definite_kill: true}
  red_lines: [monarch, initiative]        # never include
  budget: {max_card: null, max_total: null, currency: USD}   # null = no limit; prices from Scryfall
  owned: owned.json                        # prefer owned unless a new print beats it by the noise bar
  new_print_cap: 20                        # max cards to print
  pod: {opponents: [Krenko, Mob Boss; Sephiroth, Fabled SOLDIER; "Y'shtola, Night's Blessed"], lists: assumed}
  must_include: [The Great Mound, Shuri's Fabricator]
  must_exclude: []
theme:                                     # any subset; empty = builder proposes
  commander: "T'Challa, the Black Panther" # or null -> commander sweep
  colours: null                            # e.g. [G, W] when no commander is fixed
  tribe_or_family: Wakanda
  resource: Vibranium                      # theme resource for the skill tree
  kill_route: null                         # voltron | wide | drain | spellslinger | combo | altwin | null = rank all
  style: null                              # e.g. "artifacts matter", "lifegain", "+1/+1 counters"
```

## 2. Pipeline (each step maps to skill gates)

| Step | Does | Skill gates |
|---|---|---|
| 1 Lock conditions | Validates inputs; resolves the pod; loads owned cards and prices | Intake, Gate 1 |
| 2 Theme and kill route | Builds the theme tree: for each kill route, which library primitives realise it on this theme. If `kill_route` is null, sketches a v0 for every viable route and runs a quick screen to rank them. With no commander, runs the commander sweep over `is:commander` within the colours/theme | Gate 2, theme tree (§5) |
| 3 Candidate pool | Library filter: colour identity, legality (every printing, strictest wins), bracket, red lines, budget. Adds the theme-name sweep, community seeds (EDHREC / public lists) and resource-map payoffs. Typical size 1,000–3,000 | Gate 3 |
| 4 Synergy graph | Nodes = candidates; edges = producer→consumer links from primitives (e.g. `token`→`sac_outlet`→`drain`, `attach`→`double strike`). Edge weight starts as the parser prior, then is updated by measured 2×2 pair interaction I (positive = complement, negative = substitute). Packages = densely linked clusters that feed the kill route | Gate 4 |
| 5 Search and simulate | Starts from v0 (role budget: lands, ramp, draw, interaction, protection, kill, engine). Local search: swap the least-synergy slot for the best candidate, simulate (paired, staged), keep it if it clears the noise bar; package swaps for clusters; land-count and utility-land sweeps; pilot policy tuning. Stops when no swap or package clears the bar in K tries, or at the escalation rule | Gates 5, 6, 9 |
| 6 Final checks | Spellbook combos (no 2-card infinites), Game Changer count, legality on every printing, who-benefits audit, singleton by oracle_id, owned vs print, budget | Gates 7, 8, 10 |

## 3. Search details
- **Objective:** disruption win-by-T12 (or pod win once calibrated), with goldfish T10 as a veto. A synergy prior breaks ties and orders candidates. The model decides, not the prior.
- **Cut rule:** remove the least-synergy card (link scan + oracle read + substitutes past peak). Role floors are never cut below the minimum.
- **Candidate order:** packages for the weakest core pair first, then theme hits and seeds, then resource-map converters, then by prior.
- **Budget:** ~1,000 full-engine candidate evaluations per build; staged 500 → 2,000 → 6,000+ games; fresh seeds for every re-test; a control arm in every final comparison.
- **Theme strength:** each route reports its best-found deck. You choose the theme; the builder shows what it costs in win rate compared with the strongest route.

## 4. Outputs
- Ranked decks (best per kill route when the route is open), each with:
  - The 100-card list with role tags, "came in for" lines, owned vs new print, rarity and price.
  - Capability line: goldfish T10 · disruption T12 · pod win (calibration status) · coverage · engine and parser version · ceiling.
  - Synergy map: core packages and their measured pair interactions.
  - Pilot guide (half a page) generated from the policy search.
- The workbook tab and print list (skill Gate 10).
- Results JSON in the repo under `builds/<deck>/<version>/`, with seeds, so any result can be reproduced.

## 5. Theme selection (what you can ask for)
- **By commander:** "T'Challa, best Bracket 3 deck".
- **By theme only:** "best Wakanda / elves / artifacts deck in GW", which runs a commander sweep inside the theme.
- **By route:** "drain deck under $200 for my pod".
- **By resource:** "make Vibranium the engine", which builds every kill route on that resource and ranks them.
- **By constraint:** "use only cards I own plus 15 prints".

## 6. Milestones (after ENGINE_SPEC M0–M8)

| # | Milestone | Acceptance |
|---|---|---|
| M9 | Steps 1, 3, 6 (conditions, pool, final checks) as a CLI: `build --spec spec.yaml --dry-run` | Wakanda spec gives a pool containing every v4.1 card; final checks pass on v4.1 |
| M10 | Step 4 synergy graph plus Step 5 local search | Starting from a random legal Wakanda v0, the search reaches within the noise bar of v4.1 on disruption T12 |
| M11 | Step 2 theme tree and commander sweep; budget and owned constraints | "Best GW Wakanda" reproduces the T'Challa > Shuri > Black Panther, Wakandan King ranking; a budget run respects the cap |
| M12 | Second theme end to end (Lathril elves, drain/wide) | Lathril result stable across two fresh-seed runs |
