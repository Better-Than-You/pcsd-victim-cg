# Cynthia's Gauntlet — working repo

Gen 4 singles challenge: submit a legal 6-Pokémon team (≤40 points) and optionally an import-free Python battle policy; win rate over hidden seeds decides the score.

## Ready-to-submit artifacts

- `team.json` — active submission: Haunter anti-Lucario core, Slaking / Weavile / Alakazam / Haunter / Ralts / Swinub. Cost 39/40. `team6.json` is the numbered root mirror; `versions/teams/team6.json` is the archive copy.
- `policy.py` — active curated exact-damage policy with an accuracy-reliability penalty (`policy4`). `policy4.py` and `versions/policies/policy4.py` are identical numbered mirrors.

The strongest generalized candidate found locally is `versions/teams/team5.json` (Slaking / Weavile / Alakazam / Sneasel / Ralts / Swinub, 40 pts, 92.88% randomized API mean). It remains archived; `team6` is the active pair by user decision.

With Cynthia's battle policy enabled on the real simulator (500 combined iterations, public ± Giratina): `team2 + policy2` **64.4%**, `team5 + policy4` **69.2%**, active `team6 + policy4` **64.2%**. The older `team2` 91.8% figure came from a run where Cynthia's battle policy was not set and is retired. Local official-engine results, excluding the Giratina troll variant: old team **89.73%** over 500 seeds × nine variants; `team5` **91.51%** on the same seeds and **92.44%** on holdout seeds 500–699, with zero policy fallbacks (`docs/BENCHMARKS.md` §§9–10). `policy4` holds **91.51%** on seeds 0–499 and raises the holdout to **92.94%** (`docs/BENCHMARKS.md` §11). Per the updated intel, the troll team is not in private scoring.

The browser UI's default `variant: "public"` is rewritten to `"policy"` and enables boss mode; it is not comparable with the headless tables. See `docs/EVALUATION_GUIDE.md` and `docs/FINDINGS.md`.

## Repository layout

The repo root is intentionally small: active submission files (`team.json`, `policy.py`), their numbered mirrors (`team6.json`, `policy4.py`), this README, `AGENTS.md`, `VERSIONS.csv`, `save_log.sh`, and the `docs/`, `logs/`, `versions/`, `tools/`, and `findings/` directories. All experimental teams and policies live in `versions/teams/` and `versions/policies/`. `VERSIONS.csv` catalogues each version's status and result.

## Useful commands

From the repo root:

```bash
# Validate the policy against the official engine
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..

# Official-engine benchmark; omit troll for private-style scoring
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json

# File a real log as logs/log<seed>_4_6.txt
./save_log.sh ~/Downloads/log.txt 4 6
```

The old reconstructed proxy engine in `simulator/` has been removed. `CynthiaXCustodia/` is the only local engine; it is organizer-supplied and git-ignored. Historical proxy tables remain in `docs/BENCHMARKS.md` §§1–8 for provenance only.

## Documentation

AI agents should start with `AGENTS.md`, then `docs/FINDINGS.md` for the consolidated results, followed by `docs/BENCHMARKS.md`, `docs/TEAM_LIBRARY.md`, and `docs/PROGRESSION.md`. Human readers can start with `docs/PROJECT_OVERVIEW.md`. The static coverage/cost report is in `findings/README.md`.
