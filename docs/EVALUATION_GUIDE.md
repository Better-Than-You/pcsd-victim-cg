# Evaluation guide

## Evaluation environments

1. **Real simulator** (not on this machine). Active files are `team.json` and `policy.py`; copy them into the numbered submission slots when filing results. Logs come back as text files and go into `logs/`.
2. **Official local engine** (`CynthiaXCustodia/`), supplied by the organizers. This is the only local engine; the former reconstructed proxy in `simulator/` has been removed. Use it for all benchmarks and policy checks.

## Filing real logs

`save_log.sh` copies a log and names it `log<seed>_<policy#>_<team#>.txt`. The seed is always parsed from the log's `Seed:` line; it cannot be passed by hand. Only the submission numbers are optional arguments:

```bash
./save_log.sh ~/Downloads/log.txt        # policy 4 / team 5
./save_log.sh ~/Downloads/log.txt 3 3    # explicit older numbered submission
```

If the log has no `Seed:` line, the script errors instead of guessing. Defaults are policy 4 / team 5.

To classify a batch quickly:

```bash
grep -H 'Battle Over' logs/log*_4_5.txt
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
python tools/official_bench.py --team team5.json --variants public_canonical,salamence --seeds 0-99 --out logs/team5_check.json
```

Omit `troll` from `--variants` when scoring for private-style selection: the
Giratina team is not in private scoring per the updated intel.

`docs/BENCHMARKS.md` §§1–8 records removed-proxy results for provenance only;
§§9–11 and `logs/official_eval_*.json` hold the authoritative official results.
Screen with 50 seeds, then re-run finalists at 200+ and on holdout seeds.

## Variant hygiene

- Public variants in the official engine: `public`, `policy`, `offensive`, `defensive`, `speed`, `status`.
- `public_canonical` is generated in `/tmp` by `tools/official_bench.py` from the published canonical core; it is used for side-by-side scoring, not as hidden intel.
- `CynthiaXCustodia/variants_private/` exists but **must not be used for tuning**. It is git-ignored in this repo.

## What to extract from a loss log

When real losing logs arrive, record:

1. Cynthia's lead and full send-out order.
2. Which of our Pokémon fainted first and at what opponent HP.
3. Whether the forced switch sent in Ralts or Pichu.
4. Any critical hits and their direction.
5. Whether the loss was `all_opponents_fainted`, 200-turn limit, or PP exhaustion.
6. Which link in the counter chain (`LOG_ANALYSIS.md`) failed.

Compare against the hypotheses in `docs/LOG_ANALYSIS.md` §"Predicted remaining 8.2% loss modes" before changing the team or policy.
