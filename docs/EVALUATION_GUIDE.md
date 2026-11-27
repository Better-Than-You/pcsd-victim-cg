# Evaluation guide

## Evaluation environments

1. **Real simulator** (not on this machine). Active files are `team.json` and `policy.py`; copy them into the numbered submission slots when filing results. Logs come back as text files and go into `logs/`.
2. **Official local engine** (`CynthiaXCustodia/`), supplied by the organizers. This is the only local engine; the former reconstructed proxy in `simulator/` has been removed. Use it for all benchmarks and policy checks.

## Filing real logs

`save_log.sh` copies a log and names it `log<seed>_<policy#>_<team#>.txt`. The seed is always parsed from the log's `Seed:` line; it cannot be passed by hand. Only the submission numbers are optional arguments:

```bash
./save_log.sh ~/Downloads/log.txt        # policy 11 / team 5
./save_log.sh ~/Downloads/log.txt 3 3    # explicit older numbered submission
```

If the log has no `Seed:` line, the script errors instead of guessing. Defaults are policy 11 / team 5, matching the active submission.

To classify a batch quickly:

```bash
grep -H 'Battle Over' logs/log*_4_6.txt
```

`Winner: Side A` is a win; `Winner: Side B` is a loss.

## Official-engine benchmark commands

Run from the repo root. The harness changes directory into `CynthiaXCustodia`,
but relative `--team` and `--policy` paths are resolved from the repo root. It
never reads `variants_private/`; it only uses published variants and locally
defined intel-driven what-if variants.

```bash
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json
python tools/official_bench.py --team versions/teams/team5.json --variants public_canonical,salamence --seeds 0-99 --out logs/team5_check.json
python tools/official_bench.py --list-variants
python tools/official_bench.py --variants public_canonical,predictions --seeds 0-99 --out logs/official_eval_predictions_100.json
python tools/official_bench.py --boss --policy policy.py --variants public_canonical,troll --seeds 0-499 --out logs/official_eval_boss_policy_500.json
```

`--boss` reproduces the real-simulator condition headlessly: `runner.run_battle`
receives `variant="policy"` so `Battle` enables boss mode, while `_BossConfiguredBot`
loads the alias's roster config. The two fair public rosters for this check are
`public_canonical` and `troll` (the published Giratina team). Troll is still
excluded from private-style selection.

The `predictions` group expands the speculative `pred_*` aliases generated from
`data/swap_predictions.csv`. It is not confirmed hidden intel; see
`docs/SWAP_PREDICTIONS.md`. Omit `troll` from `--variants` when scoring for
private-style selection: the Giratina team is not in private scoring per the
updated intel.

`docs/BENCHMARKS.md` §§1–8 records removed-proxy results for provenance only;
§§9–11 and `logs/official_eval_*.json` hold the authoritative official results.
Screen with 50 seeds, then re-run finalists at 200+ and on holdout seeds.

## Variant hygiene

- Public variants in the official engine: `public`, `policy`, `offensive`, `defensive`, `speed`, `status`.
- `public_canonical` is generated in `/tmp` by `tools/official_bench.py` from the published canonical core; it is used for side-by-side scoring, not as hidden intel.
- `pred_*` variants are locally generated from the speculative
  `data/swap_predictions.csv`; they are robustness checks, not hidden intel.
- `CynthiaXCustodia/variants_private/` exists but **must not be used for tuning**. It is git-ignored in this repo.

### UI `variant: "public"` is not the benchmark

The browser UI hardcodes `variant: "public"` in `ui/static/js/evaluate.js`. When a participant policy is present, both `ui/server.py` and `engine/runner.py` rewrite that to `variant="policy"`. `launch_ui.py` pins CynthiaBot's roster, but the rewritten string is still passed to `Battle`, where `"policy"` enables boss mode (Cynthia damage ×1.15, player damage ×0.85 on a seed-dependent subset). That is why a UI run can be ~20 points below the headless benchmark with the same team and policy.

Measured on the same 500 randomized seeds with `team5 + policy4` and `launch_ui.py --variant public_canonical`:

| Payload variant | Effective `res["variant"]` | Win rate |
|---|---|---:|
| `"public_canonical"` | `public_canonical` | 93.0% |
| `"public"` (browser default) | `policy` + boss mode | 70.6% |
| `"public"` with `GAUNTLET_BOSS_FREQ=0` | `policy`, boss mode disabled | 93.0% |

Use `POST /api/evaluate` with an explicit non-`public` variant (as `tools/api_random_bench.py` does), or launch the UI with `GAUNTLET_BOSS_FREQ=0` if you want the browser to match the headless benchmark. Do not treat the default UI number as comparable to `tools/official_bench.py` or §15/§16 benchmark tables.

## What to extract from a loss log

When real losing logs arrive, record:

1. Cynthia's lead and full send-out order.
2. Which of our Pokémon fainted first and at what opponent HP.
3. Whether the forced switch sent in Ralts or Pichu.
4. Any critical hits and their direction.
5. Whether the loss was `all_opponents_fainted`, 200-turn limit, or PP exhaustion.
6. Which link in the counter chain (`LOG_ANALYSIS.md`) failed.

Compare against the hypotheses in `docs/LOG_ANALYSIS.md` §"Predicted remaining 8.2% loss modes" before changing the team or policy.
