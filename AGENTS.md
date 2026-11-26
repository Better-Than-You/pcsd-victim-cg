# AGENTS.md — start here

This repo is the working notebook for **Cynthia's Gauntlet**: a Gen 4, level-50, 6v6 singles challenge where a 6-Pokémon team (≤40 points) and an optional pure-Python battle policy beat a scripted Cynthia bot. The score is win rate over hidden seeds/variants.

## Current state (source of truth)

- **Submission files:** `team.json` and `policy.py` at the repo root. `team.json` is the promoted `team5` generalized priority core (Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub), mirrored as `team5.json`; `policy.py` is the promoted `policy4` reliability-tuned damage policy, mirrored as `policy4.py`. The previous active team and policy are archived as `versions/teams/team2.json` and `versions/policies/policy2.py`. All versions are catalogued in `VERSIONS.csv`. To submit, copy `team.json` and `policy.py` into the real simulator's `team< N >.json` / `policy< N >.py` slots.
- **Experimental:** `versions/teams/team4.json` (also `versions/teams/team_i_generalist.json`) is a Garchomp-led generalist candidate. It scores ~63% on the proxy versus ~87% for the submission, and the official engine rejects its `close-combat`; do not promote it.
- **Result on the real simulator:** the previous team (`team2`) was user-reported at **91.8% over 500 simulations**, with and without Giratina-Altered present. That result does **not** apply to the promoted `team5`; revalidate on the real simulator.
- **Historical proxy result (proxy engine removed):** 85–87% mean across six public variants for the old team. Proxy numbers are directional only — the official engine uses different stat scaling (e.g. Slaking 225 HP vs 150 in the old proxy). Preserved in `docs/BENCHMARKS.md` §§1–8 for context; do not run or trust those benchmarks now.
- **Official-engine local results (troll excluded):** old team **89.73%** over 500 seeds × nine variants; promoted `team5` **91.51%** on the same seeds and **92.44%** on holdout seeds 500–699. Promoted `policy4` holds **91.51%** on seeds 0–499 and raises the holdout to **92.94%**. Zero policy fallbacks. See `docs/BENCHMARKS.md` §§9–11. The Giratina troll row is 74.0% for the old team and is excluded from private scoring.
- **Lead:** Slaking must be slot 0.
- **Policy:** `policy4`: AST-safe, import-free, ~1 ms per turn after warm-up. It penalizes sub-85% accuracy moves so Alakazam uses Psychic instead of missing Focus Blast, and it passes the official check (`cd CynthiaXCustodia && python -m engine.policy --check ../policy.py`). The old proxy engine has been removed.

## File map

| Path | Purpose |
|---|---|
| `team.json`, `policy.py` | Active submission: promoted `team5` priority core plus `policy4` reliability-tuned damage policy; numbered mirrors are `team5.json` and `policy4.py` |
| `versions/teams/`, `versions/policies/` | All historical team and policy versions; old duplicate folders were removed |
| `VERSIONS.csv` | Root manifest: what each archived version was built for and its status |
| `logs/` | Real-simulator logs and official-benchmark results, named `log<seed>_<policy#>_<team#>.txt` or `official_eval_*.json` |
| `CynthiaXCustodia/` | Official simulator code supplied by the organizers; never modify it. This is the only local engine. |
| `tools/official_bench.py` | Headless evaluation against the official simulator |
| `tools/` | Official benchmark harness and historical policy-generation provenance |
| `save_log.sh` | Copies a real log into `logs/` with the correct numbered filename; seed is always parsed from the log's `Seed:` line |
| `docs/STATUS_TECH.md` | Parked status/support ideas for the 1-point slots; revisit only if simulator rules change |
| `docs/` | Detailed notes — see below |

## Documents to read before changing anything

1. `docs/PROJECT_OVERVIEW.md` — rules, engine mechanics, variant system, known simulator mismatch.
2. `docs/PROGRESSION.md` — what was tried, what worked, what was rejected, and why.
3. `docs/LOG_ANALYSIS.md` — the six supplied wins and the one real loss, with the counter chain.
4. `docs/BENCHMARKS.md` — all local benchmark tables and their caveats.
5. `docs/TEAM_LIBRARY.md` — every candidate team, cost, legality, and verdict.
6. `docs/POLICY_DESIGN.md` — policy architecture and the exact observation contract.
7. `docs/EVALUATION_GUIDE.md` — how to run local evals and file incoming logs.
8. `docs/STATUS_TECH.md` — parked support/status ideas and the exact conditions for revisiting them.

## Hard rules for future agents

- **Do not tune against `CynthiaXCustodia/variants_private/`.** Only public variants and locally defined intel-driven what-if variants are fair game. The participant note forbids private-variant tuning and it would overfit. The old `simulator/variants_private/` path no longer exists.
- **Do not change the lead away from Slaking** without a full six-variant re-benchmark; every lead permutation tested was worse.
- **Do not rely on the removed proxy engine's damage numbers or move support.** Validate every conclusion with `tools/official_bench.py` or a real log. The old proxy's CSV-derived support rule was stale: `thunder-wave`, `will-o-wisp`, and `close-combat` are rejected by the official validator.
- **Keep `policy.py` import-free and AST-safe.** No imports, no file/network access, no forbidden builtins. Re-run the official policy check after any edit.
- **Keep team cost ≤40 and every move Gen-4-learnable and supported.** Use `engine.validator.validate_team` from `CynthiaXCustodia/` as the source of truth.
- **Number new submissions** (`team5.json`, `policy4.py`) and mirror them into `versions/` rather than overwriting earlier versions, so results stay attributable.

## Immediate next step

`team5` and `policy4` are promoted to `team.json` / `policy.py`. The team was promoted on 91.51% over seeds 0–499 and 92.44% on holdout 500–699; `policy4` keeps the development rate at 91.51% and raises the holdout to 92.94% (troll excluded, zero fallbacks). The next real check is a 500-simulator run of this active pair; the old 91.8% figure belongs to `team2` + `policy2` and must not be carried over. Real loss logs for the new pair are still useful; the old predicted loss modes are in `docs/LOG_ANALYSIS.md`. Proactive switches out of super-effective hits were tested on the official engine and rejected — Weavile's Brick Break chips Lucario, and switching stranded backup Pokémon — so do not re-add them without new evidence. Status/support ideas are parked in `docs/STATUS_TECH.md`; revisit them only if the simulator rule set changes.

Official-engine evaluations now run through `python tools/official_bench.py`; results land in `logs/official_eval_*.json/.txt`. Omit `troll` from `--variants` for private-style scoring. Do not read `CynthiaXCustodia/variants_private/`.
