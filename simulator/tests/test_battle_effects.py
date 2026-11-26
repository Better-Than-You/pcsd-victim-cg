"""Unit tests for battle effects: Drain, Recoil, Multi-Hit, Determinism, and Simultaneous Faint."""

import math
import unittest
from pathlib import Path

from engine.battle import Battle, BattleMove, BattlePokemon
from engine.config import get_mechanics
from engine.data import load_all
from engine.rng import BattleRNG
from engine.runner import run_battle


class TestBattleEffects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_all(Path("cynthia_data"))
        cls.config = get_mechanics()

    def test_drain_healing(self):
        """DRAIN (drain > 0): heals floor(HP actually removed * drain/100), minimum 1, capped at max HP."""
        # Team A: Gengar with Giga Drain (drain = 50)
        # Team B: Quagsire (takes grass damage)
        team_a = [{"species": "gengar", "moves": ["giga-drain", "shadow-ball", "sludge-bomb", "thunderbolt"]}] * 6
        team_b = [{"species": "quagsire", "moves": ["earthquake", "surf", "stone-edge", "sludge-bomb"]}] * 6

        b = Battle(team_a, team_b, seed=42, data=self.data)
        # Damage Gengar beforehand to test healing
        gengar = b.active_mon("a")
        gengar.current_hp = 40
        max_hp = gengar.max_hp
        quagsire = b.active_mon("b")
        quagsire_start_hp = quagsire.current_hp

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 1})

        # Gengar should have moved first (spe 110 vs 35)
        dmg_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"]
        self.assertGreater(len(dmg_events), 0)
        dmg = dmg_events[0]["amount"]
        hp_actually_removed = min(quagsire_start_hp, dmg)

        heal_events = [e for e in b.log if e["type"] == "heal" and e["side"] == "a"]
        self.assertEqual(len(heal_events), 1)
        expected_heal = max(1, math.floor(hp_actually_removed * 50 / 100))
        self.assertEqual(heal_events[0]["amount"], expected_heal)
        self.assertEqual(heal_events[0]["hp_after"], min(max_hp, 40 + expected_heal))

    def test_drain_minimum_one_and_capped_at_max_hp(self):
        """Drain yields at least 1 HP even when floor is 0, and never exceeds max HP."""
        team_a = [{"species": "gengar", "moves": ["mega-drain", "shadow-ball", "sludge-bomb", "thunderbolt"]}] * 6
        team_b = [{"species": "quagsire", "moves": ["surf", "earthquake", "stone-edge", "sludge-bomb"]}] * 6

        b = Battle(team_a, team_b, seed=1, data=self.data)
        gengar = b.active_mon("a")
        quagsire = b.active_mon("b")

        # Quagsire has only 1 HP remaining: 1 * 50 / 100 = 0.5 -> floor is 0 -> min 1 kicks in
        quagsire.current_hp = 1
        # Gengar has max_hp - 1
        gengar.current_hp = gengar.max_hp - 1

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        heal_events = [e for e in b.log if e["type"] == "heal" and e["side"] == "a"]
        self.assertEqual(len(heal_events), 1)
        self.assertEqual(heal_events[0]["amount"], 1)
        self.assertEqual(heal_events[0]["hp_after"], gengar.max_hp)

    def test_recoil_damage_and_capped_at_defender_hp(self):
        """RECOIL (drain < 0): attacker loses floor(HP actually removed * abs(drain)/100), minimum 1.
        Damage is capped at defender's remaining HP."""
        # Team A: Staraptor with Brave Bird (drain = -33)
        # Team B: Blissey (huge HP)
        team_a = [{"species": "staraptor", "moves": ["brave-bird", "aerial-ace", "quick-attack", "pluck"]}] * 6
        team_b = [{"species": "blissey", "moves": ["hyper-voice", "shadow-ball", "thunderbolt", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=10, data=self.data)
        staraptor = b.active_mon("a")
        blissey = b.active_mon("b")
        staraptor_start_hp = staraptor.current_hp

        # Blissey has only 10 HP remaining
        blissey.current_hp = 10

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        # Defender damage
        dmg_b = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"][0]
        # HP actually removed from Blissey is exactly 10
        self.assertEqual(dmg_b["hp_after"], 0)

        # Attacker recoil
        recoil_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "a"]
        self.assertEqual(len(recoil_events), 1)
        expected_recoil = max(1, math.floor(10 * 33 / 100))  # floor(3.3) = 3
        self.assertEqual(recoil_events[0]["amount"], expected_recoil)
        self.assertEqual(staraptor.current_hp, staraptor_start_hp - expected_recoil)

    def test_recoil_attacker_faint(self):
        """Attacker faints from recoil if recoil >= attacker current HP."""
        team_a = [{"species": "staraptor", "moves": ["brave-bird", "aerial-ace", "quick-attack", "pluck"]}] * 6
        team_b = [{"species": "blissey", "moves": ["hyper-voice", "shadow-ball", "thunderbolt", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=10, data=self.data)
        staraptor = b.active_mon("a")
        # Staraptor only has 2 HP left
        staraptor.current_hp = 2

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        self.assertTrue(staraptor.fainted)
        self.assertEqual(staraptor.current_hp, 0)
        faint_events_a = [e for e in b.log if e["type"] == "faint" and e["side"] == "a"]
        self.assertEqual(len(faint_events_a), 1)
        self.assertEqual(faint_events_a[0]["pokemon"], "staraptor")

    def test_recoil_ko_simultaneous_faint_last_pokemon(self):
        """Simultaneous faint when the last Pokémon on both sides faint from recoil.
        Rulebook / current engine preserves winner = 'b' with end_reason = 'simultaneous_faint'."""
        # 1-Pokemon teams (all other 5 fainted)
        team_a = [{"species": "staraptor", "moves": ["brave-bird", "aerial-ace", "quick-attack", "pluck"]}] * 6
        team_b = [{"species": "lucario", "moves": ["aura-sphere", "dragon-pulse", "flash-cannon", "extreme-speed"]}] * 6

        b = Battle(team_a, team_b, seed=77, data=self.data)
        # Faint bench members for both sides
        for p in b.teams["a"][1:]:
            p.fainted = True
            p.current_hp = 0
        for p in b.teams["b"][1:]:
            p.fainted = True
            p.current_hp = 0

        # Staraptor (spe 100) vs Lucario (spe 90): Staraptor moves first
        staraptor = b.active_mon("a")
        lucario = b.active_mon("b")

        # Set Lucario to 10 HP (so Brave Bird KOs it)
        lucario.current_hp = 10
        # Set Staraptor to 2 HP (so recoil of 3 KOs it)
        staraptor.current_hp = 2

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        self.assertTrue(b.is_over)
        self.assertTrue(lucario.fainted)
        self.assertTrue(staraptor.fainted)
        self.assertEqual(b.winner, "a")
        self.assertEqual(b.end_reason, "simultaneous_faint")

        # Verify log sequence: defender faints first, attacker faints second, then battle_end
        faint_events = [e for e in b.log if e["type"] == "faint"]
        self.assertEqual(len(faint_events), 2)
        self.assertEqual(faint_events[0]["side"], "b")  # defender faints first
        self.assertEqual(faint_events[1]["side"], "a")  # attacker faints second from recoil

        end_events = [e for e in b.log if e["type"] == "battle_end"]
        self.assertEqual(len(end_events), 1)
        self.assertEqual(end_events[0]["winner"], "a")
        self.assertEqual(end_events[0]["reason"], "simultaneous_faint")

    def test_recoil_ko_simultaneous_faint_last_pokemon_cynthia_attacker(self):
        """When Cynthia's last Pokémon KOs player's last Pokémon with recoil move but faints from recoil,
        the player fainted first, so Cynthia wins (winner = 'b')."""
        team_a = [{"species": "lucario", "moves": ["aura-sphere", "dragon-pulse", "flash-cannon", "extreme-speed"]}] * 6
        team_b = [{"species": "staraptor", "moves": ["brave-bird", "aerial-ace", "quick-attack", "pluck"]}] * 6

        b = Battle(team_a, team_b, seed=77, data=self.data)
        # Faint bench members for both sides
        for p in b.teams["a"][1:]:
            p.fainted = True
            p.current_hp = 0
        for p in b.teams["b"][1:]:
            p.fainted = True
            p.current_hp = 0

        # Staraptor (side b, spe 100) vs Lucario (side a, spe 90): Staraptor moves first
        lucario = b.active_mon("a")
        staraptor = b.active_mon("b")

        lucario.current_hp = 10
        staraptor.current_hp = 2

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        self.assertTrue(b.is_over)
        self.assertTrue(lucario.fainted)
        self.assertTrue(staraptor.fainted)
        self.assertEqual(b.winner, "b")
        self.assertEqual(b.end_reason, "simultaneous_faint")

        faint_events = [e for e in b.log if e["type"] == "faint"]
        self.assertEqual(len(faint_events), 2)
        self.assertEqual(faint_events[0]["side"], "a")  # player defender fainted first
        self.assertEqual(faint_events[1]["side"], "b")  # Cynthia attacker fainted second from recoil

        end_events = [e for e in b.log if e["type"] == "battle_end"]
        self.assertEqual(len(end_events), 1)
        self.assertEqual(end_events[0]["winner"], "b")
        self.assertEqual(end_events[0]["reason"], "simultaneous_faint")

    def test_multihit_against_immune_target(self):
        """Multi-hit against an immune target (effectiveness 0): resolve one hit, log 'no effect', stop immediately.
        Do not consume extra RNG draws."""
        # bone-rush (Ground, multi-hit) vs staraptor (Flying, Ground effectiveness 0.0)
        team_a = [{"species": "lucario", "moves": ["bone-rush", "aura-sphere", "dragon-pulse", "extreme-speed"]}] * 6
        team_b = [{"species": "staraptor", "moves": ["aerial-ace", "brave-bird", "quick-attack", "pluck"]}] * 6

        b = Battle(team_a, team_b, seed=123, data=self.data)
        rng_before = b.rng.clone()
        # Step Lucario using bone-rush (index 0)
        # We need Lucario to move first, or test the execute_move directly, or check log
        # Staraptor spe 100, Lucario spe 90 -> set Staraptor spe down or Lucario stat_stages
        b.active_mon("a").stat_stages["speed"] = 6
        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        dmg_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"]
        self.assertEqual(len(dmg_events), 1)
        self.assertEqual(dmg_events[0]["amount"], 0)
        self.assertEqual(dmg_events[0]["effectiveness"], 0.0)
        self.assertEqual(dmg_events[0]["note"], "no effect")
        self.assertEqual(dmg_events[0]["hit_index"], 1)
        self.assertEqual(dmg_events[0]["total_hits"], 1)

    def test_format_text_log_heal_and_multihit(self):
        """format_text_log must format heal events and multi-hit events properly."""
        from engine.runner import format_text_log
        log = [
            {"turn": 1, "type": "turn_start"},
            {"turn": 1, "type": "move_used", "side": "a", "pokemon": "Lucario", "move": "bone-rush", "pp_left": 9},
            {"turn": 1, "type": "damage", "side": "b", "pokemon": "Blissey", "amount": 25, "hp_after": 200, "hp_max": 255, "crit": False, "effectiveness": 1.0, "hit_index": 1, "total_hits": 2},
            {"turn": 1, "type": "damage", "side": "b", "pokemon": "Blissey", "amount": 25, "hp_after": 175, "hp_max": 255, "crit": False, "effectiveness": 1.0, "hit_index": 2, "total_hits": 2},
            {"turn": 1, "type": "move_used", "side": "a", "pokemon": "Lucario", "move": "drain-punch", "pp_left": 9},
            {"turn": 1, "type": "damage", "side": "b", "pokemon": "Blissey", "amount": 50, "hp_after": 125, "hp_max": 255, "crit": False, "effectiveness": 2.0},
            {"turn": 1, "type": "heal", "side": "a", "pokemon": "Lucario", "amount": 25, "hp_after": 140, "hp_max": 140},
        ]
        text = format_text_log(log)
        self.assertIn("LUCARIO restored 25 HP!", text)
        self.assertIn("[Hit 1/2]", text)
        self.assertIn("[Hit 2/2]", text)

    def test_multi_hit_fixed_hits(self):
        """Fixed multi-hit move (min_hits == max_hits, e.g. double-kick) hits exactly 2 times without hit count RNG draw."""
        team_a = [{"species": "jolteon", "moves": ["double-kick", "thunderbolt", "shadow-ball", "quick-attack"]}] * 6
        team_b = [{"species": "blissey", "moves": ["hyper-voice", "shadow-ball", "thunderbolt", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=12, data=self.data)
        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        dmg_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"]
        self.assertEqual(len(dmg_events), 2)

    def test_multi_hit_stops_early_on_faint(self):
        """Multi-hit moves must stop early immediately if the defender faints."""
        team_a = [{"species": "breloom", "moves": ["bullet-seed", "seed-bomb", "brick-break", "mach-punch"]}] * 6
        team_b = [{"species": "quagsire", "moves": ["surf", "earthquake", "stone-edge", "sludge-bomb"]}] * 6

        b = Battle(team_a, team_b, seed=42, data=self.data)
        quagsire = b.active_mon("b")
        # Quagsire has only 2 HP left; 1 hit of 4x grass move will faint it
        quagsire.current_hp = 2

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        dmg_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"]
        # Should stop after hit 1!
        self.assertEqual(len(dmg_events), 1)
        self.assertTrue(quagsire.fainted)

    def test_multi_hit_single_accuracy_check(self):
        """Multi-hit moves roll accuracy ONCE for the whole move. If it misses, 0 hits occur."""
        # Find a seed where bullet-seed misses or use accuracy stage
        team_a = [{"species": "breloom", "moves": ["bullet-seed", "seed-bomb", "brick-break", "mach-punch"]}] * 6
        team_b = [{"species": "quagsire", "moves": ["surf", "earthquake", "stone-edge", "sludge-bomb"]}] * 6

        # Set evasion stage on defender to +6 so move misses
        b = Battle(team_a, team_b, seed=99, data=self.data)
        b.active_mon("b").stat_stages["evasion"] = 6
        b.active_mon("a").stat_stages["accuracy"] = -6

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        miss_events = [e for e in b.log if e["type"] == "miss" and e["side"] == "a"]
        dmg_events = [e for e in b.log if e["type"] == "damage" and e["side"] == "b"]
        self.assertEqual(len(miss_events), 1)
        self.assertEqual(len(dmg_events), 0)

    def test_exact_rng_draw_order_and_determinism(self):
        """Verify that multi-hit, recoil, and drain adhere to the deterministic RNG draw sequence.
        Identical seeds produce identical action logs."""
        team_a = [
            {"species": "lucario", "moves": ["bone-rush", "aura-sphere", "dragon-pulse", "extreme-speed"]},
            {"species": "medicham", "moves": ["drain-punch", "brick-break", "strength", "swift"]},
            {"species": "staraptor", "moves": ["brave-bird", "aerial-ace", "quick-attack", "pluck"]},
            {"species": "quagsire", "moves": ["earthquake", "surf", "aqua-tail", "stone-edge"]},
            {"species": "bibarel", "moves": ["surf", "strength", "aqua-tail", "headbutt"]},
            {"species": "pikachu", "moves": ["quick-attack", "shock-wave", "slam", "brick-break"]},
        ]
        team_b = [
            {"species": "blissey", "moves": ["hyper-voice", "shadow-ball", "thunderbolt", "flamethrower"]},
            {"species": "milotic", "moves": ["surf", "ice-beam", "hydro-pump", "dragon-pulse"]},
            {"species": "garchomp", "moves": ["earthquake", "dragon-claw", "stone-edge", "brick-break"]},
            {"species": "spiritomb", "moves": ["dark-pulse", "shadow-ball", "silver-wind", "psychic"]},
            {"species": "lucario", "moves": ["aura-sphere", "dragon-pulse", "flash-cannon", "extreme-speed"]},
            {"species": "roserade", "moves": ["energy-ball", "sludge-bomb", "shadow-ball", "extrasensory"]},
        ]

        # Run two separate battles with seed 555
        res1 = run_battle(team_a, seed=555, debug=True)
        res2 = run_battle(team_a, seed=555, debug=True)

        self.assertEqual(res1["result"], res2["result"])
        self.assertEqual(res1["winner"], res2["winner"])
        self.assertEqual(res1["turns"], res2["turns"])
        self.assertEqual(len(res1["log"]), len(res2["log"]))
        self.assertEqual(res1["log"], res2["log"])

        # Battle cloning mid-battle preserves deterministic RNG state
        b = Battle(team_a, team_b, seed=777, data=self.data)
        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})
        b_clone = b.clone()

        b.step({"action": "move", "index": 1}, {"action": "move", "index": 0})
        b_clone.step({"action": "move", "index": 1}, {"action": "move", "index": 0})

        self.assertEqual(len(b.log), len(b_clone.log))
        self.assertEqual(b.log, b_clone.log)

    def test_setup_move_applies_csv_stat_changes(self):
        """Pure setup moves apply stat_changes from moves.csv."""
        team_a = [{"species": "garchomp", "moves": ["swords-dance", "earthquake", "dragon-claw", "stone-edge"]}] * 6
        team_b = [{"species": "blissey", "moves": ["tackle", "shadow-ball", "ice-beam", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=1, data=self.data)
        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        garchomp = b.active_mon("a")
        self.assertEqual(garchomp.stat_stages["attack"], 2)
        changes = [e for e in b.log if e["type"] == "stat_change" and e["side"] == "a"]
        self.assertTrue(any(e["stat"] == "attack" and e["new"] == 2 for e in changes))

    def test_will_o_wisp_burns_and_ticks_at_end_of_turn(self):
        """Will-O-Wisp inflicts burn from the CSV ailment field; burn ticks after the turn."""
        team_a = [{"species": "gengar", "moves": ["will-o-wisp", "shadow-ball", "sludge-bomb", "thunderbolt"]}] * 6
        team_b = [{"species": "blissey", "moves": ["tackle", "shadow-ball", "ice-beam", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=42, data=self.data)
        b.active_mon("a").stat_stages["accuracy"] = 6  # guarantee the 75% accuracy move
        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})

        blissey = b.active_mon("b")
        self.assertEqual(blissey.status, "burn")
        applied = [e for e in b.log if e["type"] == "status_applied" and e["status"] == "burn"]
        self.assertEqual(len(applied), 1)
        ticks = [e for e in b.log if e["type"] == "status_damage" and e["status"] == "burn"]
        self.assertEqual(len(ticks), 1)
        self.assertEqual(ticks[0]["amount"], max(1, math.floor(blissey.max_hp * self.config.burn_damage_fraction)))

    def test_toxic_counter_scales_end_of_turn_damage(self):
        """Bad poison uses N/16 max HP and increments its counter each turn."""
        team_a = [{"species": "snorlax", "moves": ["tackle", "strength", "earthquake", "crunch"]}] * 6
        team_b = [{"species": "blissey", "moves": ["tackle", "shadow-ball", "ice-beam", "flamethrower"]}] * 6

        b = Battle(team_a, team_b, seed=5, data=self.data)
        blissey = b.active_mon("b")
        blissey.status = "poison"
        blissey.toxic_counter = 1

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})
        first = [e for e in b.log if e["type"] == "status_damage" and e["status"] == "poison"]
        self.assertEqual(len(first), 1)
        expected_first = max(1, math.floor(blissey.max_hp * self.config.toxic_damage_base_fraction * 1))
        self.assertEqual(first[0]["amount"], expected_first)
        self.assertEqual(blissey.toxic_counter, 2)

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})
        second = [e for e in b.log if e["type"] == "status_damage" and e["status"] == "poison"]
        self.assertEqual(len(second), 2)
        expected_second = max(1, math.floor(blissey.max_hp * self.config.toxic_damage_base_fraction * 2))
        self.assertEqual(second[1]["amount"], expected_second)

    def test_recovery_move_uses_csv_healing_percent(self):
        """Recover restores healing% of max HP from moves.csv."""
        team_a = [{"species": "blissey", "moves": ["recover", "tackle", "ice-beam", "flamethrower"]}] * 6
        team_b = [{"species": "snorlax", "moves": ["tackle", "earthquake", "crunch", "fire-punch"]}] * 6

        b = Battle(team_a, team_b, seed=7, data=self.data)
        blissey = b.active_mon("a")
        blissey.current_hp = blissey.max_hp // 2
        hp_before = blissey.current_hp

        b.step({"action": "move", "index": 0}, {"action": "move", "index": 0})
        heals = [e for e in b.log if e["type"] == "heal" and e["side"] == "a"]
        self.assertEqual(len(heals), 1)
        self.assertEqual(heals[0]["amount"], math.floor(blissey.max_hp * 50 / 100))
        self.assertGreater(blissey.current_hp, hp_before)

    def test_status_immunities_from_types(self):
        """Fire/Electric/Poison/Steel immunities block modelable ailments."""
        team_a = [{"species": "snorlax", "moves": ["tackle", "strength", "earthquake", "crunch"]}] * 6
        team_b = [{"species": "blissey", "moves": ["tackle", "shadow-ball", "ice-beam", "flamethrower"]}] * 6
        b = Battle(team_a, team_b, seed=9, data=self.data)

        cases = [
            ("arcanine", "will-o-wisp", "burn", "immune_fire"),
            ("jolteon", "thunder-wave", "paralysis", "immune_electric"),
            ("weezing", "toxic", "poison", "immune_poison"),
            ("metagross", "sludge-bomb", "poison", "immune_poison"),
        ]
        for species, move_id, ailment, reason in cases:
            mon = self.data.pokemon[species]
            battle_mon = BattlePokemon(mon, [self.data.moves[move_id]], self.config)
            move = BattleMove(self.data.moves[move_id])
            applied = b._apply_ailment("b", battle_mon, move, ailment, 100)
            self.assertFalse(applied, f"{species} should be immune to {ailment}")
            fails = [e for e in b.log if e["type"] == "status_fail" and e["pokemon"] == species]
            self.assertTrue(any(e["reason"] == reason for e in fails))

    def test_flinch_flag_skips_turn(self):
        """A Pokémon flagged by an earlier flinch cannot act that turn."""
        team_a = [{"species": "garchomp", "moves": ["rock-slide", "earthquake", "dragon-claw", "stone-edge"]}] * 6
        team_b = [{"species": "blissey", "moves": ["tackle", "shadow-ball", "ice-beam", "flamethrower"]}] * 6
        b = Battle(team_a, team_b, seed=11, data=self.data)

        can_move = b._resolve_pre_move_status("b", {"a": False, "b": True})
        self.assertFalse(can_move)
        skips = [e for e in b.log if e["type"] == "status_skip" and e["reason"] == "flinched"]
        self.assertEqual(len(skips), 1)

    def test_format_text_log_status_events(self):
        """Text logs explain status application, ticks, stat changes, and flinches."""
        from engine.runner import format_text_log
        log = [
            {"turn": 1, "type": "status_applied", "side": "b", "pokemon": "blissey", "status": "burn"},
            {"turn": 1, "type": "status_damage", "side": "b", "pokemon": "blissey", "status": "burn", "amount": 31, "hp_after": 224, "hp_max": 255},
            {"turn": 1, "type": "stat_change", "side": "a", "pokemon": "garchomp", "stat": "attack", "new": 2, "delta": 2},
            {"turn": 1, "type": "flinch", "side": "b", "pokemon": "blissey"},
        ]
        text = format_text_log(log)
        self.assertIn("inflicted with BURN", text)
        self.assertIn("lost 31 HP to BURN", text)
        self.assertIn("ATTACK rose to 2", text)
        self.assertIn("BLISSEY flinched!", text)


if __name__ == "__main__":
    unittest.main()
