<div align="center">

<!-- Hero Section -->
<p align="center">
  <img width="1040" style="max-width: 100%;" alt="PCSD Victim banner" src="assets/PCSD-Victim-Banner.png" />
</p>

---
 
<table align="center">
  <tr>
    <td align="center" valign="middle" width="200">
      <img width="180" style="max-width: 100%;" alt="PCSD Victim logo" src="assets/PCSD-Victim-Logo.png" />
    </td>
    <td align="left" valign="middle">
<pre>
╔═══════════════════════════════════════╗
║           CYNTHIA'S GAUNTLET          ║
║                                       ║
║  Name : Sujatro                       ║
║  Team : Post Cynthia Stress Disorder  ║
║         (PCSD) Victim                 ║
╚═══════════════════════════════════════╝
</pre>
    </td>
  </tr>
</table>

---
# My Team
<p align="center">
  <img width="96" alt="Slaking" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/289.png" />
  <img width="96" alt="Weavile" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/461.png" />
  <img width="96" alt="Alakazam" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/65.png" />
  <img width="96" alt="Sneasel" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/215.png" />
  <img width="96" alt="Ralts" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/280.png" />
  <img width="96" alt="Swinub" src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/220.png" />
</p>

<img src="https://readme-typing-svg.demolab.com?font=Press+Start+2P&size=15&duration=3000&pause=1200&color=E63946&background=0D111700&center=true&vCenter=true&width=900&height=70&lines=CYNTHIA%27S+GAUNTLET%3A+FINAL+SUBMISSION;40+POINTS%2C+27+ROSTERS%2C+ZERO+FALLBACKS;SLAKING+LEAD+%7C+GENERALIZED+PRIORITY+CORE" alt="Typing SVG" />

<p align="center">
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/premier-ball.png" width="22" alt="Premier Ball" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/luxury-ball.png" width="22" alt="Luxury Ball" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/ultra-ball.png" width="22" alt="Ultra Ball" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/master-ball.png" width="22" alt="Master Ball" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Gen-4-E63946?style=for-the-badge" alt="Generation 4" />
  <img src="https://img.shields.io/badge/Level-50-6390F0?style=for-the-badge" alt="Level 50" />
  <img src="https://img.shields.io/badge/Format-6v6_Singles-7AC74C?style=for-the-badge" alt="6v6 Singles" />
  <img src="https://img.shields.io/badge/Budget-40%2F40-F7D02C?style=for-the-badge" alt="40/40 points" />
  <img src="https://img.shields.io/badge/Validator-PASS-7AC74C?style=for-the-badge" alt="Validator pass" />
  <img src="https://img.shields.io/badge/Win_Rate-87.70%25-7AC74C?style=for-the-badge" alt="87.70% win rate" />
  <img src="https://img.shields.io/badge/Python-6F35FC?style=for-the-badge&logo=python&logoColor=FFFFFF" alt="Python" />
</p>

</div>

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png" width="24" valign="middle" /> Submission files

This repo holds our final entry: a 40-point Slaking-led team and an import-free Python battle policy. Both files pass the organizer-supplied engine's checks. Every result below comes from that engine or from the real simulator with Cynthia's battle policy enabled, not from the removed local proxy.

| File | What it is | Verification |
|---|---|---|
| `team.json` | `team5`: generalized priority core, Slaking lead | Official validator: legal, **40/40 points**, no errors |
| `policy.py` | `policy11`: exact-damage policy with guarded switches | Official policy check: `valid: true` |
| `versions/teams/team5.json`, `versions/policies/policy11.py` | Numbered archives of the active files | Byte-identical to the submission |
| `VERSIONS.csv` | Manifest of 38 numbered team candidates and 11 policies | Active, archived, and rejected versions all recorded |

- 📦 There is no `policy.json`: the policy is submitted as a Python file, as required.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/master-ball.png" width="24" valign="middle" /> Results at a glance

| Evaluation | Result |
|---|---|
| Official engine, **1,000 seeds × 27 non-troll variants** (27,000 battles), normal crit odds | **87.70%** overall; **92.18%** on the nine published/custom rosters |
| Same screen at boosted shared crit odds (stage 1 / stage 2) | **89.02% / 89.09%** overall; **93.48% / 93.88%** published/custom |
| Confirmed-intel rosters, 1,000 seeds each | Glaceon **96.60%**, Salamence **94.90%**, Glaceon + Salamence **98.50%** |
| Real simulator, Cynthia battle policy on, 500 combined public ± Giratina iterations | `team5 + policy4` **69.20%**, versus **64.40%** for the earlier `team2 + policy2` pair and **64.20%** for the Haunter variant |
| Headless boss-mode replay, 500 seeds × 28 variants | promoted `policy11` logic **65.69%** versus **63.95%** for `policy4`; holdout seeds 500–699: **64.89%** vs **62.98%** |
| Policy cost | About **0.2 ms** per turn warm, under **25 ms** worst observed; zero fallbacks in the 1,000-seed screens |

Selected rows from the 1,000-seed screen (each cell is 1,000 battles):

| Opponent roster | Normal | Stage 1 | Stage 2 |
|---|---:|---:|---:|
| `public_canonical` | 93.50% | 94.30% | 92.00% |
| `offensive` / `speed` | 96.30% / 93.70% | 95.90% / 95.10% | 92.70% / 94.60% |
| `status` | 90.00% | 93.70% | 95.00% |
| `glaceon` / `salamence` | 96.60% / 94.90% | 96.80% / 95.50% | 95.70% / 93.50% |
| `glaceon_salamence` | 98.50% | 98.10% | 98.60% |
| `defensive` | 82.50% | 84.40% | 94.00% |
| Published/custom mean (9 rosters) | 92.18% | 93.48% | 93.88% |
| Speculative `pred_*` mean (18 rosters) | 85.47% | 86.79% | 86.70% |
| **Combined non-troll mean (27 rosters)** | **87.70%** | **89.02%** | **89.09%** |

- 📊 All 27 individual rows, logs, and crit-stage notes are in `docs/BENCHMARKS.md` §23 and `logs/official_eval_latest_1000_*.json`.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/luxury-ball.png" width="24" valign="middle" /> The team

`team5` is built for the hidden variants, not just Public Cynthia. Slot 0 is fixed as Slaking; in battle Slaking is fully eligible for forced and proactive switches. With abilities, items, weather, and EV/nature effects disabled, the team wins through level-50 stats, Gen 4 move accuracy, priority, and type coverage.

| Slot | Pokémon | Cost | Moves | Role |
|---:|---|---:|---|---|
| 0 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/289.png" width="22" valign="middle" alt="Slaking" /> Slaking | 13 | strength, earthquake, ice-punch, fire-punch | Lead and main breaker. Reliable neutral STAB, Rock/Steel/dragon coverage, and Fire Punch as the Glaceon answer. Without Truant its 225 HP / 180 Attack make it a real lead. |
| 1 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/461.png" width="22" valign="middle" alt="Weavile" /> Weavile | 9 | ice-punch, night-slash, brick-break, x-scissor | Fast physical answer to Salamence, Garchomp, and Lucario. Ice Punch hits dragons for 141–169% on Salamence and 114–138% on Garchomp. |
| 2 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/65.png" width="22" valign="middle" alt="Alakazam" /> Alakazam | 8 | psychic, shadow-ball, energy-ball, focus-blast | Special cleaner. Energy Ball does 99–118% to Gastrodon; Psychic handles Roserade and Lucario. The policy avoids low-accuracy Focus Blast unless it is a guaranteed KO. |
| 3 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/215.png" width="22" valign="middle" alt="Sneasel" /> Sneasel | 7 | ice-shard, ice-punch, brick-break, shadow-claw | Cheaper priority Ice slot. Ice Shard finishes dragons and chipped Lucario; no unsupported setup moves. |
| 4 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/280.png" width="22" valign="middle" alt="Ralts" /> Ralts | 1 | psychic, shadow-ball, thunderbolt, magical-leaf | Cheap insurance: 11 super-effective types for one point. Only sent in when switch scoring says it survives, or when forced. |
| 5 | <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/220.png" width="22" valign="middle" alt="Swinub" /> Swinub | 2 | ice-shard, earthquake, ice-beam, take-down | Two-cost priority Ice plus Ground coverage, so it contributes even when it cannot take a hit. |

- ✅ Cost: 13 + 9 + 8 + 7 + 1 + 2 = **40**. Every species is a non-legendary, non-mythical base form and every move is Gen-4-learnable and supported by the official validator.
- 🧮 The budget is why there is no 11-point Garchomp/Metagross here: Slaking 13 + an 11-point dragon answer + Alakazam 8 + Sneasel 7 + two one-point slots is already 41.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/tm-dark.png" width="24" valign="middle" /> The policy

`policy.py` defines `choose_move(state)` plus private helpers and static tables. No imports, no file or network access, no hidden-state assumptions; only the public observation is used. It returns `{"action": "move", "index": 0-3}`, `{"action": "switch", "index": 0-5}`, or `{"action": "struggle"}`.

- ⚙️ **Exact Gen 4 damage.** `_damage()` reproduces the level-50 formula with integer floors, the physical/special split, STAB, the 17-type Gen 4 chart (no Fairy), stat stages, burn/paralysis modifiers, and damage rolls. Static tables supply Gen 4 power, accuracy, priority, and crit rate for supported moves.
- 🎯 **Reliability over greed.** Expected damage is weighted by accuracy: sub-85% moves get a −60 penalty, 95%+ moves a +8 bonus, and minimum-roll KOs at ≥90% accuracy a +240 bonus. This is what stops Alakazam from throwing away turns on 70%-accuracy Focus Blast.
- ⚡ **Opponent speed and stats.** `OPP_STATS` contains exact level-50 stats by species; `_opp_speed()` applies stages and paralysis so switch and KO decisions use the real speed tiers.
- 🔁 **Narrow, guarded switches.** Only two tactical rules: Espeon against Slaking can hand off to Weavile/Sneasel; Garchomp against Alakazam can hand off to Weavile/Swinub/Sneasel when HP, survival, and minimum-roll OHKO guards pass. Broad proactive switching was tested and rejected.
- 🛡️ **Anti-stall discipline.** Proactive switches require being walled or in KO danger, cannot repeat on consecutive turns, and must beat staying by 35 points. The whole function is wrapped so any exception still returns a legal action.

`policy11` is `policy10` with only the status header changed. It was promoted after boss-mode replay, not after a small non-boss gain; the reasoning and rejected alternatives are in `docs/POLICY_DESIGN.md`.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/rare-candy.png" width="24" valign="middle" /> What makes this submission strong

- 🌐 **Generalist, with evidence across 27 rosters.** The 1,000-seed screen covers nine published or confirmed-intel rosters plus 18 speculative swap rosters, at three crit settings, with zero policy fallbacks. It is not tuned to a single public team.
- 🔥 **Robust to the confirmed intel.** Glaceon, Salamence, and the combined Glaceon/Salamence roster all score above 94%; boosted crit odds do not break the submission. The published/custom subset stays above 92% at every crit stage.
- 🔬 **The real-simulator condition was reproduced, not guessed.** We traced a 93.0% vs 70.6% gap to the UI rewriting `variant: "public"` as `"policy"`, which silently enables Cynthia's boss damage tuning. `tools/official_bench.py --boss` recreates that condition headlessly, which is how `policy11` earned promotion: 252 wins gained and 9 lost over 500 seeds × 28 variants, with no changes to any public, Glaceon, Salamence, or troll row. The 200-seed holdout agrees (112 gains, 5 losses).
- 🧪 **Decisions were made on evidence, including negative results.** 38 numbered team candidates were screened; specialists that won their target row but lost overall generality were rejected. An Infernape → Alakazam switch was tested and discarded because the free switch-in attack let a crit KO Alakazam. Status/support ideas were parked when the official engine rejected the moves. No private variants were read or tuned against.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/vs-seeker.png" width="24" valign="middle" /> How to read these numbers

- ⚠️ `pred_*` rows come from `data/swap_predictions.csv`, a user-supplied prediction file. They are robustness checks, not confirmed hidden-variant intel.
- 🚫 The Giratina `troll` roster is a published sanity check and is excluded from private-style scoring.
- 📌 Boss-mode and non-boss results use different conditions and are not directly comparable; the older 91.8% figure from a run without Cynthia's battle policy is retired.
- 🔎 The 69.20% real-simulator figure is for `team5 + policy4`; `policy11` was promoted later using the equivalent headless boss-mode condition.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/leftovers.png" width="24" valign="middle" /> Reproduce

```bash
# Official checks
cd CynthiaXCustodia && python -m engine.policy --check ../policy.py && cd ..
cd CynthiaXCustodia && python -c "import json; from engine.validator import validate_team; print(validate_team(json.load(open('../team.json'))))" && cd ..

# Fast official-engine screen; drop `troll` for private-style scoring
python tools/official_bench.py --seeds 0-99 --out logs/official_eval.json

# Full 1,000-seed submission screen (normal / stage 1 / stage 2 crits)
VARIANTS=public_canonical,offensive,defensive,speed,status,glaceon,salamence,glaceon_salamence,glaceon_for_roserade_salamence,predictions
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --out logs/official_eval_latest_1000_normal.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage1 --out logs/official_eval_latest_1000_stage1.json
python tools/official_bench.py --variants "$VARIANTS" --seeds 0-999 --crit stage2 --out logs/official_eval_latest_1000_stage2.json

# Real-simulator-equivalent boss replay and speculative swap variants
python tools/official_bench.py --boss --seeds 0-499 --out logs/official_eval_boss_policy_500.json
python tools/official_bench.py --variants public_canonical,predictions --seeds 0-99
python tools/official_bench.py --list-variants
```

`CynthiaXCustodia/` is organizer-supplied and must not be modified.

---

### <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/premier-ball.png" width="24" valign="middle" /> Repository map

The repo root holds only the active submission files, `team.json` and `policy.py`. Every numbered team and policy, including the identical `team5` and `policy11` archives, lives under `versions/teams/`, `versions/policies/`, and `VERSIONS.csv`. Results: `docs/FINDINGS.md` (index), `docs/BENCHMARKS.md` (all tables), `logs/`. Design notes: `docs/POLICY_DESIGN.md`, `docs/TEAM_LIBRARY.md`, `docs/PROGRESSION.md`. A deterministic type-coverage and cost study is in `findings/README.md`; it makes no win-rate claims.

---

<div align="center">
  <sub>
    <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png" width="16" valign="middle" />
    <em>"Built from public data and validated on the official engine."</em>
    <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png" width="16" valign="middle" />
  </sub>
</div>
