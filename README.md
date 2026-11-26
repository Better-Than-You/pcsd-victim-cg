# Cynthia's Gauntlet — working repo

Gen 4 singles challenge: submit a legal 6-Pokémon team (≤40 points) and optionally an import-free Python battle policy; win rate over hidden seeds decides the score.

## Ready-to-submit artifacts

- `team5.json` — promoted generalized priority core: Slaking, Weavile, Alakazam, Sneasel, Ralts, Swinub. Cost 40/40. `team.json` is the live copy.
- `policy.py` — curated exact-damage policy with an accuracy-reliability penalty (`policy4`). `policy4.py` and `versions/policies/policy4.py` are identical numbered mirrors; `policy2.py` is the former active version.

The old team (`versions/teams/team2.json`) scored **91.8% over 500 simulations** on the real simulator (user-reported); that figure no longer applies to `team5`. Official-engine local results, excluding the Giratina troll variant: old team **89.73%** over 500 seeds × nine variants; `team5` **91.51%** on the same seeds and **92.44%** on holdout seeds 500–699, with zero policy fallbacks (`docs/BENCHMARKS.md` §§9–10). Promoted `policy4` holds **91.51%** on seeds 0–499 and raises the holdout to **92.94%** (`docs/BENCHMARKS.md` §11). Per the updated intel, the troll team is not in private scoring.

Every historical team and policy version lives in `versions/teams/` and `versions/policies/`. `VERSIONS.csv` in the repo root explains what each version was built for and whether it is active, archived, or rejected. The former `teams/`, `old_teams/`, and `old_policies/` folders (plus root `team4.json` and `policy1.py`) were removed as duplicates; the benchmark scripts now read `versions/`. The live submission files stay at `team.json` and `policy.py` because the benchmark scripts and submission workflow depend on those paths. `team5.json` and `versions/teams/team5.json` are byte-identical to the promoted `team.json`.

## Useful commands

From the repo root:

```bash
# Validate the policy against the official engine
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..

# Official-engine benchmark; omit troll for private-style scoring
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json

# File a real log as logs/log<seed>_4_5.txt
./save_log.sh ~/Downloads/log.txt 4 5
```

The old reconstructed proxy engine in `simulator/` has been removed. `CynthiaXCustodia/` is the only local engine; it is organizer-supplied and git-ignored. Historical proxy tables remain in `docs/BENCHMARKS.md` §§1–8 for provenance only.

## Documentation

AI agents should start with `AGENTS.md`, then read the numbered notes in `docs/`. Human readers can start with `docs/PROJECT_OVERVIEW.md` and `docs/PROGRESSION.md`.
