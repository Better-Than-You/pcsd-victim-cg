# Log analysis

## Inventory

| File | Result | Turns | Notes |
|---|---|---:|---|
| `logs/log622134_2_2.txt` | Win | 13 | Slaking dies to Giratina at 55 HP remaining; Staraptor cleans |
| `logs/log622187_2_2.txt` | Win | 11 | Clean chain, no crits in our favour |
| `logs/log622321_2_2.txt` | Win | 12 | Crit Brave Bird one-shots Gastrodon |
| `logs/log622413_2_2.txt` | Win | 11 | Alakazam takes 274 crit Earthquake, Starmie still wins |
| `logs/log622569_2_2.txt` | Win | 12 | Giratina lead; turn-1 wasted Strength; crit Focus Blast on Lucario |
| `logs/log622592_2_2.txt` | Win | 10 | Crit Ice Punch kills Giratina in two hits |
| `logs/log792963_1_1.txt` | **Loss** | 14 | Old policy 1 / team 1; chain breaks at Milotic |

The six new logs are all wins. There are no losing logs from policy 2 / team 2 in the repo.

## The winning counter chain

The team works as a sequence of forced one-for-one trades. Cynthia sends her next Pokémon in after each faint; the policy almost never switches voluntarily, which avoids giving her free hits.

1. **Slaking opens.** Ice Punch one-shots Roserade (152–162, 2×). Earthquake one-shots Lucario (152–176, 2×). Neither moves.
2. **Slaking vs Giratina-Altered.** Normal-type immunity to Ghost means Shadow Force does 0. Cynthia is forced into Aura Sphere (2×, ~98–114, 204 on a crit) or Dragon Claw (neutral, ~52). Slaking's Ice Punch is 2× vs Dragon (~74–88, 160 on a crit) and needs three hits. Slaking survives two Aura Spheres (ends at 9–21 HP) unless one crits; if Slaking dies, Staraptor finishes Giratina with Brave Bird (~73).
3. **Slaking vs Milotic.** Slaking gets one neutral Strength (~87–96) and dies to Surf (~78–90). Staraptor's Brave Bird (99–193) removes Milotic; Staraptor takes recoil and possibly Surf/Ice Beam.
4. **Staraptor vs Gastrodon.** Brave Bird ~109–223, then Gastrodon's Ice Beam is 2× vs Flying (~116–132) and kills Staraptor.
5. **Alakazam vs Gastrodon.** Energy Ball is 4× vs Water/Ground (~200–216) — an OHKO.
6. **Alakazam vs Garchomp.** Psychic is neutral (~78–82); Garchomp's Earthquake kills Alakazam (139–141, 274 on a crit).
7. **Starmie vs Garchomp.** Ice Beam is 4× vs Dragon/Ground (~172–184) — an OHKO.
8. **Starmie vs Roserade.** Psychic is 2× (~108) if Roserade is saved for last.

Ralts and Pichu never appear in any of the six wins. That is a feature: the policy correctly avoids feeding them to Cynthia.

## Why specific details look odd

- **Turn‑1 `STRENGTH` doing 0 damage** (`622569`, and the old log): when Cynthia leads, the policy does not know her lead at decision time, so it picks STAB Strength over Ice Punch. Against Ghost it does nothing. Cynthia's send-out turn does not attack, so the only cost is one Strength PP. Harmless.
- **Crits cut both ways and the chain absorbs them.** `622592` crit-kills Giratina; `622413` loses Alakazam to a 274 crit Earthquake; `622321` crit-OHKOs Gastrodon; `622569` crit-OHKOs Lucario with Focus Blast. In every case the next hard counter is intact.
- **Damage rolls decide the cost, not the outcome.** Slaking finishes Giratina at 9, 11, 19, or 21 HP, or dies with Giratina at 55. Either way the chain continues.
- Wins take 10–13 turns (62–90 log events). No win approaches the 200-turn limit or runs out of PP.

## Why the one available loss happened

In `log792963_1_1.txt`:

- Staraptor knocked Garchomp out but died to Milotic's Surf with Milotic at 71/170 HP.
- The forced switch sent in **Ralts (103 HP)**, one-shot by Surf for 253 (crit).
- Then **Pichu (95 HP)**, one-shot by Surf for 118.
- `Winner: Side B via all_opponents_fainted`.

Root cause: the chain lost its answer to Milotic before Milotic was removed, and the two 1-point fillers have no bulk or resistance. Once a filler is forced in, the battle is effectively over.

## Predicted loss modes

The old "remaining 8.2%" framing came from the retired 91.8% run where Cynthia's battle policy was not set. With the battle policy enabled, the real-simulator loss rate is much higher (30.8–35.8% over 500 combined public ± Giratina iterations), so the hypotheses below are still useful but no longer describe a small residual gap.

These are hypotheses until real loss logs arrive:

1. **Giratina crits Slaking early** → Slaking dies with Giratina healthy → a filler is forced in before Staraptor can clean.
2. **Garchomp crits Alakazam and reaches Starmie before Ice Beam** → Starmie is the last clean answer.
3. **Staraptor dies to Gastrodon's Ice Beam before doing enough damage** → Alakazam may already be spent.
4. **A private variant swaps in a type that breaks one link** — Dark (hits Alakazam/Starmie super effectively and resists Psychic), Fire (2× on Staraptor), or Steel/Fighting (blunts Ice Punch or hits Slaking 2×). The team has no redundancy outside the chain.
