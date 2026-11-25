# Project overview

## The challenge

Cynthia's Gauntlet is a deterministic Gen 4 singles battle challenge. A submission is:

1. `team.json` — exactly 6 distinct, base-form, non-legendary/non-mythical Pokémon.
2. `policy.py` (optional) — a pure-Python `choose_move(state)` function.

Score = win rate over hidden seeds across Cynthia's variants. No luck in the sense that the same seed always reproduces the same battle, but damage rolls, crits, and lead shuffles still create variance across seeds.

## Team rules (enforced by `simulator/engine/validator.py`)

- Exactly 6 Pokémon, no duplicate species.
- Exactly 4 moves each; every move must be Gen-4-learnable by that species.
- Total species cost ≤ 40 from the point-cost table.
- Base forms only (`is_default_form == 1`).
- No legendaries or mythicals.
- No unsupported moves (setup/status/self-debuff moves are banned; see `simulator/config/unsupported_moves.json`).

## Engine mechanics that matter

- Level 50 in the local proxy, neutral nature, IV 31, EV 0, no abilities, items, weather, hazards, or PP-free moves.
- Damage formula applies `floor` at every step: `floor(floor(floor(22*Power*A/D)/50)+2)`, then roll 85–100 / 100, then STAB ×1.5, then type effectiveness. Crit ×2.
- Priority is honoured; Struggle (50 BP, 25% recoil) is used when all PP is gone.
- 200-turn limit; exceeding it counts as a loss.
- Observation is deliberately leak-free: no opponent bench, no seed, no variant, no exact HP, no unrevealed moves.

## Variant system and an important remap

The handout ships several **public** variant JSONs:

- `public` (canonical Platinum-style team)
- `policy` (Giratina-Altered lead; this is what the original log actually fought)
- `offensive`, `defensive`, `speed`, `status`

`variants_private/` also exists, but the participant note prohibits tuning against it. This repo never does.

**Key finding:** in the local simulator, `engine/runner.py` silently remaps `variant="public"` → `"policy"` when a custom policy is supplied. That is why the header of `logs/log792963_1_1.txt` says `Variant: public` while the opponent is Giratina-Altered. To benchmark canonical public with a custom policy, `simulator/variants/public_canonical.json` was added as a local-only copy of `public.json` under a different name.

## Local proxy vs the real simulator

The local simulator is a reconstruction, not the real competition engine. The clearest evidence is stat scaling:

| Species | Local proxy HP | Real log HP |
|---|---:|---:|
| Slaking | 150 | 225 |
| Staraptor | 85 | 160 |
| Starmie | 60 | 135 |
| Alakazam | 55 | 130 |
| Ralts | 28 | 103 |
| Pichu | 20 | 95 |

Damage numbers are correspondingly larger in real logs. Therefore proxy win rates are useful for **relative** comparisons (team A vs team B, policy A vs policy B) but not as absolute predictions. The real-simulator result of 91.8% over 500 runs supersedes all proxy numbers.
