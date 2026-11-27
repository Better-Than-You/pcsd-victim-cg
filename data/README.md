# Raw prediction inputs

- `swap_predictions.csv` is a user-supplied list of **swap predictions** for
  Cynthia rosters. It is not confirmed hidden-variant intel and must not be
  treated as such.
- `tools/swap_predictions.py` parses this file into benchmark aliases prefixed
  with `pred_`. Generated variants are labelled with a `prediction_note` in
  `/tmp/opencode/gauntlet_official_variants/`.
- See `docs/SWAP_PREDICTIONS.md` for validated movesets, alias names, and the
  100-seed official-engine screen.
