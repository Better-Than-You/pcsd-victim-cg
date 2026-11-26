# Status / support tech for the 1-point slots (parked)

This is a design note, not a submission plan. None of the ideas below work on the current real simulator: the relevant effects are either unsupported or the current damage-only policy never selects them. Revisit only if the simulator rules change to allow them, or if genuine losing logs show the counter chain breaking in a way these tools can fix.

## Why the filler slots look unused

The four damage mons cost 38/40 points, leaving exactly two 1-point slots. In every winning real log the battle ends with Slaking, Alakazam or Starmie still standing; Ralts and Pichu are never needed. That is the healthy case, not wasted potential. In the one available loss, a forced switch sent in Ralts and then Pichu, and Milotic's Surf one-shot both. The fillers are insurance: if they appear, the chain has already broken.

Leading a filler is worse. On the proxy, Slaking leads at 85% mean versus Ralts 75.3% and Pichu 67%; the older 91.8% real-sim figure was from a run where Cynthia's battle policy was not set and is retired. With Cynthia's battle policy enabled, the Slaking-led teams scored 64.4% (`team2`), 69.2% (`team5`) and 64.2% (`team6`) over 500 combined public ± Giratina iterations. Both leads act on turn 1, and Ralts (60 Spe), Pichu (80) and Azurill (40) are slower than most of Cynthia's roster.

## Unsupported today

These are the "dying filler still trades" moves. All are rejected by the current validator or unmodelled:

| Move | Reason |
|---|---|
| Destiny Bond, Memento, Encore, Grudge, Taunt, Disable, Imprison, Pain Split | `unique` effect category |
| Mirror Coat, Counter, Bide, Endeavor, Metal Burst, Flail, Reversal | `needs_special_handling = 1` |
| Explosion, Self-Destruct, Perish Song, Light Screen, Reflect, Spikes | damage with an unmodelled self-KO, or field/unique effect |

Do not add these to a team until the rule set explicitly supports them.

## Supported moves already available

Verified against `references/moves.csv` and `references/learnsets.csv` with `engine.data.is_move_supported()`.

| Mon | Supported tech |
|---|---|
| Ralts | Thunder Wave (100% paralysis), Will-O-Wisp (75% burn), Hypnosis (60% sleep), Charm (-2 Atk), Confuse Ray (100% confusion), Toxic (85%), Calm Mind, Shadow Sneak (priority), Psychic / Shadow Ball / Magical Leaf |
| Pichu | Thunder Wave (100%), Confuse Ray (100%), Charm (-2 Atk), Toxic (85%), Nasty Plot (+2 SpA), Thunderbolt / Thunder / Shock Wave / Iron Tail |
| Azurill | Charm (-2 Atk), Fake Tears (-2 SpD), Tickle (-1 Atk/-1 Def), Sing (55% sleep), Toxic (85%), Icy Wind (damage + -1 Spe), Surf / Ice Beam / Water Pulse |

## Why they do not help yet

- Status attaches to the individual Pokémon. If Cynthia switches it out, the paralysis/burn/sleep leaves with it; stat drops and confusion reset on switch. Most of her mons die or are replaced before status matters.
- `policy.py` scores only damaging moves. A 0-power status move scores 0 and is never selected, so adding these moves to `team.json` alone does nothing.
- `versions/teams/team3.json` + `versions/policies/policy3.py` put Thunder Wave / Will-O-Wisp on the fillers and deliberately suppressed them; it matched 86.8% but did not beat the damage-only baseline. Across 600 proxy battles with a status-aware variant, every deliberate status use occurred in a loss.

## Parked ideas, ranked

1. **Status insurance on forced swaps.** Keep Slaking lead and the four core mons unchanged. Ralts gets `thunder-wave` / `will-o-wisp` / `charm` or `confuse-ray` / `magical-leaf`; Pichu gets `thunder-wave` / `charm` / `confuse-ray` / `thunderbolt`. Add a policy branch that only fires when the filler is already active, turn > 1, the filler cannot meaningfully damage the opponent, and the opponent has revealed a damaging move. Prefer Thunder Wave; use Charm only against a revealed physical attacker and Will-O-Wisp only against Garchomp/Lucario-type threats. Never on turn 1, never over a guaranteed KO.

2. **Debuff → handoff.** Fake Tears (Azurill, -2 SpD) or Charm (-2 Atk) on a mon that will stay in, then switch to Starmie/Alakazam or Slaking/Staraptor to capitalise. More interesting than raw status, but needs a reliable "Cynthia will stay" read; her switch-heavy variants make this fragile.

3. **Sleep/confusion gamble for the remaining 8.2%.** Ralts Hypnosis is 60%, Azurill Sing 55%, Pichu Confuse Ray 100%. Use only when the filler would otherwise faint and the opponent is above ~50% HP. High variance, not a main plan.

4. **Azurill as Ghost-immune insurance.** Normal typing gives immunity to Shadow Ball / Shadow Force, and Azurill has 125 HP versus Ralts 103 and Pichu 95. But it has 40 Spe, weak offenses, and Giratina's Aura Sphere still OHKOs it. Narrow niche only.

5. **Rejected: priority/nuke builds.** Ralts Shadow Sneak has priority but tiny Attack; Pichu Nasty Plot boosts a 55 base special stat. Neither can KO a healthy Cynthia mon.

## If/when the rules change

Keep Slaking in slot 0. The active team is now `team5`, so "the four core damage sets" refers to the old `team2` experiment, not the submission. Benchmark candidates with `tools/official_bench.py` against the active 91.51% / 92.44% official-engine results (seeds 0–499 / 500–699, troll excluded), then confirm on the real simulator. Promote only if the gain holds on holdout seeds. Never tune against `CynthiaXCustodia/variants_private/`; the old `simulator/variants_private/` path no longer exists.
