# AGENTS.md — start here

This repo is the working notebook for **Cynthia's Gauntlet**: a Gen 4, level-50, 6v6 singles challenge where a 6-Pokémon team (≤40 points) and an optional pure-Python battle policy beat a scripted Cynthia bot. The score is win rate over hidden seeds/variants.

## Current state (source of truth)

- **Submission files:** `team.json` and `policy.py` at the repo root. `team.json` is the promoted `team6` Haunter anti-Lucario core (Slaking/Weavile/Alakazam/Haunter/Ralts/Swinub, 39 pts), mirrored as `team6.json`; `policy.py` is the promoted `policy4` reliability-tuned damage policy, mirrored as `policy4.py`. The previous active team (`team5`, generalized priority core) is archived at `versions/teams/team5.json`; the earlier active team and policy are archived as `versions/teams/team2.json` and `versions/policies/policy2.py`. All versions are catalogued in `VERSIONS.csv`. To submit, copy `team.json` and `policy.py` into the real simulator's `team< N >.json` / `policy< N >.py` slots.
- **Experimental:** `versions/teams/team4.json` (also `versions/teams/team_i_generalist.json`) is a Garchomp-led generalist candidate. It scores ~63% on the proxy versus ~87% for the submission, and the official engine rejects its `close-combat`; do not promote it.
- **Result on the real simulator:** with Cynthia's battle policy enabled and 500 combined iterations across public ± Giratina-Altered, `team2 + policy2` scored **64.4%**, `team5 + policy4` scored **69.2%**, and promoted `team6 + policy4` scored **64.2%**. The older 91.8% `team2` figure was from a run where Cynthia's battle policy was not set and is retired as a performance claim. A user-supplied loss log (seed 91557, Glaceon/Salamence-style roster) shows Lucario spamming Extreme Speed through Slaking and Alakazam; this motivated the `team6` Haunter swap.
- **Historical proxy result (proxy engine removed):** 85–87% mean across six public variants for the old team. Proxy numbers are directional only — the official engine uses different stat scaling (e.g. Slaking 225 HP vs 150 in the old proxy). Preserved in `docs/BENCHMARKS.md` §§1–8 for context; do not run or trust those benchmarks now.
- **Official-engine local results (troll excluded):** old team **89.73%** over 500 seeds × nine variants; `team5` **91.51%** on the same seeds and **92.44%** on holdout seeds 500–699. `policy4` holds **91.51%** on seeds 0–499 and raises the holdout to **92.94%**. Zero policy fallbacks. Promoted `team6` scores **86.0%** over 50 seeds × eight non-troll variants (versus 91.0% for `team5`), with Salamence dropping 96%→76% and troll 84%→60%; see `docs/BENCHMARKS.md` §12. The Giratina troll row is excluded from private scoring.
- **Lead:** Slaking must be slot 0. In battle Slaking is fully eligible for forced and proactive switches — there is no policy or engine lock on switching it out.
- **Policy:** `policy4`: AST-safe, import-free, ~1 ms per turn after warm-up. It penalizes sub-85% accuracy moves so Alakazam uses Psychic instead of missing Focus Blast, and it passes the official check (`cd CynthiaXCustodia && python -m engine.policy --check ../policy.py`). The old proxy engine has been removed.

## File map

| Path | Purpose |
|---|---|
| `team.json`, `policy.py` | Active submission: promoted `team6` Haunter anti-Lucario core (39 pts) plus `policy4` reliability-tuned damage policy; numbered mirrors are `team6.json` and `policy4.py` |
| `versions/teams/`, `versions/policies/` | All historical team and policy versions; old duplicate folders were removed |
| `VERSIONS.csv` | Root manifest: what each archived version was built for and its status |
| `logs/` | Real-simulator logs and official-benchmark results, named `log<seed>_<policy#>_<team#>.txt` or `official_eval_*.json` |
| `CynthiaXCustodia/` | Official simulator code supplied by the organizers; never modify it. This is the only local engine. |
| `tools/official_bench.py` | Headless evaluation against the official simulator |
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

## Hard rules for future agents

- **Do not tune against `CynthiaXCustodia/variants_private/`.** Only public variants and locally defined intel-driven what-if variants are fair game. The participant note forbids private-variant tuning and it would overfit. The old `simulator/variants_private/` path no longer exists.
- **Do not change the lead away from Slaking** without a full six-variant re-benchmark; every lead permutation tested was worse.
- **Do not rely on the removed proxy engine's damage numbers or move support.** Validate every conclusion with `tools/official_bench.py` or a real log. The old proxy's CSV-derived support rule was stale: `thunder-wave`, `will-o-wisp`, and `close-combat` are rejected by the official validator.
- **Keep `policy.py` import-free and AST-safe.** No imports, no file/network access, no forbidden builtins. Re-run the official policy check after any edit.
- **Keep team cost ≤40 and every move Gen-4-learnable and supported.** Use `engine.validator.validate_team` from `CynthiaXCustodia/` as the source of truth.
- **Number new submissions** (`versions/teams/team6.json`, `policy4.py`) and mirror them into `versions/` rather than overwriting earlier versions, so results stay attributable.

## Immediate next step

`team6` and `policy4` are promoted to `team.json` / `policy.py`. `team6` was promoted per user request after a real-sim loss log (seed 91557) showed Lucario's Extreme Speed sweeping frail teammates; it swaps Sneasel for Haunter (Ghost immunity to Normal/Fighting, 115 Speed) and keeps Swinub as the 2-cost slot, for 39/40 points. Caveat: the local official-engine screen regressed (86.0% vs 91.0% for `team5` over 50 seeds × eight non-troll variants; Salamence 76% vs 96%, troll 60% vs 84%). That check has now happened: with Cynthia's battle policy enabled over 500 combined public ± Giratina iterations, `team6 + policy4` scored 64.2%, below `team5 + policy4` at 69.2% and about level with `team2 + policy2` at 64.4%. The old 91.8% figure came from a run where Cynthia's battle policy was not set and is retired; do not carry over the 91.51% local figure as a real-sim claim. Real loss logs for the new pair are still useful; the old predicted loss modes are in `docs/LOG_ANALYSIS.md`. Note: the policy's forced-switch scorer rewards low-accuracy OHKOs (Alakazam Focus Blast) while move selection penalizes them, so Haunter is not always chosen against Lucario; `versions/policies/policy5.py` fixes that inconsistency but did not change benchmark results and is not promoted. Proactive switches out of super-effective hits were tested on the official engine and rejected — Weavile's Brick Break chips Lucario, and switching stranded backup Pokémon — so do not re-add them without new evidence. Status/support ideas are parked in `docs/STATUS_TECH.md`; revisit them only if the simulator rule set changes.

Official-engine evaluations now run through `python tools/official_bench.py`; results land in `logs/official_eval_*.json/.txt`. Omit `troll` from `--variants` for private-style scoring. Do not read `CynthiaXCustodia/variants_private/`.
