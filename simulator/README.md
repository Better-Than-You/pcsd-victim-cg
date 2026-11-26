# Cynthia's Gauntlet — Gen 4 Battle Simulator & Arena

A local practice simulator for **Cynthia's Gauntlet**, a competitive Pokémon hackathon challenge. Built to mirror the official tournament rulebook with 100% fidelity, zero invented rules, and full deterministic reproducibility.

---

## 🏆 Tournament Rules (Gen 4 Singles)

- **Format**: Generation 4 singles battle (6v6).
- **Normalization**: All Pokémon are strictly normalized to **Level 50**.
- **Stats**: Nature is fixed to neutral (**Hardy**), IVs are **31** across all 6 stats, EVs are **0**.
- **No Items / Abilities / Weather**: Held items and abilities are unmodelled/prohibited. No initial weather or field hazards.
- **Budget Cap**: Exactly 6 legal Pokémon, base forms only (no legendaries or mythicals), with a total cost $\le 40$ points per `costs.csv`.
- **Moves**: Exactly 4 legal Gen 4 moves per Pokémon. PP is tracked strictly. When all PP is depleted, Pokémon must use **Struggle** (50 power, 25% max HP recoil).
- **Match Limit**: 200 turns maximum; if Cynthia is not defeated within 200 turns, the match is counted as a loss.
- **Deterministic RNG**: One seeded PRNG controls all speed ties, accuracy checks, critical hits, and damage rolls.

---

## 🧠 Game-AI Decision Engine & Cynthia Personality Variants

The opponent Cynthia and the default player policy use a **unified decision engine** (`engine/ai_core.py`, `engine/ai_search.py`, `engine/ai_config.py`):

### 1. Unified AI Architecture (Levels 1 to 6)
- **Level 1 (Expected Damage Scoring)**: Calculates analytical damage expectation over all 16 damage rolls (85..100) and critical hit chances, factoring in STAB, dual-type effectiveness, stat stages, burn penalty, and accuracy weighting. 0-PP moves are banned.
- **Level 2 (Speed & KO Awareness)**: Slower Pokémon in lethal danger prioritize priority moves (`extreme-speed`, `ice-shard`); guaranteed KOs (roll 85) are prioritized over higher-power inaccurate moves to prevent overkill misses.
- **Level 3 (Smart Switching & Closer Preservation)**: Evaluates tactical switches when active is in danger and offense is weak. Protects designated closer sweeper (`closer_species="garchomp"`) from early sacrificial switch-ins.
- **Level 4 (Simultaneous Minimax Lookahead)**: Pure zero-RNG forward simulation over simultaneous turn outcomes with iterative deepening and node/time budget guards.
- **Level 5 (Opponent Prediction)**: Blends predicted opponent response with probability $p_{\text{predict}}$ and minimax defense with $(1 - p_{\text{predict}})$.
- **Level 6 (PP Tracking & Stall Guard)**: Decrements PP in forward simulation, conserves low-PP moves when healthy substitutes exist, applies stall penalties when battles exceed 40–60 turns to prevent degenerate 200-turn draws, and ramps up finisher aggression in the endgame.

### 2. Cynthia Personality Variants (`variants/*.json`)
All variants load cleanly and drive playstyle through configuration rather than randomness:
- **`public`**: Canonical balanced practice variant with Level 6 decision engine.
- **`offensive`**: High aggression (1.8x), rarely switches (`switch_threshold=4.5`, `cooldown=6`), prioritizes speed leads.
- **`defensive`**: High survivability (aggression 0.65x), defensive pivots (`switch_threshold=1.3`, `cooldown=2`).
- **`status`**: Prioritizes status ailments (`status_weight=1.8x`) with strict stall guard to prevent 200-turn draws.
- **`speed`**: Prioritizes speed advantage and priority moves (`priority_weight=1.8x`).

### 3. Default Player Policy (`docs/DEFAULT_POLICY.md`)
Controlled via `engine/baseline_policy.py`:
- Uses the same decision engine with weaker settings (Level 3, search depth 1, node budget 50, $p_{\text{predict}}=0.0$).
- Ensures competitive teams win decisively while random/weak teams lose clearly.
- Guaranteed safe fallback to legal actions on any unexpected observation format.

### 4. Running Benchmarks
Evaluate performance across 200+ seeds and measure win rate spread, stall rates, and test-retest correlation:
```bash
python tools/benchmark_levels.py --variant public
python tools/benchmark_levels.py --all
```

---

## ⚔️ Move Support & Legality Rules (CSV-derived Engine Policy)

`cynthia_data/moves.csv` is the source of truth. `engine.data.is_move_supported()` derives support from each move's fields, and [`config/unsupported_moves.json`](config/unsupported_moves.json) is a generated cache of that rule (183 moves) for tools and the published list.

- **Supported categories**: `damage`, `damage-ailment`, `ailment`, `net-good-stats`, `damage-lower`, `damage-raise`, `heal`, `damage-heal`, and `ohko`.
- **Modelled effects**: burn, confusion, freeze, paralysis, poison, Toxic, sleep, stat stages, flinch, drain, recoil, healing, multi-hit, fixed damage, and OHKO. Pure setup/status moves such as `swords-dance`, `dragon-dance`, `calm-mind`, `thunder-wave`, `will-o-wisp`, `toxic`, `spore`, `recover`, and `roost` are legal and actually resolve in battle.
- **Still unsupported**: categories with effects the engine does not model, moves needing special handling outside the whitelist (`sonic-boom`, `dragon-rage`, `seismic-toss`, `night-shade`, the four OHKOs, and `hidden-power`), and conditional moves whose CSV fields hide their real behaviour (charge/semi-invulnerable turns, forced switches, item removal, HP/PP scaling, guaranteed flinch, etc.). Examples: `protect`, `substitute`, `baton-pass`, `curse`, `fake-out`, `hyper-beam`, `dream-eater`, `tri-attack`.

### Supported Moves by Type (284 Total)
Every Gen 4 type has at least 9 supported moves available:

| Type | Supported Moves |
|:---|:---:|
| Normal | 76 |
| Fighting | 21 |
| Grass | 21 |
| Psychic | 17 |
| Bug | 15 |
| Poison | 14 |
| Electric | 13 |
| Fire | 13 |
| Flying | 13 |
| Water | 13 |
| Steel | 11 |
| Dark | 10 |
| Ground | 10 |
| Ice | 10 |
| Dragon | 9 |
| Ghost | 9 |
| Rock | 9 |

### Non-Legendary Team Building Feasibility
- **Total Base Non-Legendary Pokémon**: 458.
- **Base Non-Legendary Pokémon with $\ge 4$ Supported Moves**: **450 / 458 (98.3%)**.
- The remaining 8 species have too few modelled moves to fill four slots (Caterpie, Weedle, Magikarp, Ditto, Unown, Wynaut, Wobbuffet, Smeargle).

---

## 🎮 Gamified Arena Features

- **Diamond & Pearl Visuals**: Ripped battle backgrounds and platform pairs (Day, Afternoon, Night) across 7 themes (Grassland, Forest, Mountain, Ocean, Snow, Cave, Indoor).
- **Smooth Crossfading**: Seamless background transitions when switching themes or times, with seed-based auto selection (`theme = seed % 7`, `time = (seed // 7) % 3`).
- **Challenger Party Roster**: Live 6-Pokémon bench tray displaying sprites, types, real-time HP gauges, active Pokémon highlights, and fainted status.
- **Retro Combat Console**: Gen 4 dialogue box with typewriter text, battle command menu (`FIGHT`, `POKÉMON`, `STEP ▶`, `RESET ↺`), floating damage numbers, and critical hit screen shake.
- **Modern Floating Pill Navigation**: Fixed dark pill navbar with smooth hash-routing between `#arena`, `#team`, `#evaluate`, and `#rules`.
- **Replay & Timeline Scrubber**: Step forward, step backward, jump to any turn, or adjust playback speed ($1\times$, $2\times$, $4\times$, Skip).

---

## 🚀 Quickstart

### 1. Launch the Local Server
```bash
python -m ui.server 8000
```
Open your browser to:
- Main Arena & Simulator: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Standalone Arena Preview Gallery: [http://127.0.0.1:8000/arena_preview.html](http://127.0.0.1:8000/arena_preview.html)

### 2. Slicing the Diamond & Pearl Battle Sheet
If updating or regenerating battle assets:
```bash
python tools/slice_dp_battle.py
```
This slices `ui/static/dp_battle/source_sheet.png` into 33 backgrounds, 64 transparent platform crops, generates `manifest.json`, and outputs visual contact sheets.

---

## 🎨 Asset Credits & Legal Notice

- **Battle backgrounds & platforms**: **KLNOTHINCOMIN** (Pokémon Diamond/Pearl rips, Nintendo/Game Freak assets, local demo use only).
- **Pokémon Sprites**: Pokémon Platinum, HeartGold/SoulSilver, and Diamond/Pearl.
- **NOTICE**: `ui/static/dp_battle` contains proprietary ripped Nintendo / Game Freak assets and **must NOT be committed or published to version control**. It is strictly included in `.gitignore`.
