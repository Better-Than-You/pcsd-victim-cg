# Evaluation guide

## Two evaluation environments

1. **Real simulator** (not on this machine). Active files are `team.json` and `policy.py`; copy them into the numbered submission slots when filing results. Logs come back as text files and go into `logs/`.
2. **Local proxy simulator** (`simulator/`), moved here from `/tmp/opencode/gauntlet-official`. Useful for relative comparisons only; its stats do not match the real engine (see `PROJECT_OVERVIEW.md`).

## Filing real logs

`save_log.sh` copies a log and names it `log<seed>_<policy#>_<team#>.txt`. The seed is always parsed from the log's `Seed:` line; it cannot be passed by hand. Only the submission numbers are optional arguments:

```bash
./save_log.sh ~/Downloads/log.txt        # policy 2 / team 2
./save_log.sh ~/Downloads/log.txt 3 3    # new numbered submission
```

If the log has no `Seed:` line, the script errors instead of guessing. Defaults are policy 2 / team 2.

To classify a batch quickly:

```bash
grep -H 'Battle Over' logs/log622*_2_2.txt
```

`Winner: Side A` is a win; `Winner: Side B` is a loss.

## Local benchmark commands

Run from repo root. All scripts `chdir` into `simulator/` because `engine.load_all()` resolves `cynthia_data` relative to the working directory.

```bash
cd simulator && python -m engine.policy --check ../policy.py && cd ..
N_SEEDS=50 python tools/bench.py team_current
N_SEEDS=50 python tools/bench_policy.py
N_SEEDS=50 python tools/bench_leads.py
N_SEEDS=50 python tools/bench_tune.py
```

`N_SEEDS=50` is usually enough to screen; re-run finalists at 100+. `bench.py` accepts team stems as arguments, e.g. `python tools/bench.py team_current team_f_priority`.

## Variant hygiene

- Public variants: `public`, `policy`, `offensive`, `defensive`, `speed`, `status`.
- `public_canonical.json` is a local-only copy of `public.json` under another name, needed because the runner remaps `public` → `policy` when a custom policy is supplied.
- `simulator/variants_private/` exists but **must not be used for tuning**. It is git-ignored in this repo.

## What to extract from a loss log

When real losing logs arrive, record:

1. Cynthia's lead and full send-out order.
2. Which of our Pokémon fainted first and at what opponent HP.
3. Whether the forced switch sent in Ralts or Pichu.
4. Any critical hits and their direction.
5. Whether the loss was `all_opponents_fainted`, 200-turn limit, or PP exhaustion.
6. Which link in the counter chain (`LOG_ANALYSIS.md`) failed.

Compare against the hypotheses in `docs/LOG_ANALYSIS.md` §"Predicted remaining 8.2% loss modes" before changing the team or policy.
