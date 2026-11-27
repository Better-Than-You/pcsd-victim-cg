# Swap predictions — speculative only

The user supplied `/home/phoenix/swaps_prediction.csv`, now stored unchanged as
`data/swap_predictions.csv`. It lists likely role-preserving Cynthia swaps. It
is a **prediction**, not confirmed information about hidden variants. Nothing
here was read from `CynthiaXCustodia/variants_private/`, and these variants must
not be used as evidence of what the hidden rosters actually contain.

`tools/swap_predictions.py` parses the CSV into 18 official-bench aliases. All
use the `pred_` prefix, and every generated config carries a `prediction_note`.
The harness exposes them through the `predictions` group:

```bash
python tools/official_bench.py --variants public_canonical,predictions \
    --seeds 0-99 --out logs/official_eval_predictions_100.json
```

## Variant construction

- Sixteen `pred_<candidate>_for_<public>` variants replace one slot of the
  published canonical core. Togekiss is tested in both suggested slots
  (Gastrodon and Milotic).
- Two labelled multi-swap scenarios are included:
  - `pred_first_choice_core` — Bronzong / Gengar / Togekiss / Electivire /
    Vaporeon / Salamence.
  - `pred_alt_core` — Dusknoir / Espeon / Togekiss / Infernape / Lapras /
    Dragonite.
- Every newly introduced Pokémon/moveset was checked with
  `engine.validator.validate_team` for Gen-4 learnability and simulator
  support. The generated rosters otherwise inherit the published
  `variants/public.json` core and AI settings unchanged, including that
  config's shipped Roserade `extrasensory` quirk.

## 100-seed official-engine screen

Active submission at the time was `team5 + policy4` (now `team5 + policy11`);
`troll` excluded, matching private-style scoring. Logs:
`logs/official_eval_predictions_50.json` and
`logs/official_eval_predictions_holdout50.json`.

| Variant | Seeds 0–49 | Seeds 50–99 | Combined |
|---|---:|---:|---:|
| `public_canonical` (control) | 90% | 92% | **91%** |
| `pred_alakazam_for_roserade` | 66% | 76% | 71% |
| `pred_alt_core` | 58% | 58% | 58% |
| `pred_bronzong_for_spiritomb` | 96% | 96% | 96% |
| `pred_dragonite_for_garchomp` | 96% | 98% | 97% |
| `pred_dusknoir_for_spiritomb` | 98% | 94% | 96% |
| `pred_electivire_for_lucario` | 86% | 86% | 86% |
| `pred_espeon_for_roserade` | 54% | 52% | 53% |
| `pred_first_choice_core` | 64% | 56% | 60% |
| `pred_gallade_for_lucario` | 96% | 96% | 96% |
| `pred_gengar_for_roserade` | 76% | 72% | 74% |
| `pred_infernape_for_lucario` | 50% | 54% | 52% |
| `pred_lapras_for_milotic` | 98% | 96% | 97% |
| `pred_salamence_for_garchomp` | 90% | 92% | 91% |
| `pred_tentacruel_for_milotic` | 98% | 98% | 98% |
| `pred_togekiss_for_gastrodon` | 74% | 76% | 75% |
| `pred_togekiss_for_milotic` | 98% | 100% | 99% |
| `pred_umbreon_for_spiritomb` | 100% | 98% | 99% |
| `pred_vaporeon_for_milotic` | 92% | 94% | 93% |

The stable high rows are Togekiss-for-Milotic, Umbreon-for-Spiritomb,
Tentacruel-for-Milotic, Dragonite-for-Garchomp, and Lapras-for-Milotic. The
stable low rows are Espeon-for-Roserade, Infernape-for-Lucario, and the
first-choice/all-swaps scenario. These are robustness checks for the finalized
team and did not change `team5`. Boss-mode replay of these speculative rows did
later provide the evidence that promoted `policy10`'s body as `policy11`; see
`BENCHMARKS.md` §22.
