# Cynthia's Gauntlet — working repo

Gen 4 singles challenge: submit a legal 6-Pokémon team (≤40 points) and optionally an import-free Python battle policy; win rate over hidden seeds decides the score.

## Ready-to-submit artifacts

- `team2.json` — Slaking lead, then Starmie, Alakazam, Staraptor, Ralts, Pichu. Cost 40/40.
- `policy2.py` — curated exact-damage policy. Identical copies without numbers: `team.json`, `policy.py`.

Real-simulator result: **91.8% over 500 simulations** (user-reported). Local proxy result: ~85–87% mean across six public variants.

## Useful commands

From the repo root:

```bash
# Validate the policy (engine paths are relative to simulator/)
cd simulator && python -m engine.policy --check ../policy.py && cd ..

# Local benchmark (N_SEEDS controls speed)
N_SEEDS=50 python tools/bench.py team_current

# Compare policies
N_SEEDS=50 python tools/bench_policy.py

# File a real log as logs/log<seed>_2_2.txt
./save_log.sh ~/Downloads/log.txt
```

The local simulator lives in `simulator/`. It was moved from `/tmp/opencode/gauntlet-official`; headless evaluation does not need the 149 MB of sprites in `simulator/pokemon/`, which is git-ignored.

## Documentation

AI agents should start with `AGENTS.md`, then read the numbered notes in `docs/`. Human readers can start with `docs/PROJECT_OVERVIEW.md` and `docs/PROGRESSION.md`.
