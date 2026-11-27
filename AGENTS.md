# AGENTS.md — start here

This repo is the working notebook for **Cynthia's Gauntlet**: a Gen 4, level-50, 6v6 singles challenge where a 6-Pokémon team (≤40 points) and an optional pure-Python battle policy beat a scripted Cynthia bot. The score is win rate over hidden seeds/variants.

## Current state (source of truth)

- **Submission files:** `team.json` and `policy.py` at the repo root. `team.json` is the finalized `team5` generalized priority core (Slaking/Weavile/Alakazam/Sneasel/Ralts/Swinub, 40 pts), mirrored as `team5.json`; `policy.py` is the finalized `policy4` reliability-tuned damage policy, mirrored as `policy4.py`. The earlier `team6` Haunter anti-Lucario build is archived at `versions/teams/team6.json` and `team6.json`; the earlier active team and policy are archived as `versions/teams/team2.json` and `versions/policies/policy2.py`. All versions are catalogued in `VERSIONS.csv`. To submit, copy `team.json` and `policy.py` into the real simulator's `team< N >.json` / `policy< N >.py` slots.
- **Experimental:** `versions/teams/team4.json` (also `versions/teams/team_i_generalist.json`) is a Garchomp-led generalist candidate. It scores ~63% on the proxy versus ~87% for the submission, and the official engine rejects its `close-combat`; do not promote it.
- **Result on the real simulator:** with Cynthia's battle policy enabled and 500 combined iterations across public ± Giratina-Altered, `team2 + policy2` scored **64.4%**, finalized `team5 + policy4` scored **69.2%**, and `team6 + policy4` scored **64.2%**. The older 91.8% `team2` figure was from a run where Cynthia's battle policy was not set and is retired as a performance claim. A user-supplied loss log (seed 91557, Glaceon/Salamence-style roster) shows Lucario spamming Extreme Speed through Slaking and Alakazam; this motivated the now-archived `team6` Haunter swap.
- **Historical proxy result (proxy engine removed):** 85–87% mean across six public variants for the old team. Proxy numbers are directional only — the official engine uses different stat scaling (e.g. Slaking 225 HP vs 150 in the old proxy). Preserved in `docs/BENCHMARKS.md` §§1–8 for context; do not run or trust those benchmarks now.
- **Official-engine local results (troll excluded):** old team **89.73%** over 500 seeds × nine variants; `team5` **91.51%** on the same seeds and **92.44%** on holdout seeds 500–699. `policy4` holds **91.51%** on seeds 0–499 and raises the holdout to **92.94%**. Zero policy fallbacks. Archived `team6` scores **86.0%** over 50 seeds × eight non-troll variants (versus 91.0% for `team5`), with Salamence dropping 96%→76% and troll 84%→60%; see `docs/BENCHMARKS.md` §12. The Giratina troll row is excluded from private scoring.
- **Lead:** Slaking must be slot 0. In battle Slaking is fully eligible for forced and proactive switches — there is no policy or engine lock on switching it out.
- **Policy:** `policy4`: AST-safe, import-free, ~1 ms per turn after warm-up. It penalizes sub-85% accuracy moves so Alakazam uses Psychic instead of missing Focus Blast, and it passes the official check (`cd CynthiaXCustodia && python -m engine.policy --check ../policy.py`). The old proxy engine has been removed.
- **Swap predictions:** `data/swap_predictions.csv` is a user-supplied prediction file, not confirmed intel. `tools/swap_predictions.py` generates 18 `pred_*` what-if variants via `--variants predictions`; see `docs/SWAP_PREDICTIONS.md` and `docs/BENCHMARKS.md` §17.
- **Policy candidate:** `policy7.py` is a non-promoted `policy4` variant with two narrow switches that repair the predicted Espeon/Infernape rows without changing any other benchmark row. `policy.py` remains `policy4`; see `docs/POLICY_DESIGN.md` and `docs/BENCHMARKS.md` §18.

## File map

| Path | Purpose |
|---|---|
| `team.json`, `policy.py` | Finalized submission: `team5` generalized priority core (40 pts) plus `policy4` reliability-tuned damage policy; numbered mirrors are `team5.json` and `policy4.py` |
| `policy7.py`, `versions/policies/policy7.py` | Non-promoted candidate: `policy4` plus narrow Espeon/Garchomp switches for prediction-only weakness; see `docs/POLICY_DESIGN.md` §`policy7 candidate` |
| `versions/teams/`, `versions/policies/` | All historical team and policy versions; old duplicate folders were removed |
| `VERSIONS.csv` | Root manifest: what each archived version was built for and its status |
| `logs/` | Real-simulator logs and official-benchmark results, named `log<seed>_<policy#>_<team#>.txt` or `official_eval_*.json` |
| `CynthiaXCustodia/` | Official simulator code supplied by the organizers; never modify it. This is the only local engine. |
| `tools/official_bench.py` | Headless evaluation against the official simulator; `--variants predictions` expands speculative `pred_*` aliases |
| `tools/swap_predictions.py` | Parses `data/swap_predictions.csv` into benchmark variant specs and labelled movesets |
| `data/swap_predictions.csv` | User-supplied swap **predictions**; not confirmed intel and never taken from private variants |
| `tools/api_random_bench.py` | Randomized `POST /api/evaluate` benchmark against the local UI API |
| `tools/` | Official benchmark harness and historical policy-generation provenance |
| `docs/FINDINGS.md` | Consolidated findings index: real sim, local engine, UI trap, teams, policies, damage, coverage |
| `save_log.sh` | Copies a real log into `logs/` with the correct numbered filename; seed is always parsed from the log's `Seed:` line |
| `docs/STATUS_TECH.md` | Parked status/support ideas for the 1-point slots; revisit only if simulator rules change |
| `docs/` | Detailed notes — see below |

## Documents to read before changing anything

1. `docs/FINDINGS.md` — consolidated findings and the single entry point for results.
2. `docs/PROJECT_OVERVIEW.md` — rules, engine mechanics, variant system, known simulator mismatch.
3. `docs/PROGRESSION.md` — what was tried, what worked, what was rejected, and why.
4. `docs/LOG_ANALYSIS.md` — the six supplied wins and the one real loss, with the counter chain.
5. `docs/BENCHMARKS.md` — all local benchmark tables and their caveats.
6. `docs/TEAM_LIBRARY.md` — every candidate team, cost, legality, and verdict.
7. `docs/POLICY_DESIGN.md` — policy architecture and the exact observation contract.
8. `docs/EVALUATION_GUIDE.md` — how to run local evals and file incoming logs.
9. `docs/STATUS_TECH.md` — parked support/status ideas and the exact conditions for revisiting them.
10. `docs/SWAP_PREDICTIONS.md` — speculative swap-prediction variants, movesets, and benchmark results.

## Hard rules for future agents

- **Do not tune against `CynthiaXCustodia/variants_private/`.** Only public variants and locally defined intel-driven what-if variants are fair game. The participant note forbids private-variant tuning and it would overfit. The old `simulator/variants_private/` path no longer exists.
- **Treat `data/swap_predictions.csv` as prediction-only.** `pred_*` variants are robustness checks, not confirmed hidden-variant intel.
- **Do not change the lead away from Slaking** without a full six-variant re-benchmark; every lead permutation tested was worse.
- **Do not rely on the removed proxy engine's damage numbers or move support.** Validate every conclusion with `tools/official_bench.py` or a real log. The old proxy's CSV-derived support rule was stale: `thunder-wave`, `will-o-wisp`, and `close-combat` are rejected by the official validator.
- **Keep `policy.py` import-free and AST-safe.** No imports, no file/network access, no forbidden builtins. Re-run the official policy check after any edit.
- **Keep team cost ≤40 and every move Gen-4-learnable and supported.** Use `engine.validator.validate_team` from `CynthiaXCustodia/` as the source of truth.
- **Number new submissions** (`versions/teams/teamN.json`, `policyN.py`) and mirror them into both the repo root and `versions/` rather than overwriting earlier versions, so results stay attributable. Reverting to an existing numbered version (`team5`) is not a new submission.

## Immediate next step

`team5` and `policy4` are the finalized pair in `team.json` / `policy.py`. `team6` remains archived: it was promoted earlier after real-sim loss log seed 91557 showed Lucario's Extreme Speed sweeping frail teammates, but the corrected real-simulator run put `team6 + policy4` at 64.2% versus `team5 + policy4` at 69.2%. The old 91.8% `team2` figure came from a run where Cynthia's battle policy was not set and is retired; do not carry over the 91.51% local figure as a real-sim claim. The prediction-only CSV now lives at `data/swap_predictions.csv`; 18 `pred_*` variants are available through `python tools/official_bench.py --variants public_canonical,predictions`. The 100-seed screen did not justify a submission change. `policy7.py` is a later non-promoted candidate that repairs the Espeon/Infernape prediction rows without changing any other benchmark row; promote only with real-simulator evidence. Proactive switches out of super-effective hits were tested and rejected, so do not re-add them without new evidence. Status/support ideas are parked in `docs/STATUS_TECH.md`; revisit them only if the simulator rule set changes.

Official-engine evaluations now run through `python tools/official_bench.py`; results land in `logs/official_eval_*.json/.txt`. Use `--variants predictions` for the speculative CSV-derived group and `--list-variants` to inspect aliases. Omit `troll` from `--variants` for private-style scoring. Do not read `CynthiaXCustodia/variants_private/`.
