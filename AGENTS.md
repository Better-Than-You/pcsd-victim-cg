# AGENTS.md — start here

This repo is the working notebook for **Cynthia's Gauntlet**: a Gen 4, level-50, 6v6 singles challenge where a 6-Pokémon team (≤40 points) and an optional pure-Python battle policy beat a scripted Cynthia bot. The score is win rate over hidden seeds/variants.

## Current state (source of truth)

- **Submission files:** `team.json` and `policy.py` at the repo root. The numbered `team2.json`/`team3.json` and `policy2.py`/`policy3.py` are archived in `old_teams/` and `old_policies/`. To submit, copy `team.json` and `policy.py` into the real simulator's `team< N >.json` / `policy< N >.py` slots.
- **Experimental:** `team4.json` (also `teams/team_i_generalist.json`) is a Garchomp-led generalist candidate. It is legal at 40 points but scores ~63% on the proxy versus ~87% for the submission; do not promote it without a real-simulator run.
- **Result on the real simulator:** user-reported **91.8% win rate over 500 simulations**, with and without Giratina-Altered present.
- **Result on the local proxy simulator:** 85–87% mean across six public variants. Treat proxy numbers as directional only — the real simulator uses different stat scaling (e.g. Slaking 225 HP here vs 150 in the proxy).
- **Lead:** Slaking must be slot 0.
- **Policy:** AST-safe, import-free, ~1 ms per turn after warm-up. It passes `python -m engine.policy --check policy.py` from `simulator/`.

## File map

| Path | Purpose |
|---|---|
| `team.json`, `policy.py` | Active submission, used by local benchmark scripts |
| `team4.json`, `teams/team_i_generalist.json` | Experimental Garchomp-led generalist team (worse on proxy) |
| `logs/` | Real-simulator logs, named `log<seed>_<policy#>_<team#>.txt` |
| `old_teams/team1.json`–`team3.json`, `old_policies/policy2.py`, `policy3.py` | Archived numbered submissions; `policy1.py` at root |
| `teams/` | Validated candidate teams (archetype library) |
| `simulator/` | Local reconstructed simulator, moved here from `/tmp/opencode/gauntlet-official` |
| `tools/` | Benchmark and policy-generation harnesses |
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

- **Do not tune against `simulator/variants_private/`.** Only public variants are fair game. The participant note forbids it and it would overfit.
- **Do not change the lead away from Slaking** without a full six-variant re-benchmark; every lead permutation tested was worse.
- **Do not assume proxy damage numbers match the real simulator.** Validate every conclusion against a real log where possible.
- **Keep `policy.py` import-free and AST-safe.** No imports, no file/network access, no forbidden builtins. Re-run the official check after any edit.
- **Keep team cost ≤40 and every move Gen-4-learnable and supported.** Use `engine.validator.validate_team` from `simulator/`.
- **Number new submissions** (`team3.json`, `policy3.py`) rather than overwriting `team2`/`policy2`, so results stay attributable.

## Immediate next step

The last request for three loss logs did not include them: all six files in `logs/log622*_2_2.txt` are wins, and `temp` is a duplicate of `log622413_2_2.txt`. Ask for the real losing logs before attempting to close the remaining 8.2%. The predicted loss modes are in `docs/LOG_ANALYSIS.md`. Status/support ideas are parked in `docs/STATUS_TECH.md`; revisit them only if the simulator rule set changes.
