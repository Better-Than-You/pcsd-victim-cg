# Benchmark results (local proxy)

All tables below come from `simulator/`, which is a reconstruction and **not** the real competition engine. Its stat scaling differs from real logs (see `PROJECT_OVERVIEW.md`). Use these numbers only for relative comparisons. The real-simulator result is **91.8% over 500 runs**.

Variants used: `public_canonical` (local-only copy of canonical public), `policy` (Giratina-Altered), `offensive`, `defensive`, `speed`, `status`. `variants_private/` was never used.

## 1. Team screening — 50 seeds × 6 variants, curated policy

| Team | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team_current** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| team_official_best | 46 | 6 | 40 | 16 | 58 | 50 | 36.0 |
| team_eval_default | 48 | 8 | 30 | 30 | 52 | 40 | 34.7 |
| team_c_speed | 34 | 2 | 30 | 28 | 54 | 40 | 31.3 |
| team_b_coverage | 28 | 0 | 8 | 56 | 12 | 26 | 21.7 |
| team_e_special | 24 | 0 | 26 | 24 | 18 | 16 | 18.0 |
| team_a_generalist | 16 | 0 | 8 | 10 | 12 | 22 | 11.3 |
| team_d_bulky | 8 | 0 | 4 | 12 | 0 | 6 | 5.0 |

At 100 seeds, `team_current` scored 86.8% (91 / 50 / 95 / 99 / 92 / 94).

## 2. Policy comparison — 50 seeds × 6 variants, original team

| Policy | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 54 | 26 | 78 | 48 | 48 | 42 | 49.3 |
| policy1 | 54 | 28 | 46 | 62 | 42 | 48 | 46.7 |
| official `best_policy.py` | 82 | 38 | 80 | 96 | 88 | 90 | 79.0 |
| **curated** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |

## 3. Lead order — 50 seeds × 6 variants, team_current

| Lead | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Slaking** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| Alakazam | 86 | 50 | 84 | 84 | 80 | 84 | 78.0 |
| Ralts | 70 | 40 | 80 | 92 | 86 | 84 | 75.3 |
| Staraptor | 82 | 40 | 78 | 84 | 80 | 80 | 74.0 |
| Starmie | 88 | 36 | 74 | 78 | 82 | 72 | 71.7 |
| Pichu | 60 | 26 | 74 | 86 | 76 | 80 | 67.0 |

## 4. Anti-Giratina swaps — 50 seeds × 6 variants

Sneasel cannot learn `night-slash` in this dataset; `x-scissor` was used instead.

| Team | Public | Giratina | Offensive | Defensive | Speed | Status | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| **team_current** | 88 | 42 | 94 | 100 | 94 | 92 | **85.0** |
| team_f_priority | 80 | 46 | 86 | 68 | 74 | 68 | 70.3 |
| team_h_no_alakazam | 56 | 32 | 84 | 60 | 52 | 58 | 57.0 |
| team_g_haunter | 46 | 26 | 78 | 52 | 42 | 42 | 47.7 |

## 5. Policy threshold sweep — 50 seeds × 6 variants

| Variant of policy | Mean |
|---|---:|
| base | 85.0 |
| switch margin 15 | 85.0 |
| switch margin 55 | 85.0 |
| cooldown 1 | 85.0 |
| cooldown 3 | 85.0 |
| walled threshold 0.20 | 85.0 |
| danger threshold 0.45 | 83.3 |
| aggressive (margin 15 + danger 0.45) | 83.3 |

The `conservative` arm was interrupted before completion and is not reported. Conclusion: no threshold change justified without evidence from real loss logs.

## Reproducing

```bash
cd simulator && python -m engine.policy --check ../policy.py && cd ..
N_SEEDS=50 python tools/bench.py team_current
N_SEEDS=50 python tools/bench_policy.py
N_SEEDS=50 python tools/bench_leads.py
N_SEEDS=50 python tools/bench_tune.py
```
